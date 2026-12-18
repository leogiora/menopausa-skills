---
name: menopausa-trilhas-variar
description: Trilha padrão dos vídeos da Menopausa = bombinsound-hip-hop-vlog-no-one-564654.mp3 (17/12/2026; substitui Chill e o rodízio das vlog)
metadata:
  type: feedback
---
Em 17/12/2026 o usuário primeiro pediu a Chill.WAV como padrão e, logo depois de ouvir, mandou "pode usar essa": **bombinsound-hip-hop-vlog-no-one-564654.mp3** (em `C:\Edição\1. Menopausa Cancelada\01. Assets`).
**Why:** é a trilha que ele escolheu como fixa da marca; Chill e o rodízio das vlog (12/11/2026) deixaram de valer.
**How to apply:** todo Reel, Stories e CTA da Menopausa usa `music_a = music_b = "bombinsound-hip-hop-vlog-no-one-564654.mp3"` em −15 dB, no vídeo inteiro. Ao trocar trilha com `--from mix`, edite também `edit/mix.json` (o mix lê dele, não do beats.json). Ver [[menopausa-grade-trilha]].
