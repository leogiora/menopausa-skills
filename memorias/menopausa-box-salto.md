---
name: menopausa-box-salto
description: Muita coisa na tela (lista, ingredientes, CTA) → Gio salta para box no topo, cards e legenda embaixo sem sobrepor
metadata:
  type: feedback
---

Em 2026-11-11 (Black November Reels 3), ele reprovou os cards em cima do vídeo ("caixinha muito feia") e o CTA de comentar sobrepondo a legenda: "quando aparecer muita coisa na tela, pode fazer ela saltando da dela e mostrando os cards, e com a legenda bem ajustada, tudo no espaço".

**APROVADO** em 2026-11-11 ("aprovado, salva isso"). Detalhes que ficaram:
- a box sai dissolvendo, sem zoom de volta;
- enquadramento com foco ~800 (menos teto, mais liquidificador/mãos);
- ingredientes em `grid` numerado com "+ MUITOS OUTROS" dourado entrando cedo;
- exemplo em `examples/BN-Reels3.beats.json` da skill.

**Why:** os cards sobre a imagem ficavam apagados e brigavam com a legenda.
**How to apply:**
- Use `"insets"` do menopausa-reel-express (box grande no topo mostrando a ação, fundo roxo).
- Ponha a legenda logo abaixo da box e os cards (checklist/grid/boxes) embaixo dela.
- O CTA de comentar vai sempre dentro do inset.
- Não confundir com a zona segura, que continua descartada ([[instagram-safe-zone]]).
- Caixas aprovadas: [[menopausa-caixas-aprovadas]].
