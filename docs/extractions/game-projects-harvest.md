# Game Projects Harvest

Status: **plan, being built one component at a time**
Reusable output: new descriptors under `components/`, engine notes below
Sources: four of the owner's private game builds, read-only (two Unity 6 URP
projects, one Godot 4 project with a Unity port, and one Unity port of a web
RPG), their Blender and Meshy asset pipelines, and the design and code
conversations behind a Roblox fashion game and its current rebuild, neither
of which has a repository.

## Purpose

The library's descriptors came mostly from the web builds and the Roblox
library. The owner's Unity, Godot, Blender and Meshy work holds systems and
lessons the catalogue does not have yet. This pack lists them so the scheduled
build runs can add them one by one, and writes the engine lessons down where
every future build can read them.

## Rules for lifting

- Lift the mechanism and its numbers, never the game. No story, character,
  place or venue names, no beat or line files, no art.
- Describe each component generically. A dog's leash is `world.verlet_rope`
  and `movement.tether_follow`, not anyone's dog.
- Implementations live in private repositories. External claims must appear
  in a reviewed list, and `web-implementations.json` covers the web app only,
  so these targets stay `unmapped` and no private module path is named.
- Third-party material stays out: generated music, licensed courses, and
  base meshes whose licence needs credit.

## Candidates, best first

Status column: new = no catalogue entry; extends = adds to the named entry.
A row marked done was built; an extends row becomes done once the named entry
carries it, since it gets no descriptor of its own.

### Rhythm and timing (Unity, pure C# rules)

| id | job | status |
|---|---|---|
| utility.tap_calibration | measure audio and input latency from taps on a click | new |
| progression.style_rank_flow | style meter that leaks, rewards variety, ranks D to S | new |
| combat.opponent_phrase_rhythm | enemy attacks in one-bar phrases with a breath bar | new |
| combat.free_timing_graded_strike | moves fire on press; the beat only grades them | done: grid mode in utility.judgement_window |
| utility.swing_feel_tug | grade off-beats against a straight or swung grid that can flip at a bar line | new |
| presentation.adaptive_stem_mixer | open one music stem per intensity rank, fill rests | new |
| utility.beat_map_extractor | BPM, first beat and tempo map from audio onsets or MIDI | done: beatTimes and the offline map in utility.beat_clock |
| presentation.beat_synced_replay | replay the decisive hit slowed so it lands on a downbeat | new |
| presentation.beat_timed_battle_stage | queue resolved blows onto song beats | done: timing beats in presentation.battle_stage |

### Tactics and encounters (Unity)

| id | job | status |
|---|---|---|
| world.navmesh_fight_grid | build a tactical grid, cover and sight from the navmesh at fight start | new |
| combat.fight_site | where an encounter happens on a free-roaming map | new |
| combat.style_agnostic_outcome | one encounter in, one outcome out, whichever resolver plays it | new |
| combat.tactical_auto_head | deterministic one-round-deep AI for party members | new |
| utility.balance_sim_harness | play encounters on auto across resolvers and compare | new |
| combat.ring_crowd_brawl | a few attackers circle and pass one rhythm round the ring | new |

### Movement, physics and world (Godot and Unity)

| id | job | status |
|---|---|---|
| world.verlet_rope | chain of points that keeps its length, with pins and ground grip | new |
| movement.tether_follow | slack lead follows, taut lead plants, pulling wears the clasp | new |
| movement.heading_speed_drive | heading plus speed, turn rate falls with speed | extends movement.basic_walk |
| world.fastening_lock | the fastening type decides which verb opens a door | extends world.door_gate |
| world.shove_and_tip | push by weight; tall things tip when leaned on high | extends world.pushable_block |
| world.depth_wade_swim | water depth picks dry, wade or swim | extends world.fluid_buoyancy |
| world.weather_presets | named weather presets that blend field by field | extends world.weather_system |
| movement.clearance_heights | stand and crawl heights with crawl speed | new |
| world.rolling_disc | a disc that rolls down slopes with friction | new |

### Characters and presentation (Unity)

| id | job | status |
|---|---|---|
| presentation.stride_matched_locomotion | blend and play rate follow ground actually covered, so feet do not slide | new |
| presentation.joint_angle_correctives | drive knee and elbow corrective shapes on worn garments | new |
| presentation.layered_wardrobe | clothing slots, layers and sides, with skin hidden under garments | new |
| presentation.face_expressions | blend-shape expressions with auto blink and eye aim | new |
| presentation.forward_push_yaw_camera | camera swings behind only while pushing forward; room box indoors | extends presentation.camera_follow |
| presentation.orbit_iso_camera | pan, turn and zoom round a ground point clamped to the room | extends presentation.camera_follow |
| presentation.footstep_cadence | footstep interval from ground speed | new |
| presentation.beat_spectator | crowd member nods on the beat and follows the fight | new |

### NPC and story (Godot)

| id | job | status |
|---|---|---|
| social.wordless_response | timed vocal and body emotes with hearing radii | new |
| social.attention_gated_npc | a shy NPC that comes out only while unwatched | new |
| ui.story_beat_runner | beats with prerequisites and conditions read each frame | extends ui.passage_engine |

### Roblox (from the fashion game's design and code conversations)

Most of this code was written in conversation and only partly run in Studio,
so each row is a contract to rebuild in modern Luau (task library, typed
modules, a real client and server split), not code to port.

| id | job | status |
|---|---|---|
| world.procedural_mall_builder | build a multi-floor building shell with shop bays and an atrium from one config table | new |
| housing.plot_claiming | claimable shop slots mixed with NPC and showcase slots, claimed by prompt | extends housing.home_system |
| social.themed_competition | timed contests with entry fees, weighted criteria, votes and tiered rewards | new |
| social.npc_judge_panel | judges with personalities as weights over scoring criteria | extends pets.pet_show_judge |
| economy.player_marketplace | player listings with a creator share, rarity and share codes | new |
| progression.tiered_feature_unlock | gate an advanced editor behind level, wins and a one-time cost, with tier limits | new |
| utility.remote_guard | rate limits, cooldowns and allow-list checks on remote calls | new |
| utility.system_bootstrapper | start server systems in dependency order, then run per-player setup | new |
| ui.world_ui_mode_toggle | switch between walking with a small HUD and a full-panel menu mode | new |
| presentation.zone_budget_lod_manager | tag zones, cull by distance and hold triangle and draw-call budgets | extends presentation.lod_system |
| presentation.lighting_mood_director | tween lighting to a named mood | extends world.environment_builder |
| presentation.trim_sheet_material_library | catalogue of trim-sheet surface packages with tint variants | new |
| presentation.beat_synced_show_camera | cut cameras and fire lighting cues on the song's beats during a show | new |
| utility.dev_admin_commands | Studio-only slash commands for testing, limited to an admin list | new |
| utility.economy_dashboard | admin economy metrics with alert thresholds | new |
| world.tween_elevator | a platform moved by tweens, with floor buttons | new |
| utility.seeded_template_variants | Blender add-on that makes garment variants from a seed | new |

Already covered, worth extending: the conversations' safe save layer matches
persistence.datastore_safe and persistence.profile_adapter, the trade state
machine matches social.trade_coordinator (its two-phase commit with a
write-ahead log is the extension), the lazy-loading screen controller matches
ui.interface_router, and the style quiz extends progression.onboarding_gate.

### Roblox (from the fashion game's current rebuild)

The game is being rebuilt from scratch in December 2026 through Rojo, with its
own caged body and garments made in Blender. Unlike the rows above, these were
built and play-tested in Studio, so their numbers are measured, not planned.

| id | job | status |
|---|---|---|
| character.uniform_avatar_override | every player spawns as the game's own body, not their avatar, so every garment and accessory fits | new |
| presentation.modular_outfit_pieces | an outfit as about 26 welded body-region pieces (top, waist, sleeves, hips, legs, socks, neck, face makeup and brows), each shown or hidden, with pattern overlays and the look stored as attributes | new |
| presentation.accessory_fitter | wear a rigid accessory from a master copy using a per-item fit recipe (offset, scale, turn) against a head or body attachment | new |
| presentation.accessory_refit_by_measure | refit every accessory to a second body by measuring matched head points per axis (skull band for hair and hats, eye band for glasses) | extends presentation.accessory_fitter |
| presentation.hat_hair_tuck | hide the hair vertices above a hat's line on the client so hair never pokes through | new |
| utility.fitting_room_placer | a web page where a person moves, scales and turns an item on a still head and pastes the result back as a fit recipe | new |
| world.ambient_crowd_life | mannequins that hold a frozen animation frame and change pose every 9 to 16 s, seated loops, standing idles with a random gesture every 7 to 20 s, and a crowd that cheers and turns toward a walker on the catwalk | new |
| presentation.zoned_ambient_audio | a 2D room tone, music from a few positioned emitters with distance falloff, a crowd murmur, and applause on cue, with the listener on the character | extends presentation.audio_system |

### Pipeline tools (agnostic)

| id | job | status |
|---|---|---|
| utility.cross_engine_parity | port rules between engines exactly, tested by exported vectors | new |
| persistence.content_export_bridge | export data and art into an engine with a staleness check | new |
| utility.ground_snapshot_guard | snapshot a baked fight ground and fail on drift | new |
| presentation.procedural_sfx | synthesise sound effects from numbers, seeded | extends presentation.audio_system |
| utility.same_topology_body_carry | move a body, its cages and its garments onto a second base mesh with the same topology: tie each point to a triangle, barycentric weights and a normal offset, warp the head smoothly, keep hands and feet rigid, mirror, then weld | new |
| utility.pose_seam_check | pose a pieced body through 13 to 14 test poses and report the widest gap between welded pieces and how many garment points dip under the skin | new |

### Existing catalogue entries with a Unity build

These private builds implement catalogue contracts in Unity. The descriptors'
`unity` target could move from `unmapped` to `external` once a reviewed list
of engine builds exists alongside `web-implementations.json`:
utility.beat_clock, utility.judgement_window, combat.phrase_resolver,
combat.phrase_highway, combat.cover_bonus_grid, movement.grid_pathfinder,
combat.turn_order_queue, combat.enemy_tier_scaling, social.party_formation,
ui.dialogue_box, ui.inventory_panel, ui.interaction_prompt,
ui.narrative_journal, utility.dice_roll_resolver, persistence.save_system,
world.day_night_cycle. The Godot build also ports movement.carry_in_mouth,
world.scent_field and housing.den_and_cache.

## Engine notes

### Unity

- Run rhythm timing on `AudioSettings.dspTime` and `PlayScheduled`, never
  `Time.time`; it holds even at a time scale of 4.
- Keep rules in an assembly with no UnityEngine reference so EditMode tests
  run headless and the same code can run anywhere.
- Batch mode never reaches end of frame, so IMGUI and screenshot tests need
  the editor window.
- `JsonUtility` cannot read dictionaries keyed by name; ship a small JSON
  reader for authored data.
- A Windows build can only read run-time data from StreamingAssets.
- Keep an emissive material as a real asset, or the build strips the
  emission shader variant.
- Write scenes from code and rebuild them in batch mode, so they never drift
  from component defaults.
- Enforce import settings in an AssetPostprocessor (texture caps, no mips on
  UI art, PCM for music stems).
- Bake a NavMeshSurface at run time from its children.
- Followers must be a little faster than their leader or they never close up.
- A diagonal grid cost of 1, 2, 1, 2 with no corner cutting reads right under
  a 45 degree camera.
- Anything the game sets on bones or blend shapes goes in LateUpdate, after
  the Animator.
- Let the rules own time: stop the Animator clock and pose from the rules.
- The Mobile quality level skins with 2 bones, which can move vertices by
  several millimetres; check close-up meshes at the target quality.
- A preview scene does not refresh skinning; render checks in a plain scene.
- URP Lit's default smoothness makes fur look wet; force it matte until a
  roughness map is wired in.
- Warm shaders up; a first-use compile can stall a frame for most of a second.
- Plain geometry beats a generated mesh for simple props.

### Godot

- Keep rules in pure RefCounted scripts and test them in a headless harness
  that must report zero failures.
- Vertex colours need `vertex_color_use_as_albedo`.
- Godot to Unity has one axis trap: flip Z, in exactly one helper.

### Roblox

- With no SpawnLocation the character never spawns, so StarterGui scripts never
  run and no UI appears, even though the server logs look healthy.
- Start per-player systems only after the player is ready; passing the player
  in too early hands later systems a nil.
- A ModuleScript must return its table, and a Folder and ModuleScript with the
  same name under one parent breaks `require`.
- Use `task.wait` and `task.spawn`, not the deprecated `wait` and `spawn`.
- Wrap PlayerModule control calls in `pcall`; the API differs between setups.
- MemoryStore needs a published place, so a session lock built on it should
  default to off in Studio.
- Mobile: hold roughly 500k triangles and 500 draw calls in view, prefer
  ShadowMap over Future lighting, and use streaming for low-memory devices.
- Reuse meshes with the same MeshId and material so they batch, and prefer
  meshes over unions.
- Make trim sheets into packages so every copy updates at once, and tint
  instead of adding textures. MaterialVariants tile well at StudsPerTile 4.
- For boolean cuts, make the cutter 2 studs thicker than the wall and call
  SubtractAsync inside `pcall`.
- Touch play needs corridors of 25 to 30 studs and doorways of 15 to 35 studs.
  A 700-stud building took over 30 seconds to cross; about 400 felt right.
- A small edit to a working generator beats a rewrite: rewrites kept losing
  details that already worked.
- To make every garment fit, spawn every player as the game's own body: a
  StarterCharacter with LoadCharacterAppearance off.
- A caged body for layered clothing had a budget of 10,742 triangles; simple
  feet with painted toes freed triangles for the face.
- Separate welded MeshParts per body region gave more outfit choices than a
  few large layered garments, and patterns stayed cheap as SurfaceAppearance
  overlays. A skirt as one layered garment would not fall against the legs.
- Accessories placed for one head sit wrong on another; refit them by measured
  scale and offset rather than by eye. Generated hair tended to come out too
  big and sit too high.
- EditableMesh and EditableImage need the experience's mesh and image API
  setting switched on, which is the owner's choice.
- Every upload makes a permanent asset on the owner's account, so upload only
  with their yes each time.
- The Audio API (AudioPlayer, Wire, AudioEmitter with distance attenuation,
  AudioDeviceOutput) with the listener on the character gave positioned music
  that fades by distance.
- During a play test, a script run on the edit side is kept and a script run
  on the server side is temporary, which makes a safe preview.

### Blender

- Export with a windowless Blender script, never import a .blend into Unity.
- FBX settings that work: scale 1 with FBX_SCALE_ALL, -Z forward, Y up, bake
  space transform, no leaf bones, baked animation, one take per file.
- Bake a clean root bone that carries travel and turn, and keep the body in
  place under it.
- Shader node tweaks (HSV, channel remaps) do not export to glTF; bake them
  into textures first.
- Never script against an artist's open Blender session; run tools on a copy.
- A build step must settle: running it twice changes nothing, and an asset is
  never re-baked in place.
- Automatic weights smear joints; check them by hand at elbows and knees.
- Newer Blender extensions use `blender_manifest.toml` in place of `bl_info`.
- For Roblox: export FBX with -Z forward, Y up and triangulated meshes, and use
  R15 bone names; the official Roblox Blender plugin saves steps. Check the
  unit scale against studs before trusting any one setting.
- Clothing budgets that worked: 400 to 800 triangles basic, 700 to 1,500
  middle, 1,000 to 2,500 advanced; textures 512 or 1,024 (256 for
  accessories) with 4 px bleed and 2% UV island spacing. Hair: about 2,500
  triangles with a 1,024 diffuse and a 512 detail map.
- When Blender is not available (for example in CI), write placeholder records
  so an asset manifest keeps its shape.
- Two base meshes with the same vertex and face lists (a female and a male
  stylized body) let one carry script move cages, markers and every garment
  between them; check that the face lists really match first.
- A head moved point by point crumples eyelids; a smooth warp of the whole
  head, with the cage and markers following it, kept the face clean.
- After any carry, mirror the result exactly and re-check the seams in every
  test pose, not just at rest: garments matched at rest but dipped under the
  skin in bent poses on the second body.

### Meshy and generated assets

- Treat a generated model as a guide, not a shipping mesh: scale it to real
  size, make it symmetric, retopologise, UV, rig and texture by script.
- Generated skin paint can paint features where the mesh has none (an open
  mouth on shut lips); budget a repair pass.
- Generated normal and roughness maps can come out nearly flat; check them
  before wiring them in.
- Generated clips made only at walking speed make feet slide at a trot;
  generate clips at every gait the game uses.
- Judge a generated clip's facing from the generator's forward axis, not
  from the body's first frame.
- Agree orientation conventions for generated garments and props before
  import, and set a triangle budget per kit piece (500, 2,000, 5,000 faces).
- Kit pieces are art only, with the origin at the footprint centre; the game
  owns collision.
- Generated skin textures give a caged body many looks, makeup included, from
  one mesh, so skin is a texture choice rather than a new model.
- Generated accessories (hair, hats, glasses, bags, shoes, jewellery) work as
  rigid accessories first; each still needs a placement pass per body.
