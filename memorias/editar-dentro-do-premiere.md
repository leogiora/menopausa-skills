---
name: editar-dentro-do-premiere
description: "Leo's work videos (AndroClinic etc.) must be edited inside Premiere with his native and plugin effects, never rendered by a script outside Premiere"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 07746adf-6308-4075-b8f4-45efbcc708f3
  modified: 2026-10-14T15:29:24.734Z
---

For the companies' videos (the Pro Edition profiles), the edit must be done **inside Premiere Pro**. Do not render an MP4 with ffmpeg/PIL "no chat". Use what he uses:
- Essential Graphics text (Helvetica Neue, All Caps, Vector Motion scale)
- Film Impact (Pull Motion, Rounded Crop, Focus Blur, Camera Shake, Edge Glow)
- Object Mask
- Premiere Composer light leaks
- Studio Reverb
- clip gain

**Why:** on 2026-10-14 he liked the two reels I rendered outside Premiere, but asked for the edit to be in Premiere. He wants an editable timeline, built the same way he builds it.

**How to apply:**
- Study the reference sequence first: read the .prproj and inspect it in Properties/Effect Controls.
- Then build it in the project through the Pro Edition UXP plugin: clone, VideoFilterFactory, TransitionFactory, setValue.
- The exact recipe for AndroClinic organic is in [[pro-edition-perfis-de-edicao]] (docs/PERFIS_DE_EDICAO.md).
- Personal videos ([[videos-uso-pessoal]]) can still be rendered outside Premiere.
