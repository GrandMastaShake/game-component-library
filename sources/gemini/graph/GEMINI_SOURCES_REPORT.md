# Gemini sources graph

Rendered by `python tools/gemini_sources/build_gemini_sources.py`. Do not edit by hand.

**51 Gemini docs in 2 streams, 343 links (242 into this repo's files), 2 missing days, 0 lint findings.**

## Map

```mermaid
flowchart LR
  r_components["components"]
  r_docs["docs"]
  r_genres["genres"]
  r_tools["tools"]
  s_game_components["Gemini: game-components"]
  s_game_components_design["Gemini: game-components-design"]
  s_game_components -->|222| r_components
  s_game_components -->|49| s_game_components_design
  s_game_components_design -->|15| r_components
  s_game_components_design -->|1| r_docs
  s_game_components_design -->|3| r_genres
  s_game_components_design -->|1| r_tools
```

Links between docs of the same stream (red teams, syntheses, follow-ups) are left off the map; the stream table counts them.

## Streams

| Stream | Runner | Docs | First | Last | Links to repo | Links between docs |
|---|---|---|---|---|---|---|
| game-components | gemini-spark | 49 | 2026-10-13 | 2026-12-02 | 222 | 100 |
| game-components-design | gemini-spark | 2 | 2026-10-09 | 2026-10-12 | 20 | 1 |

## Most linked files in this repo

| File or folder | Gemini docs |
|---|---|
| components/combat/DamageResolver.component.json | 19 |
| components/economy/Shop.component.json | 17 |
| components/social/Giver.component.json | 17 |
| components/world/SurfaceApproach.component.json | 17 |
| components/combat/AimAssist.component.json | 15 |
| components/combat/VitalStats.component.json | 13 |
| components/combat/HotbarAbilities.component.json | 8 |
| components/progression/QuestLog.component.json | 7 |
| components/ui/EventLog.component.json | 6 |
| components/combat/UnitRoster.component.json | 5 |
| components/inventory/GroundItems.component.json | 5 |
| components/combat/BossEncounterScript.component.json | 4 |
| components/combat/BlockParrySystem.component.json | 3 |
| components/combat/RoomEncounters.component.json | 3 |
| components/utility/BeatClock.component.json | 3 |

Sureness of links: EXTRACTED 341, INFERRED 2, AMBIGUOUS 0.

## Missing days

Days a scheduled stream should have landed a doc, between its first and last filed doc, with no source file here. Either the run did not happen, the doc was empty, or it was never filed.

- game-components 2026-10-15
- game-components 2026-11-10

## Empty docs

Docs that were filed but had no body when read. Re-read and summarize them when they fill in.

None.

## Docs that link to nothing

Source files with no links. Add at least one covers or feeds line so the doc is placed in this repo.

None.

## Broken links

Targets that are not a file or folder in this repo and not another source id. Fix the path in the source file (or the file moved).

None.

## Numbering or naming disagreements

Front matter that disagrees with the file path, or values in an odd shape.

None.

## Outside sources

Link targets outside this repo (web links, absolute or parent paths). Provenance links belong in drive:, not in links.

None.

## Lines the script could not place

Lines in source files that do not fit the format. Fix the source file, not the script.

None.

