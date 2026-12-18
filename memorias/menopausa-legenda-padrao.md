---
name: menopausa-legenda-padrao
description: Legenda padrão Menopausa = karaoke_caps (#650070) — maiúscula, palavra falada na caixa roxa; nunca a L1 minúscula
metadata:
  type: feedback
---
Todo vídeo da Menopausa (Reels, CTAs, Stories) usa `"caption": "karaoke_caps"` + `"karaoke": "#650070"` no beats.json.
**Why:** em 19/12/2026 saiu sem isso (L1 minúscula, padrão antigo do compose) e o usuário reprovou: "a legenda está errada, não é igual o nosso padrão".
**How to apply:** ao montar beats.json do zero (as pastas antigas de projeto podem ter sido apagadas), sempre incluir as duas chaves. Ver [[menopausa-trilhas-variar]].
