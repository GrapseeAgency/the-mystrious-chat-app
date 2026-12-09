# Local-time profile light

The two native time covers share a small original transparent cirrus plate. It is a projection through a wind-sheared three-dimensional density field, authored offline in Blender Python. Eleven depth slices are integrated per ray. No stock textures, scene tracking, downloaded weather, profile data, native video decoder or browser engine are involved.

Reproduce the 768 × 192 gray/alpha PNG with Blender 4.3.2:

    blender -b --factory-startup -P tools/artwork/profile-cirrus/render.py -- /tmp/profile-cirrus.png

The committed Android drawable and iOS image-set PNG are byte-identical:
`e5e97a62eeaa57067dcd8d2e39da7ebed2bc9d0e95ff93e821c094f79d7d0ca9`.
The native renderer supplies the color. Behind the sun/moon it draws a soft falloff; over the celestial layer it composites the cirrus; opaque land remains in front. The projection keeps its aspect ratio and adds no touch target. Uploaded cover photos bypass the scene as before.

Motion has two independent cues: a 1.15 s opening tint/displacement with matching start and end poses, and a low-amplitude idle driven only while the cover is active and visible. Still settings paint a stable celestial frame. The opening is consumed once per mounted presentation, not replayed by redraws, clock changes, scrolling back into view, or resuming from suspension. Raised contrast omits the extra optical layers. The viewing device's local hour chooses the palette (07:00 morning, 10:00 daylight, 17:00 dusk, 20:00 night); the monotonic motion clock does not choose a time of day.
