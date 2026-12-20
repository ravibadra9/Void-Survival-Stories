# 3D clip rules

Method: CPU software renderer or Blender CPU. Code only, no AI video or stock footage.

## Apollo stack (left to right, one straight axis)
```
 [ENGINE BELL] [   SERVICE MODULE   ] [COMMAND MODULE >  <=[ LUNAR MODULE: grey cabin | gold stage ]= legs
  wide end out    silver cylinder       wide base on the      grey cabin meets the nose,
                                        service module        gold stage and 4 legs farthest out
```
| Part | Length | Diameter |
|---|---|---|
| Engine bell | 1.3 | 1.9 at the back, 1.0 at the joint |
| Service module | 4 | 2.4 |
| Command module | 1.5 | 2.4 at the base, 0.6 at the nose |
| Lunar module | 3 | grey 1.8, gold 2.2, 3.9 with legs |

Every cylinder and cone is closed at both ends.

## Frame and light
- 1920x1080, 24 fps, H.264.
- Top 25% empty for labels, spacecraft in the middle at about 70% width, bright Earth curve in the bottom 25%.
- Key light from upper left, blue light from Earth below, visible specular shine on metal. Silver `#C4CBD4`, gold `#CE9636`, grey `#A8AEB6`, space `#05090F`.
- The camera visibly moves: at least 40 degrees of rotation over the clip, plus a slow push in.

## Delivery
- `clean.mp4` with no text, labels or lines (Claude adds them).
- `anchors.json`: a list with one item per frame, each `{"command":[x,y],"service":[x,y],"lunar":[x,y]}` in pixels.
- Two stills (1.0 s and 7.0 s).

## Self-check before pushing
Order correct? Anything hollow? Any part drawn through another? Does the camera really move? Does `anchors.json` have one item per frame?
