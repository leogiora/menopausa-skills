---
name: menopausa-card-sem-legenda
description: Nos Reels da Menopausa, quando um card/float está na tela não há legenda (ela repete o card); legenda nunca desce perto da UI do Insta
metadata:
  type: feedback
---
Card na tela = sem legenda. O compose.py faz isso por padrão (FB-20261112-02); `cap_with_cards: true` reverte.
**Why:** em 12/11/2026 o usuário viu "+10 ATIVOS" com a legenda "é pensando em" embaixo e o checklist com a legenda descendo muito: "quando aparecer um card na tela, não precisa ter legenda também... a legenda descendo muito vai tapar no insta... preciso desse feeling de composição".
**How to apply:** não empurre legenda para baixo de cards (nada de cap_y para isso). A janela do card vai do primeiro item até ~2–3 s depois do último, depois a legenda volta. Isso substitui a regra antiga "toda palavra falada tem legenda" quando há card na tela. Ver [[menopausa-box-salto]].
