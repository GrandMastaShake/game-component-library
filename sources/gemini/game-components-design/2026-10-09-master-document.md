---
id: gemini/game-components-design/2026-10-09-master-document
stream: game-components-design
runner: gemini-spark
title: Game Component Library - Architecture & Design Master Document
date: 2026-10-09
drive: https://docs.google.com/document/d/15Fa91H8x8llFFJ1wtcqoGSif4JgCe64RoNkKHa2gbQk
brief: unknown
status: summarized
links:
- genres/action_rpg.genre.json | covers | EXTRACTED
- genres/rhythm.genre.json | covers | EXTRACTED
- components/combat/DamageResolver.component.json | covers | EXTRACTED
- components/combat/StatusEffects.component.json | covers | EXTRACTED
- components/combat/HotbarAbilities.component.json | covers | EXTRACTED
- components/combat/BlockParrySystem.component.json | covers | EXTRACTED
- components/combat/ComboChain.component.json | covers | EXTRACTED
- components/combat/AggroTable.component.json | covers | EXTRACTED
- components/inventory/AffixLootGenerator.component.json | covers | EXTRACTED
- components/progression/SkillsTree.component.json | covers | EXTRACTED
- components/utility/BeatClock.component.json | covers | EXTRACTED
- components/ui/NoteHighway.component.json | covers | EXTRACTED
- components/utility/JudgementWindow.component.json | covers | EXTRACTED
- components/economy/ComboMultiplier.component.json | covers | EXTRACTED
- components/persistence/ChartLoader.component.json | covers | EXTRACTED
- tools/validate_component_graph.py | covers | EXTRACTED
- docs/EVENT_CONTRACTS.md | covers | EXTRACTED
---
## Summary
A long design document for two genre pipelines, action RPG combat and rhythm, written as the
baseline every later change report compares against (revision of Oct 9, with section 3.12
added on Oct 12). It argues for immutable data definitions plus small runtime state, event-bus
wiring between components, and the same math expressed in Unity, Roblox and Godot sketches.
Section 1 designs eleven action RPG abilities, section 2 covers the shared combat math
(mitigation, status ticking, affix budgets, skill tree DAGs, combo cancels, threat), and
section 3 designs a twelve-part rhythm pipeline. Section 4 summarizes a small dependency
matrix and points at this repo's validator and event contracts.

## Key points
- About 30 existing component descriptors are named as the targets of the design; all of them exist in the repo.
- Section 1: eleven ability kits (heavy cleave, phase strike, fire lance, radiant bulwark, vortex collapse, venom volley, permafrost fracture, blood reaping, arc discharge, command grab, shadow flank), each with a balance formula and engine sketches.
- Section 2: armor mitigation curve, status effect tick pipeline, affix budget by item level, skill tree cycle check, input buffer and cancel windows, threat decay with leash hysteresis.
- Section 3 rhythm parts 3.1 to 3.5 map to the five rhythm components the repo has (beat clock, note highway, judgement window, combo multiplier, chart loader).
- Section 3 parts 3.6 to 3.12 describe features with no descriptor of their own: hold and sustain notes, scroll velocity curves, a combat-rhythm bridge, a life gauge with fail state, continuous curve (laser) tracking, a rhythm camera director, and an audio spectrum conductor.
- Section 4 lists six dependency rows and the event triggers between them.

## Unverified or open
- The engine code sketches were never run here; the balance numbers are design targets, not measured.
- Several design numbers disagree with the descriptors (for example the mitigation constant in the damage resolver); later change reports track this as drift, and the descriptors are the canonical side.
- The combat-rhythm bridge (3.8) may already be covered by combat.phrase_highway and combat.phrase_resolver; not confirmed.
- The eleven ability kits are content, not components, and the repo has no home for ability content yet.
