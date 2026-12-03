#!/usr/bin/env python3
"""Tests for tools/component_graph.py, built on small made-up libraries."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("component_graph", ROOT / "tools" / "component_graph.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def comp(cid, deps=(), impls=(), **extra):
    d = {"id": cid, "category": cid.split(".")[0], "dependencies": list(deps),
         "implementations": [{"target": t, "status": s, "module": m} for t, s, m in impls]}
    d.update(extra)
    return d


class Lib:
    """A throwaway library tree on disk."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def close(self):
        self._tmp.cleanup()

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def component(self, d):
        name = "".join(w.title() for w in d["id"].split(".")[1].split("_"))
        self.write("components/%s/%s.component.json" % (d["category"], name), json.dumps(d))

    def genre(self, gid, members=(), new=()):
        self.write("genres/%s.genre.json" % gid, json.dumps(
            {"id": gid, "memberComponents": list(members), "newComponents": list(new)}))

    def compound(self, cpid, members):
        self.write("compounds/%s.compound.json" % cpid, json.dumps(
            {"id": cpid, "components": [{"id": m, "role": "r"} for m in members], "connections": []}))

    def backlog(self, items):
        self.write("component-backlog.json", json.dumps({"version": 1, "items": items}))

    def sources(self, rows):
        lines = ["source,target,kind,sureness,found_by"] + [",".join(r) for r in rows]
        self.write("sources/gemini/graph/gemini_sources_edges.csv", "\n".join(lines) + "\n")

    def analyse(self):
        return MODULE.analyse(MODULE.load_inputs(self.root))


def item(iid, kind="question", target="ui.a", status="open", source="gemini/s/2026-01-01", **extra):
    d = {"id": iid, "kind": kind, "target": target, "status": status, "source": source, "ask": "Do it."}
    d.update(extra)
    return d


class ComponentGraphTests(unittest.TestCase):
    def setUp(self):
        self.lib = Lib()
        self.lib.sources([("gemini/s/2026-01-01", "repo:components/ui/A.component.json", "covers",
                           "EXTRACTED", "links line 1")])

    def tearDown(self):
        self.lib.close()

    def codes(self, result):
        return {c for c, _, _ in result["findings"]}

    def test_tiers_dependencies_and_missing_dependency(self):
        self.lib.component(comp("ui.a", deps=["ui.b", "ui.ghost"],
                                impls=[("roblox", "scaffold", None)]))
        self.lib.component(comp("ui.b", impls=[("canvas2d", "external", None)]))
        self.lib.component(comp("ui.c", impls=[("unity", "unmapped", None)]))
        r = self.lib.analyse()
        self.assertEqual("scaffold", r["nodes"]["ui.a"]["tier"])
        self.assertEqual("external-only", r["nodes"]["ui.b"]["tier"])
        self.assertEqual("contract-only", r["nodes"]["ui.c"]["tier"])
        self.assertIn(("ui.a", "ui.b", "depends-on", ""), r["edges"])
        self.assertIn(("missing-dependency", "ui.a", "ui.ghost"), r["findings"])
        self.assertIn(("gemini/s/2026-01-01", "ui.a", "covers", "EXTRACTED"), r["edges"])

    def test_orphans_skip_genre_compound_and_depended_on(self):
        for cid in ("ui.a", "ui.b", "ui.c", "ui.d", "ui.e"):
            self.lib.component(comp(cid))
        self.lib.component(comp("ui.f", deps=["ui.d"]))
        self.lib.genre("g", members=["ui.a"], new=["ui.b"])
        self.lib.compound("compound.x", ["ui.c"])
        r = self.lib.analyse()
        self.assertEqual(["ui.e", "ui.f"], r["orphans"])

    def test_backlog_lint(self):
        self.lib.component(comp("ui.a"))
        self.lib.backlog([
            item("one"),
            item("one"),
            item("two", kind="wish"),
            item("three", status="done"),
            item("four", kind="planned-component", target="ui.a"),
            item("five", source="gemini/s/2099-01-01"),
            item("six", target="ui.nothing"),
            item("seven", status="done", resolution="Checked; fine."),
            item("eight", source="audit:component-graph"),
        ])
        r = self.lib.analyse()
        found = {(c, s) for c, s, _ in r["findings"]}
        self.assertIn(("backlog-duplicate-id", "one"), found)
        self.assertIn(("backlog-unknown-kind", "two"), found)
        self.assertIn(("backlog-done-without-resolution", "three"), found)
        self.assertIn(("backlog-planned-target-exists", "four"), found)
        self.assertIn(("backlog-unknown-source", "five"), found)
        self.assertIn(("backlog-unknown-target", "six"), found)
        self.assertNotIn(("backlog-done-without-resolution", "seven"), found)
        self.assertNotIn(("backlog-unknown-source", "eight"), found)

    def test_queue_order_skips_done_and_hold(self):
        self.lib.component(comp("ui.a", impls=[("roblox", "scaffold", "roblox-adapters/ui.a.adapter.lua")]))
        self.lib.write("roblox-adapters/ui.a.adapter.lua", "return {}\n")
        self.lib.backlog([
            item("d", kind="docs", target="README.md"),
            item("q2", target="ui.a"),
            item("w", kind="wiring", target="ui.a"),
            item("pc", kind="planned-component", target="ui.new"),
            item("h", kind="planned-feature", target="ui.held", status="hold"),
            item("x", status="done", resolution="ok"),
            item("pf", kind="planned-feature", target="ui.feat"),
        ])
        q = [e["id"] for e in self.lib.analyse()["queue"]]
        self.assertEqual(["pc", "pf", "q2", "w", "d", "test-ui.a-roblox"], q)

    def test_untested_follows_tests_and_imports(self):
        self.lib.component(comp("presentation.p", impls=[
            ("webgl", "running", "web-adapters/native/brick/index.js")]))
        self.lib.component(comp("presentation.q", impls=[
            ("webgl", "running", "web-adapters/native/brick/core.js")]))
        self.lib.component(comp("ui.t", impls=[("roblox", "scaffold", "roblox-adapters/ui.t.adapter.lua")]))
        self.lib.component(comp("ui.u", impls=[("roblox", "scaffold", "roblox-adapters/ui.u.adapter.lua")]))
        self.lib.write("web-adapters/native/brick/index.js", "export * from './core.js'\n")
        self.lib.write("web-adapters/native/brick/core.js", "export const x = 1\n")
        self.lib.write("web-adapters/native/brick/test/brick.test.js", "import { x } from '../index.js'\n")
        self.lib.write("roblox-adapters/ui.t.adapter.lua", "return {}\n")
        self.lib.write("roblox-adapters/ui.u.adapter.lua", "return {}\n")
        self.lib.write("roblox-adapters/tests/ui.t.adapter.spec.lua",
                       'local A = require(script.Parent.Parent["ui.t.adapter"])\n')
        r = self.lib.analyse()
        self.assertEqual([("ui.u", "roblox", "scaffold", "roblox-adapters/ui.u.adapter.lua")], r["untested"])

    def test_undeclared_native_code(self):
        self.lib.component(comp("pets.egg", impls=[("roblox", "unmapped", None)],
                                implementationPath="roblox-adapters/native/Egg.lua"))
        self.lib.write("roblox-adapters/native/Egg.lua", "return {}\n")
        self.lib.write("roblox-adapters/native/Stray.lua", "return {}\n")
        r = self.lib.analyse()
        self.assertEqual([("pets.egg", "roblox-adapters/native/Egg.lua")], r["path_status_mismatch"])
        self.assertEqual(["roblox-adapters/native/Stray.lua"], r["unreferenced"])

    def test_output_is_ascii_deterministic_and_checkable(self):
        self.lib.component(comp("ui.a", deps=["ui.b"]))
        self.lib.component(comp("ui.b"))
        self.lib.compound("compound.x", ["ui.a"])
        self.lib.write("compounds/compound.x.compound.json", json.dumps(
            {"id": "compound.x", "components": [{"id": "ui.a", "role": "lead \u2014 and more"}]}))
        first = MODULE.render(self.lib.analyse())
        second = MODULE.render(self.lib.analyse())
        self.assertEqual(first, second)
        for text in first.values():
            text.encode("ascii")
        self.assertIn("lead -- and more", first[MODULE.EDGES_CSV])
        self.assertTrue(first[MODULE.REPORT_MD].splitlines()[2].startswith("**2 components"))
        self.assertEqual(0, MODULE.run(self.lib.root, check=False, strict=False))
        self.assertEqual(0, MODULE.run(self.lib.root, check=True, strict=True))
        self.lib.component(comp("ui.c"))
        self.assertEqual(1, MODULE.run(self.lib.root, check=True, strict=False))

    def test_strict_fails_on_lint(self):
        self.lib.component(comp("ui.a", deps=["ui.ghost"]))
        self.assertEqual(0, MODULE.run(self.lib.root, check=False, strict=False))
        self.assertEqual(1, MODULE.run(self.lib.root, check=True, strict=True))


if __name__ == "__main__":
    unittest.main()
