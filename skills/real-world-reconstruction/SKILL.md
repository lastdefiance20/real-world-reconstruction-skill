---
name: real-world-reconstruction
description: Reconstruct real places in navigable 3D by fusing maps, street views, building photographs and terrain surveys. Compare, edit and recapture until the observed discrepancies are resolved. Use when asked to make the current map realistic, audit all buildings and routes, or reconstruct a named place.
license: MIT
---

# Reconstruct a real place

Start with an approach a player can take. What should they see from that direction, and where should they be able to walk? Use that question to choose references, make an edit, and test it from the original viewpoint.

## Work in the active project

- Use the same workflow whether invoked by URL, local file path, or installed skill name. Identify the current scene and real location from the active project's map loader, scene settings, coordinates, and place names. If there are several maps, prefer the one the user is working on. Ask which place they mean only if the project leaves it ambiguous.
- Resolve relative links and scripts from the directory containing this `SKILL.md`. If invoked by URL and you need a local tool, clone the skill repository into a temporary directory and pass the project's inventory and review paths to the script. Save model changes and audit results in the active project.
- A bare invocation or a request to “make the current map realistic” defaults to **improving the whole current map**. Inventory all buildings and routes. Honor a narrower scope or a request for review only.

## Set the scope

- **One site.** Include neighbors that share its geometry or access route.
- **Every existing building.** Enumerate placed building instances. Identify unnumbered buildings, annexes, and passages by location, including those that share a footprint with the main building.
- **An entire campus or map.** Add road segments, intersections, footpaths, hiking trails, terrain zones, sports grounds, water bodies, and major landmarks. Record how the area was divided. For both full-inventory modes, follow the [map audit procedure](references/map-audit.md).
- **Review only.** Report differences and evidence for the whole requested scope. When asked to build or improve it, edit the model and verify the result.

## Compare, edit, and revisit

1. **Save a baseline.** Record the build, approach, camera, entrance node, and existing props to preserve. On a new map, save the first blockout based on mapped outlines and elevations. Choose a view that exposes a likely failure, such as a recessed wall or a path junction.
2. **Match each question to evidence.** Use maps and aerial images for position and outline, street views from both directions and building photos for orientation and depth, and building records and spot heights for floors and slopes. If two images show the same corner, intersect the bearings and check the result from a third viewpoint. Record what can be established when dates disagree or the view is obstructed. [Source guide](references/sources.md) / [Bearing intersection tool](scripts/intersect_bearings.py)
3. **Describe a visible discrepancy.** For example, “From the north road I should see the courtyard under the activity room. The main wall blocks it.” Resolve placement, silhouette, and the walkable cross section first. Then check floors, window recesses, railings, signs, and materials. [Site record](assets/site-record.md) / [Geometry guide](references/geometry.md) / [Compare a facade bay by bay](references/facade-review.md)
4. **Fix the cause and return to the scene.** Match the original camera position and field of view. Inspect the change from another angle. If it affects access, use ordinary player controls to walk through and enter and leave by the existing door. Recheck other objects that use any shared terrain or material you changed. [In-game verification](references/verification.md)
5. **Let the remaining difference guide the next pass.** If the same face still looks wrong, change the observation point or test another explanation. Continue while there is enough evidence to act. If alternative views and sources still leave a feature obscured, dates conflict, or the scene cannot run, record the reason and the next observation needed. Work through the other sites. For features that already match, record the evidence and move on.

## Report the result

For a campus-wide photo pass, [match street cameras and reconcile facility IDs](references/map-audit.md#match-facility-records-to-street-cameras). For fields and water, [sample the surfaces and exercise the approach](references/verification.md#test-fields-water-and-through-routes).

Give the total in scope and counts for the current build, distinguishing verified matches, observed differences, blocked items, and unseen items. In improvement mode, check the final captures of edited sites and look for regressions in their neighbors. State how many buildings have real evidence for the principal elevations, a partial elevation, or just the aerial outline. Report inventory gaps and limits in the evidence. For comparisons, present **Before / After / Reference photo** and label the face and capture date of the reference. [Gwanak Campus cases and outcomes](references/gwanak-cases.md)
