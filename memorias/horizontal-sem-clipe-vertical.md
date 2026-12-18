---
name: horizontal-sem-clipe-vertical
description: "Em versão 16:9, não usar clipe gravado na vertical (com fundo desfocado) para interiores; cada formato usa o material do seu formato"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 863cb3f6-cf52-49a5-a247-d01219dca181
  modified: 2026-12-14T20:19:02.106Z
---

Quando o material tem takes horizontais e verticais e o pedido é para entregar os dois formatos, a versão horizontal usa só takes horizontais nos ambientes (nada de vertical com fundo desfocado). O vertical pode recortar takes horizontais em 9:16. Também evitar trechos com câmera tremendo, girando rápido ou reenquadrando.

**Why:** o usuário reclamou dos clipes verticais de dentro das salas no vídeo horizontal do escritório Pedra Branca (2026-12-14) e dos trechos tremidos.

**How to apply:** manter uma lista de planos por formato; medir o movimento de câmera (escritorio-pedra-branca/analyze.py) e escolher janelas estáveis + vidstab. Projeto: Videos/pessoal/escritorio-pedra-branca. Ver [[videos-uso-pessoal]].
