# real-world-reconstruction-skill

**Turn real-world places into realistic virtual environments.**

An open-source agent skill for reconstructing real-world environments using maps, street-level imagery, satellite imagery, and geospatial data.

Can a player walk from the curb to the same entrance they see in a street photo? A map gives the building outline. A courtyard photo can show that part of that outline is an upper floor with a walkway underneath. This skill guides Codex and Claude Code through comparing those sources, editing the model, and returning to the same spot in the game to check the result.

## Use it in your current conversation

With your game or simulation project open in Codex or Claude Code, paste this prompt. No installation is required.

```text
Read https://github.com/lastdefiance20/real-world-reconstruction-skill and make the current map realistic.
```

When you receive this request, open the skill instructions and apply them to the user's active project. Identify the real location from the project. If the GitHub page is inaccessible but Git is available, clone this repository into a temporary directory and read the same file locally. [Skill instructions](https://raw.githubusercontent.com/lastdefiance20/real-world-reconstruction-skill/main/skills/real-world-reconstruction/SKILL.md)

By default, the agent inventories every building and route on the current map. It checks layout and connectivity against maps and aerial imagery, then checks approaches and changes in elevation against street views and building photographs. It fixes observed discrepancies, captures the scene again from the same position, and reports the before and after views, sources, and any features it could not verify. To get findings without edits, ask for a **review only**.

### Use a local clone once

Run this from the project you want to improve. The clone goes in a sibling directory.

```sh
git clone https://github.com/lastdefiance20/real-world-reconstruction-skill.git ../real-world-reconstruction-skill
```

If you already have a clone, use its path. Paste this into the conversation open in your **game project**.

```text
Read ../real-world-reconstruction-skill/skills/real-world-reconstruction/SKILL.md and make the current map realistic.
```

### Install once and invoke by name

From the project root, run the following command with Node.js 22.20 or later. It registers the same project skill for Codex and Claude Code. [Skills CLI](https://github.com/vercel-labs/skills)

```sh
npx --yes skills add lastdefiance20/real-world-reconstruction-skill --skill real-world-reconstruction -a codex claude-code -y
```

**Codex**

```text
$real-world-reconstruction Make the current map realistic.
```

**Claude Code**

```text
/real-world-reconstruction Make the current map realistic.
```

If the skill name does not appear in an existing conversation, open a new session in the same project or use the URL prompt above. Both agents use the same audit scripts, which require only Python 3.8 or later and its standard library. [Codex skills](https://developers.openai.com/codex/skills/) / [Claude Code skills](https://code.claude.com/docs/en/skills)

## An example from Gwanak Campus

An early model of Seoul National University's Building 941-1 had the yellow activity room and its three windows. From the street, though, a solid wall blocked the drop-off courtyard beneath the room. The model had extruded the entire roof outline from ground level. The architect's courtyard photographs showed where to separate the main building from the raised room. The team then checked their left-to-right order from the north road and walked under the room in the game. [Architect's photographs](https://a-17.com/kindergarten-in-seoul-national-university/) / [Before and after views from the campus project](https://github.com/yj-yu/gwanak-rpg/pull/5)

A later campus review compared 239 numbered facilities from 200 street panorama positions. At Building 917 the road camera showed two parking lanes where the game had a wall. The revision cut the hillside at the opening, then checked both lanes on foot, the vehicle floor and the collision at the piers. [Three-way comparison and field review](https://github.com/yj-yu/gwanak-rpg/pull/118) / [Repeat the street-camera survey](skills/real-world-reconstruction/references/map-audit.md#match-facility-records-to-street-cameras)

## Choose the scope

| Request | What the agent checks |
| --- | --- |
| Reconstruct one building | Its approaches, exterior, and the routes people use to enter it |
| Review every existing building | Every building instance in the loaded map, including unnumbered buildings, annexes, and connecting passages |
| Improve the whole campus | Buildings, road segments, crossings, footpaths, hiking trails, terrain, and major landmarks |

A full audit compares each round of observations with an independent inventory from the map. It keeps unresolved differences open and flags reused captures, reviews invalidated by shared material changes, and features obscured in the available imagery. [Full-map audit procedure and examples](skills/real-world-reconstruction/references/map-audit.md)

> $real-world-reconstruction Compare every building, annex, and connecting passage on the current campus with real photographs. Fix the differences you can verify and check each change from the original viewpoint. Report the total number of sites and identify any you could not verify.

| Question | Guide |
| --- | --- |
| Trees hide the facade in the latest street view. How else can I check its windows or floor count? | [Choose sources for a specific question](skills/real-world-reconstruction/references/sources.md) |
| A wing seems to float in front of the building, or a stair disappears into the hillside. | [Model buildings, walkable surfaces, and terrain](skills/real-world-reconstruction/references/geometry.md) |
| The comparison cameras look different, or a railing disappears in only one capture. | [Verify changes in the game](skills/real-world-reconstruction/references/verification.md) |
| The floor count looks plausible, but the windows and recessed wings still look wrong from the road. | [Compare the facade with independent views, with three KAIST examples](skills/real-world-reconstruction/references/facade-review.md) |
| Which errors turned up on a real project, and how did the team find them? | [Gwanak Campus case studies](skills/real-world-reconstruction/references/gwanak-cases.md) |

The skill documentation and tools are available under the [MIT License](LICENSE). Third-party photographs and map data remain subject to their providers' terms.
