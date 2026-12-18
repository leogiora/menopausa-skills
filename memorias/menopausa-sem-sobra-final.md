---
name: menopausa-sem-sobra-final
description: Vídeos já chegam com a minutagem certa — nunca adicionar quadro congelado/sobra no fim
metadata:
  node_type: memory
  type: feedback
  originSessionId: 64aa195e-ff7b-454b-9244-a0ffeb85459c
  modified: 2026-12-10T13:42:10.899Z
---

Não deixar tempo extra depois do vídeo: a duração final tem de ser igual à do arquivo enviado.

**Why:** "todo vídeo que eu mando aqui já tem a minutagem certa" (10/12/2026). O pipeline segurava o último quadro por 0,8 s (TAIL).

**How to apply:** `TAIL = 0.0` em `compose.py` e `mix.py` da skill menopausa-reel-express (já feito em 10/12). Conferir com ffprobe que final ≈ src antes de entregar. Relacionado: [[menopausa-video-pronto]].

**14/12/2026, reforço:** "o vídeo que mandei já está com a minutagem certa, não alterar isso". Vale também para o início: a capa do Grupo não pode mais somar 0,5 s (ver [[menopausa-grupo-stories]]). Final = src exato, sempre.
