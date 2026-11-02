---
name: video-use-sync-audio
description: Nunca mixar a voz a partir do áudio do base.mp4 do video-use (concat AAC deriva); montar do original com atrim e medir a sincronia
metadata:
  type: feedback
---

Ao mixar trilha/SFX num vídeo cortado pelo video-use, **não** use o áudio do `base.mp4` como fonte da voz. Ele é um concat `-c copy` de pedaços AAC. Decodificado de forma corrida (ffmpeg `-i base.mp4` num filtergraph), cada emenda soma ~20 ms de priming do encoder. No IMG_4370 (19 trechos), a voz chegou a atrasar ~0,27 s no fim.

**Why:** em 2026-10-30 o usuário pediu "cheque se a voz dela não está dessincronizada". A medição confirmou a deriva, e a versão que ele já tinha aprovado estava errada.

**How to apply:** montar a voz a partir do arquivo original com `atrim=start=s:duration=d` por trecho, usando `d` = duração real do trecho de vídeo (nb_frames/30). Somar 1 quadro de atraso, porque o trecho extraído começa no quadro seguinte. Implementação de referência: `Videos/pessoal/img4370/edit/mix.py`. Antes de entregar, rodar a medição `verify/sync_check.py`: correlação de áudio + casamento de quadro contra o original. O áudio deve dar offset constante, igual ao da imagem. Ver [[video-use-skill]].
