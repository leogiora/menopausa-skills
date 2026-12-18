---
name: menopausa-corte-respiros
description: "Corte de respiros da Menopausa — scripts/breaths.py (envelope + agudos), folga 0,12/0,10 s, sem micro-cortes; retomadas achadas e conferência transcrevendo a saída"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ac49da65-b5c9-4c97-96b4-dd7362909d25
  modified: 2026-11-17T21:07:29.158Z
---

Em 17/11/2026 (IMG_5084, 5085, 5087) vieram três reclamações:
- "cortou falas"
- "ficou cortado errado os respiros... se atente a isso"
- "porra, tá cortando palavras... tô tendo que te mandar já cortado?"

Causa: as palavras não sumiam, mas os cortes deixavam 0,01–0,04 s de folga. O arredondamento de quadro e o fade de 30 ms de cada emenda comiam o começo e o fim das palavras, principalmente o /s/ ("dia(s)", "(s)ó", "depoi(s)"). Antes disso, os tempos do Whisper large-v3 (~0,15 s adiantados) já tinham feito o corte pegar fala de verdade.

Como cortar agora:
- Usar `scripts/breaths.py` da skill menopausa-reel-express, depois `build_base.py --nocut --drop <lista>`.
- **Detecção de fala:** pelo envelope cheio E pela faixa de 3,5–7,8 kHz (pega /s/ /f/), com limiar relativo ao piso de ruído e ao nível da fala. O respiro não conta como fala.
- **Folga:** `--out 0.12 --inn 0.10`, alinhada para dentro na grade de 30 fps.
- **Sem micro-cortes:** se ela fala sem pausa, quase não há o que cortar, e tudo bem. 5085: 3 cortes. 5087: 5 cortes mais a retomada.
- **Retomadas e erros:** procurar lacuna longa ou palavra esticada ("comunidade@48–50 s") e transcrever o trecho de novo isolado. Cortar do fim da palavra boa até antes do recomeço (`--extra`). Arrumar a transcrição do trecho na mão.
- **Conferência:** antes de entregar, transcrever a SAÍDA e comparar com difflib. Também olhar o nível antes e depois de cada corte.
- **Stories "só corte":** usar `--nopunch`.

**Why:** fala cortada irritou muito; o pedido foi atenção específica nisso.
**How to apply:** em todo vídeo bruto da Menopausa, antes do render. Ver [[menopausa-grupo-stories]].
