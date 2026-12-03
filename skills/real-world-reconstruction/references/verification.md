# Verify the reconstruction in the game

## Capture comparable views

- **Pin both versions.** Run the base-branch commit and the asset-change commit. Wait for the engine and model to load, then match the viewport, graphics settings, season, weather, and time of day. Changes in sky or glass reflections can mask the actual facade edit.
- **Choose a viewpoint you can identify.** For a street scene, match the panorama camera's horizontal position and heading. A survey vehicle may carry its camera above a pedestrian's eyes. Record the photo-matching height and the walking-test height separately. Claim a matched overhead view only when the photographer's position is known. If an institutional photo shows a different side, identify the corresponding face in the caption.
- **Match height to the type of view.** For a road whose elevation changes, match X/Z and viewing direction and place each camera at the same eye height above its build's final walking surface. For a fixed overhead or distant view, match world Y as well. Record the camera the engine actually used for each frame. Use the aspect ratio to convert a provider's horizontal field of view to the engine's vertical one.
- **Wait for visibility and level of detail to update.** After a long teleport, railings or passages may retain the previous area's visibility. Update distance checks that use the player's position as well as the camera. Wait for chunks, meshes, and materials, then confirm the subject remains visible in successive frames. If walking to the spot gives a different result, check capture timing.
- **Record occlusion.** Hide building-name overlays and quest trails. Leave physical signs and numbers visible. Keep the view with realistic tree cover and supplement it with an oblique or winter view. Aim the five cameras for each annex or passage at that object's own center. A complete set of screenshots aimed at the main building can miss the passage entirely.

## Decide whether an edit worked

| Observed difference | First comparison | Independent check |
| --- | --- | --- |
| The activity room appears to float in front of the main building | Mark the overlap of the main corner and the edge of the windows in the front view. Locate the feet of the columns. | Look for the glass wall beneath the room from a courtyard angle. Walk beside the columns. |
| A window band or roofline is too high | Align the camera with the curb and a neighboring building corner. Compare sill and eaves heights on the same wall. | Count exposed floors from the other side of the hill. Recheck the registered floor count and the opposite entrance threshold. |
| The ridge or trail is misplaced | From the same overlook, compare the order and relative heights of the summit, saddle, and adjoining ridge. | Check from a second overlook and at a junction on the recorded track. Cross the terrain tile boundary in both directions. |

With a matched reference camera, record corner positions as fractions of image width and height to track changes across rounds. For a building photograph with unknown viewpoint or field of view, use left-to-right order, occlusion, and the floor where two features meet. Pixel offsets in that image do not establish a distance on site. Reopen an item if one view improves but a second silhouette or the walking route regresses. Close it once the original discrepancy is resolved and the independent view and route still agree.

### Check the camera records

Run the example from the skill directory. For a real comparison, export the engine's capture records in the same format. The script compares position, viewing direction, vertical field of view, and viewport. It identifies mismatching scenes and exits with code 1. The default tolerances of 3 cm and 0.1° measure consistency between game cameras. Judge the accuracy of the reconstruction against field evidence separately.

```sh
python3 scripts/check_captures.py assets/capture-example.json
```

In the example, the ground rises 3 m after the edit and both cameras remain 2 m above it. For a fixed overhead scene use `mode: fixed` and optionally omit `surface_y_m`. Keep camera roll level in both builds. Inspect the images themselves for pixel content, overlays, weather, and subject visibility.

## Test ordinary player movement

| Feature | Test | First places to investigate |
| --- | --- | --- |
| Entrance and open ground floor | Walk in from the sidewalk, use the original door, and leave again. The character should collide with a column and pass beside it. | Arrival node, collider derived from the roof outline, threshold height |
| Stairs and ramps | Cast vertical rays against the rendered surface and compare with player foot height. Check each tread at left, center, and right, plus both landings. Walk up and down. | Duplicate shared stair logic, sidewalk curb, terrain encroaching on one edge, center rail |
| Mountain terrain and trails | Compare heights on both sides of tile boundaries. Check ridge silhouettes, saddles, and junction alignment. Inspect decks and valley paths from the side and below. | Vertical datums, interpolation over missing cells, canopy in surface models, flattened tile edges |
| Shared materials and existing props | Inspect the edited building and others using the same atlas slot. Revisit existing landmarks and entrances at near and far detail settings. | Texture-slot conflicts, load order, detail transitions, duplicate models |

## Publish a comparison

Arrange representative scenes as **Before / After / Reference photo**. Label game captures with the pinned commit and location, and real photos with the capture date, source, and face shown. If redistribution rights are unclear, link the original in the reference column. Identify game-only props in captions and alt text.

For a multi-building request, reconcile three sets of IDs: inventoried, photographed, and actually inspected. Record the visible feature, any residual discrepancy, and the reason for uncertainty for each building. After publication, open the image URL embedded in the rendered page and decode the **entire image**. In the Gwanak pull request, one PNG was truncated even though the original opened and GitHub's image proxy returned HTTP 200.
