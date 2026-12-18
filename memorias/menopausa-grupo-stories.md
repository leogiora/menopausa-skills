---
name: menopausa-grupo-stories
description: "Versões Grupo/Reels/Stories da Menopausa — grupo leva capa (quadro bom da Gio, sem título, 1º quadro); stories = edição completa (+ caixinha de pergunta se responder uma); CTAs diferentes por versão"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 37940112-fbe1-48c6-8b12-d55ac642165d
  modified: 2026-11-17T19:29:44.773Z
---

Regras dadas em 2026-11-17 (IMG_5084/5085):
- Vídeo com duas CTAs gravadas → versões com a **mesma legenda/cards**; só muda a CTA (Reels = "link na bio", Grupo = "link aqui embaixo").
- **Grupo** = edição completa + **capa no início**: um quadro bom da Gio, **sem título** ("tem que ser um frame da gio, bom", "sem titulo"; "geralmente é o primeiro ou último frame"). `cover.py` (padrão desde 14/12) troca só o 1º quadro pela capa, SEM aumentar a duração (o antigo +0,5 s alterava a minutagem; `--prepend` só se ele pedir).
- **Stories** = edição COMPLETA (legenda, caixas, B-roll), igual ao Reels. A regra antiga "stories só corte" foi derrubada em 2026-12-12 ("cade o restante da edição?").
- Stories que respondem a caixinha: pôr a **caixinha de pergunta do Insta** no topo no começo (PNG em `Videos/pessoal/stories-1212/edit/askbox.png`, overlay com ffmpeg; `"nocap": [[0, fim]]` no beats.json tira a legenda nesse trecho).
- Organizar as entregas em pasta: `Downloads/<dd.mm> - Menopausa/IMG_xxxx/`.

**Why:** a capa é a miniatura do vídeo no WhatsApp; título em cima foi recusado.
**How to apply:** sempre que vier "grupo", "stories" ou duas CTAs. Ver [[video-sem-confirmacao]] e [[menopausa-card-sem-legenda]].
