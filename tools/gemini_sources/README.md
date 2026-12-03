# Gemini sources graph

Builds a graph of the Gemini research docs (from Google Drive) that this repo has
filed as source nodes under `sources/gemini/<stream>/`. Standard library only.

```
python tools/gemini_sources/build_gemini_sources.py            # write sources/gemini/graph
python tools/gemini_sources/build_gemini_sources.py --check    # exit 1 if the graph is stale
python tools/gemini_sources/build_gemini_sources.py --check --strict   # also fail on broken links
python -m unittest discover -s tools/gemini_sources -v
```

Outputs (plain ASCII, do not edit by hand):

- `sources/gemini/graph/gemini_sources_graph.json` node-link JSON
- `sources/gemini/graph/gemini_sources_edges.csv` one row per edge
- `sources/gemini/graph/GEMINI_SOURCES_REPORT.md` counts, map, stream table, lint

In this repo the check runs inside `.github/workflows/validate-component-graph.yml`
(read only: `--check --strict`). After changing a source note, re-run the builder and
commit its outputs with the note. The same script is used in cryocap, ember-873, ember-science, Wild
and game-component-library; keep the copies in step.
