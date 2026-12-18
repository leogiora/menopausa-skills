---
name: menopausa-video-pronto
description: Vídeos da Menopausa chegam cortados, com cor e minutagem certa; não cortar/gradear sem pedido; B-roll em tela dividida metade/metade
metadata:
  type: feedback
---
Desde 03.12: o usuário sempre manda o vídeo da Menopausa já cortado, com color e minutagem correta. Se precisar mudar algo, ele avisa.

**Why:** ele faz o corte e a cor antes; meu trabalho é só a camada de motion/legenda/B-roll/trilha.
**How to apply:** `build_base.py --nocut --nograde`, sem drop de respiro, saída com a duração do original. B-roll voltou para tela dividida "metade metade" (`splits` type broll), não card flutuante; continuar sem repetir clipe ([[menopausa-broll-variar]]).
