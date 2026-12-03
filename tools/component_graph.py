#!/usr/bin/env python3
"""Build the component graph: what is built, what depends on what, and the gaps.

Reads the component descriptors, compounds, genres, the Gemini source notes'
link graph (sources/gemini/graph/gemini_sources_edges.csv) and the work queue in
component-backlog.json. Writes three files under graph/:

  component_graph.json        node-link graph (components, compounds, genres,
                              sources, backlog items)
  component_graph_edges.csv   one row per edge
  COMPONENT_GRAPH_REPORT.md   counts, a category map, the gaps and the build
                              queue the scheduled build runs take work from

Standard library only. Output is sorted and carries no timestamps, so the same
inputs always give the same bytes and --check can compare them.

  python3 tools/component_graph.py             write graph/
  python3 tools/component_graph.py --check     fail if graph/ is out of date
  python3 tools/component_graph.py --strict    also fail on lint findings
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = "graph"
GRAPH_JSON = "component_graph.json"
EDGES_CSV = "component_graph_edges.csv"
REPORT_MD = "COMPONENT_GRAPH_REPORT.md"

BUILT = ("running", "constructor-verified", "scaffold")
TIER_ORDER = ("running", "constructor-verified", "scaffold", "external-only", "contract-only")
KINDS = ("planned-component", "planned-feature", "question", "wiring", "docs")
STATUSES = ("open", "done", "hold")
# Queue order. "test" items are derived from built modules that no test reaches.
# They come last because CI runs no Lua yet, so a new Roblox spec cannot be
# shown passing in a pull request.
PRIORITY = ("planned-component", "planned-feature", "question", "wiring", "docs", "test")
QUEUE_LEN = 10
TEST_GLOBS = ("*.spec.lua", "*.test.js", "*.test.mjs", "*.spec.js")
NATIVE_DIRS = ("roblox-adapters/native", "web-adapters/native")
AUDIT_SOURCE = "audit:component-graph"
ID_RE = re.compile(r"^[a-z]+\.[a-z0-9_]+$")


# ---------------------------------------------------------------- loading

def _load_json(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def load_inputs(root: Path) -> dict:
    """Read every input file under root into plain data."""
    components = {}
    paths = {}
    for p in sorted((root / "components").rglob("*.component.json")):
        d = _load_json(p)
        cid = d.get("id")
        if isinstance(cid, str):
            components[cid] = d
            paths[cid] = p.relative_to(root).as_posix()
    compounds = {}
    for p in sorted((root / "compounds").rglob("*.compound.json")):
        d = _load_json(p)
        compounds[d.get("id") or p.stem] = (p.relative_to(root).as_posix(), d)
    genres = {}
    for p in sorted((root / "genres").rglob("*.genre.json")):
        d = _load_json(p)
        genres[d.get("id") or p.name.split(".")[0]] = (p.relative_to(root).as_posix(), d)
    source_edges = []
    csv_path = root / "sources" / "gemini" / "graph" / "gemini_sources_edges.csv"
    if csv_path.exists():
        with csv_path.open(encoding="utf-8", newline="") as f:
            source_edges = list(csv.DictReader(f))
    backlog = {"items": []}
    bpath = root / "component-backlog.json"
    if bpath.exists():
        backlog = _load_json(bpath)
    tests = {}
    for pattern in TEST_GLOBS:
        for p in root.rglob(pattern):
            rel = p.relative_to(root).as_posix()
            if "node_modules/" in rel:
                continue
            tests[rel] = p.read_text(encoding="utf-8", errors="replace")
    modules = {}
    for d in NATIVE_DIRS:
        base = root / d
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            rel = p.relative_to(root).as_posix()
            if not p.is_file() or "/test" in rel or "node_modules/" in rel:
                continue
            if p.suffix in (".lua", ".js", ".mjs"):
                modules[rel] = p.read_text(encoding="utf-8", errors="replace")
    for p in sorted((root / "roblox-adapters").glob("*.lua")) if (root / "roblox-adapters").exists() else []:
        modules[p.relative_to(root).as_posix()] = p.read_text(encoding="utf-8", errors="replace")
    return {
        "components": components,
        "component_paths": paths,
        "compounds": compounds,
        "genres": genres,
        "source_edges": source_edges,
        "backlog": backlog,
        "tests": tests,
        "modules": modules,
        "exists": lambda rel: (root / rel).exists(),
    }


# ---------------------------------------------------------------- analysis

def _mentions(text: str, module: str) -> bool:
    """True when text refers to module the way our tests and imports do."""
    name = module.rsplit("/", 1)[-1]
    stem = name.rsplit(".", 1)[0]
    if name.endswith((".js", ".mjs")):
        return re.search(r"['\"/]" + re.escape(name) + r"['\"]", text) is not None
    return (re.search(r"\[\s*['\"]" + re.escape(stem) + r"['\"]\s*\]", text) is not None
            or re.search(r"\.Parent\." + re.escape(stem) + r"(?![\w])", text) is not None)


def tested_modules(tests: dict, modules: dict) -> set:
    """Modules a test file reaches directly, or through a tested module's imports."""
    reached = set()
    for mod in modules:
        if any(_mentions(t, mod) for t in tests.values()):
            reached.add(mod)
    changed = True
    while changed:
        changed = False
        for mod in sorted(modules):
            if mod in reached:
                continue
            folder = mod.rsplit("/", 1)[0]
            for src in sorted(reached):
                if src.rsplit("/", 1)[0] == folder and _mentions(modules[src], mod):
                    reached.add(mod)
                    changed = True
                    break
    return reached


def tier_of(component: dict) -> str:
    statuses = {i.get("status") for i in component.get("implementations", [])}
    for s in BUILT:
        if s in statuses:
            return s
    if "external" in statuses:
        return "external-only"
    return "contract-only"


def analyse(data: dict) -> dict:
    comps = data["components"]
    findings = []  # lint: (code, subject, detail)
    edges = []     # (source, target, kind, detail)
    nodes = {}

    def node(nid, **attrs):
        nodes[nid] = dict(attrs, id=nid)

    for cid, c in comps.items():
        node(cid, type="component", category=c.get("category", ""),
             tier=tier_of(c), path=data["component_paths"][cid])
        for dep in c.get("dependencies", []):
            edges.append((cid, dep, "depends-on", ""))
            if dep not in comps:
                findings.append(("missing-dependency", cid, dep))

    in_compound = defaultdict(set)
    for cpid, (path, cp) in sorted(data["compounds"].items()):
        node(cpid, type="compound", path=path)
        for m in cp.get("components", []):
            mid = m.get("id")
            edges.append((cpid, mid, "compound-member", _ascii(m.get("role", ""))))
            in_compound[mid].add(cpid)
            if mid not in comps:
                findings.append(("missing-compound-member", cpid, mid))

    in_genre = defaultdict(set)
    for gid, (path, g) in sorted(data["genres"].items()):
        node("genre:" + gid, type="genre", path=path)
        for kind, ids in (("genre-member", g.get("memberComponents", [])),
                          ("genre-new", g.get("newComponents", [])),
                          ("genre-signature", (g.get("signatureCompound") or {}).get("memberIds", []))):
            for mid in ids:
                edges.append(("genre:" + gid, mid, kind, ""))
                in_genre[mid].add(gid)
                if mid not in comps:
                    findings.append(("missing-genre-member", gid, mid))

    path_to_id = {p: cid for cid, p in data["component_paths"].items()}
    covered = defaultdict(set)
    for row in data["source_edges"]:
        for end in (row.get("source", ""), row.get("target", "")):
            if end.startswith("gemini/") and end not in nodes:
                node(end, type="source")
        if row.get("kind") != "covers":
            continue
        target = row.get("target", "")
        if not target.startswith("repo:"):
            continue
        cid = path_to_id.get(target[len("repo:"):])
        if cid is None:
            continue
        src = row["source"]
        edges.append((src, cid, "covers", row.get("sureness", "")))
        covered[cid].add(src)

    dependents = defaultdict(set)
    for s, t, kind, _ in edges:
        if kind == "depends-on":
            dependents[t].add(s)

    # Built modules: tested or not, declared or not.
    tested = tested_modules(data["tests"], data["modules"])
    declared = set()
    untested = []
    path_status_mismatch = []
    for cid, c in sorted(comps.items()):
        built_targets = set()
        for impl in c.get("implementations", []):
            mod = impl.get("module")
            if mod:
                declared.add(mod)
            if impl.get("status") in BUILT:
                built_targets.add(impl.get("target"))
                if mod and mod in data["modules"] and mod not in tested:
                    untested.append((cid, impl.get("target"), impl.get("status"), mod))
        ipath = c.get("implementationPath")
        if ipath:
            declared.add(ipath)
            if data["exists"](ipath) and not built_targets:
                path_status_mismatch.append((cid, ipath))
    unreferenced = sorted(m for m in data["modules"]
                          if m not in declared
                          and m.rsplit("/", 1)[-1].endswith((".lua", ".js", ".mjs"))
                          and "/native/" in m
                          and not _imported_by_declared(m, declared, data["modules"]))

    orphans = sorted(cid for cid in comps
                     if not in_genre[cid] and not in_compound[cid] and not dependents[cid])
    contract_only = sorted((cid for cid in comps if nodes[cid]["tier"] == "contract-only"),
                           key=lambda x: (-len(dependents[x]), x))

    # Backlog.
    items = data["backlog"].get("items", [])
    seen = set()
    for it in items:
        iid = it.get("id", "")
        node("backlog:" + iid, type="backlog", kind=it.get("kind", ""), status=it.get("status", ""))
        if not iid:
            findings.append(("backlog-missing-id", "?", json.dumps(it, sort_keys=True)[:60]))
        if iid in seen:
            findings.append(("backlog-duplicate-id", iid, ""))
        seen.add(iid)
        if it.get("kind") not in KINDS:
            findings.append(("backlog-unknown-kind", iid, str(it.get("kind"))))
        if it.get("status") not in STATUSES:
            findings.append(("backlog-unknown-status", iid, str(it.get("status"))))
        for field in ("target", "source", "ask"):
            if not it.get(field):
                findings.append(("backlog-missing-" + field, iid, ""))
        src = it.get("source", "")
        if src and src != AUDIT_SOURCE and src not in nodes:
            findings.append(("backlog-unknown-source", iid, src))
        if it.get("status") == "done" and not it.get("resolution"):
            findings.append(("backlog-done-without-resolution", iid, ""))
        target = it.get("target", "")
        if it.get("kind") in ("question", "wiring") and ID_RE.match(target) and target not in comps:
            findings.append(("backlog-unknown-target", iid, target))
        if (it.get("kind") in ("planned-component", "planned-feature") and it.get("status") == "open"
                and target in comps):
            findings.append(("backlog-planned-target-exists", iid, target))
        if target:
            tnode = target if target in nodes else None
            if tnode:
                edges.append(("backlog:" + iid, tnode, "backlog-" + it.get("kind", ""), it.get("status", "")))
        if src and src in nodes:
            edges.append(("backlog:" + iid, src, "raised-by", ""))

    queue = build_queue(items, untested)

    edges = sorted(set(edges))
    tiers = Counter(nodes[c]["tier"] for c in comps)
    return {
        "nodes": nodes, "edges": edges, "findings": sorted(set(findings)),
        "tiers": tiers, "orphans": orphans, "contract_only": contract_only,
        "dependents": dependents, "untested": sorted(untested),
        "path_status_mismatch": sorted(path_status_mismatch), "unreferenced": unreferenced,
        "covered": covered, "items": items, "queue": queue, "comps": comps,
        "in_genre": in_genre, "in_compound": in_compound,
    }


def _imported_by_declared(module, declared, modules):
    folder = module.rsplit("/", 1)[0]
    for d in declared:
        if d in modules and d.rsplit("/", 1)[0] == folder and _mentions(modules[d], module):
            return True
    return False


def build_queue(items, untested):
    entries = []
    order = {k: i for i, k in enumerate(PRIORITY)}
    for pos, it in enumerate(items):
        if it.get("status") != "open" or it.get("kind") not in order:
            continue
        entries.append((order[it["kind"]], pos, it.get("id", ""), it.get("kind"), it.get("target", ""),
                        it.get("ask", "")))
    for n, (cid, target, status, mod) in enumerate(untested):
        entries.append((order["test"], n, "test-" + cid + "-" + str(target), "test", cid,
                        "Add a test that loads " + mod + " and checks the " + str(target)
                        + " implementation of " + cid + " (status " + str(status) + ")."))
    entries.sort(key=lambda e: (e[0], e[1]))
    return [{"id": e[2], "kind": e[3], "target": e[4], "ask": e[5]} for e in entries]


# ---------------------------------------------------------------- rendering

def render(result: dict) -> dict:
    nodes = result["nodes"]
    graph = {
        "directed": True,
        "multigraph": True,
        "nodes": [nodes[k] for k in sorted(nodes)],
        "edges": [{"source": s, "target": t, "kind": k, "detail": d} for s, t, k, d in result["edges"]],
        "findings": [{"code": c, "subject": s, "detail": d} for c, s, d in result["findings"]],
        "queue": result["queue"],
    }
    graph_json = json.dumps(graph, indent=2, sort_keys=True, ensure_ascii=True) + "\n"

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["source", "target", "kind", "detail"])
    for s, t, k, d in result["edges"]:
        w.writerow([s, t, k, d])
    edges_csv = buf.getvalue()

    report = render_report(result)
    out = {GRAPH_JSON: graph_json, EDGES_CSV: edges_csv, REPORT_MD: report}
    for name, text in out.items():
        try:
            text.encode("ascii")
        except UnicodeEncodeError as exc:
            raise SystemExit(name + ": output is not plain ASCII (" + str(exc) + ")")
    return out


_FOLD = {"\u2014": "--", "\u2013": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"',
         "\u201d": '"', "\u2026": "...", "\u2192": "->", "\u00d7": "x", "\u00a0": " "}


def _ascii(text: str) -> str:
    """Fold common punctuation to ASCII; anything else becomes '?'."""
    text = "".join(_FOLD.get(ch, ch) for ch in str(text))
    return text.encode("ascii", "replace").decode("ascii")


def render_report(r: dict) -> str:
    comps = r["comps"]
    tiers = r["tiers"]
    items = r["items"]
    open_items = [i for i in items if i.get("status") == "open"]
    hold_items = [i for i in items if i.get("status") == "hold"]
    built = sum(tiers[t] for t in BUILT)
    dep_edges = [e for e in r["edges"] if e[2] == "depends-on"]
    L = []
    L.append("# Component graph")
    L.append("")
    L.append("**%d components (%d built here, %d external only, %d contract only), %d dependency links, "
             "%d open backlog items, %d untested built modules, %d orphans, %d lint findings.**"
             % (len(comps), built, tiers["external-only"], tiers["contract-only"], len(dep_edges),
                len(open_items), len(r["untested"]), len(r["orphans"]), len(r["findings"])))
    L.append("")
    L.append("Generated by tools/component_graph.py from components/, compounds/, genres/, "
             "the Gemini source notes and component-backlog.json. Do not edit by hand; "
             "run the tool and commit the result.")
    L.append("")
    L.append("## Build tiers")
    L.append("")
    L.append("A component's tier is its best implementation in this repo: running, "
             "constructor-verified or scaffold. External only means the code lives in a consuming "
             "app; contract only means there is a descriptor and nothing else yet.")
    L.append("")
    L.append("| tier | components |")
    L.append("| --- | --- |")
    for t in TIER_ORDER:
        L.append("| %s | %d |" % (t, tiers[t]))
    L.append("")
    built_ids = sorted((c for c in comps if r["nodes"][c]["tier"] in BUILT),
                       key=lambda c: (TIER_ORDER.index(r["nodes"][c]["tier"]), c))
    if built_ids:
        L.append("Built here: " + ", ".join("%s (%s)" % (c, r["nodes"][c]["tier"]) for c in built_ids) + ".")
        L.append("")

    L.append("## Category map")
    L.append("")
    L.append("Dependency links between categories, counted. Each arrow reads \"depends on\".")
    L.append("")
    cat = Counter()
    for s, t, _, _ in dep_edges:
        if t in comps:
            a, b = comps[s].get("category", "?"), comps[t].get("category", "?")
            if a != b:
                cat[(a, b)] += 1
    counts = Counter(c.get("category", "?") for c in comps.values())
    L.append("```mermaid")
    L.append("flowchart LR")
    for name in sorted(counts):
        L.append("  %s[\"%s (%d)\"]" % (name, name, counts[name]))
    for (a, b), n in sorted(cat.items()):
        L.append("  %s -->|%d| %s" % (a, n, b))
    L.append("```")
    L.append("")

    L.append("## Build queue")
    L.append("")
    L.append("The next %d items, in the order the scheduled build run takes them: planned components, "
             "planned features, open description questions (oldest first), wiring, docs, then missing tests."
             % QUEUE_LEN)
    L.append("")
    if r["queue"]:
        for n, q in enumerate(r["queue"][:QUEUE_LEN], 1):
            L.append("%d. **%s** (%s, %s): %s" % (n, q["id"], q["kind"], q["target"], _ascii(q["ask"])))
    else:
        L.append("Nothing queued.")
    L.append("")
    L.append("%d items queued in all." % len(r["queue"]))
    L.append("")

    L.append("## Gaps")
    L.append("")
    L.append("### Planned but not built")
    L.append("")
    planned = [i for i in open_items if i.get("kind") in ("planned-component", "planned-feature")]
    for i in planned:
        L.append("- %s (%s, raised by %s)" % (i.get("target"), i.get("kind"), i.get("source")))
    if not planned:
        L.append("- none")
    L.append("")
    L.append("### Built but untested")
    L.append("")
    for cid, target, status, mod in r["untested"]:
        L.append("- %s: %s %s in %s, no test reaches it" % (cid, target, status, mod))
    if not r["untested"]:
        L.append("- none")
    L.append("")
    L.append("The Roblox specs are TestEZ style and CI does not run Lua yet, so the existing specs "
             "are not exercised by CI either; only the WebGL brick's node tests are.")
    L.append("")
    L.append("### Code that the descriptors do not declare")
    L.append("")
    for cid, path in r["path_status_mismatch"]:
        L.append("- %s: implementationPath %s exists, but no implementation is marked running, "
                 "constructor-verified or scaffold" % (cid, path))
    for m in r["unreferenced"]:
        L.append("- %s: native module that no descriptor names" % m)
    if not r["path_status_mismatch"] and not r["unreferenced"]:
        L.append("- none")
    L.append("")
    L.append("### Orphans")
    L.append("")
    L.append("In no genre, no compound, and nothing depends on them.")
    L.append("")
    L.append(", ".join(r["orphans"]) + "." if r["orphans"] else "None.")
    L.append("")
    L.append("### Most depended on, contract only")
    L.append("")
    L.append("Contract-only components ranked by how many others depend on them; these are the "
             "best first candidates for a real implementation.")
    L.append("")
    shown = [c for c in r["contract_only"] if r["dependents"][c]][:15]
    for c in shown:
        L.append("- %s: %d dependents" % (c, len(r["dependents"][c])))
    if not shown:
        L.append("- none")
    L.append("")
    L.append("### Open description questions")
    L.append("")
    qs = [i for i in open_items if i.get("kind") == "question"]
    L.append("%d components have an open question from the Gemini runs. They are in the backlog "
             "and come up in the build queue oldest first." % len(qs))
    L.append("")
    L.append("### Held")
    L.append("")
    for i in hold_items:
        L.append("- %s (%s): %s" % (i.get("id"), i.get("target"), _ascii(i.get("ask", ""))))
    if not hold_items:
        L.append("- none")
    L.append("")
    L.append("## Gemini coverage")
    L.append("")
    covered = r["covered"]
    top = sorted(covered, key=lambda c: (-len(covered[c]), c))[:10]
    L.append("%d components are covered by at least one Gemini note. Most covered:" % len(covered))
    L.append("")
    for c in top:
        L.append("- %s: %d notes" % (c, len(covered[c])))
    L.append("")
    L.append("## Lint")
    L.append("")
    if r["findings"]:
        for code, subject, detail in r["findings"]:
            L.append("- %s: %s %s" % (code, subject, detail))
    else:
        L.append("No findings.")
    L.append("")
    return "\n".join(_ascii(x) for x in L)


# ---------------------------------------------------------------- main

def run(root: Path, check: bool, strict: bool) -> int:
    result = analyse(load_inputs(root))
    out = render(result)
    out_dir = root / OUT_DIR
    status = 0
    if check:
        for name, text in sorted(out.items()):
            p = out_dir / name
            current = p.read_text(encoding="utf-8") if p.exists() else None
            if current != text:
                print("out of date: %s/%s (run python3 tools/component_graph.py)" % (OUT_DIR, name))
                status = 1
    else:
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, text in out.items():
            with (out_dir / name).open("w", encoding="ascii", newline="\n") as f:
                f.write(text)
    for code, subject, detail in result["findings"]:
        print("lint: %s: %s %s" % (code, subject, detail))
    if strict and result["findings"]:
        status = 1
    first = render_report(result).splitlines()[2]
    print(first.strip("*"))
    return status


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if graph/ is out of date")
    ap.add_argument("--strict", action="store_true", help="fail on lint findings")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    return run(args.root, args.check, args.strict)


if __name__ == "__main__":
    sys.exit(main())
