---
name: menopausa-reference-analyzer
description: Analisa vídeos de referência da Menopausa Cancelada (Reels públicos do @menopausa.cancelada ou exports originais da equipe) e registra padrões com evidência e timecode em reference-library.json e BRAND_DNA.md. Use quando o usuário mandar um vídeo aprovado, pedir para "estudar/analisar referências", indicar um Reel como modelo ou quando o DNA tiver lacunas.
---

# Analisador de referências — Menopausa Cancelada

Memória da marca: ver o passo 1 de `menopausa-brand-style`. Grave só o que você **mediu ou viu**: sem timecode, não é padrão.

## A. Export original / arquivo local (preferível: tem áudio e resolução cheia)
```bash
python ~/.claude/skills/menopausa-reference-analyzer/scripts/analyze_video.py "<C:/caminho/video.mp4>" --json "<brand>/evidence/local/<nome>_metrics.json"
```
Mede cortes (scene > 0,3), duração de planos, pausas (silencedetect −35 dB / 0,2 s) e loudness (EBU R128). Use caminho Windows (`C:/…`), não `/c/…`.
- Contact sheet: `ffmpeg -i in.mp4 -vf "fps=1/5,scale=220:-1,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=6x2" -frames:v 1 sheet.jpg`. Leia a imagem com Read.
- Transcrição rápida: faster-whisper (decodifique antes para WAV 16 kHz; `av.open` direto quebra nesta máquina). Para corte por palavra, use Scribe via video-use.
- Pausas e respiração: compare `pauses_seconds` com a fala da transcrição. É isso que calibra `cuts_engine_defaults`.

## B. Reel público no Instagram (sem login, sem download)
1. `mcp__Claude_Browser__navigate` até `https://www.instagram.com/menopausa.cancelada/` e liste os links: `[...new Set([...document.querySelectorAll('a[href*="/reel/"]')].map(a=>a.getAttribute('href')))]`.
2. Em cada Reel (dá para usar até 4 abas em paralelo): cole `scripts/ig_scan.js` no `javascript_tool`, consulte `cutProgress` até `cutDone` e rode `await window.report()`.
3. O resultado é grande e o harness salva em arquivo. Então: `python scripts/decode_report.py <arquivo_salvo> <brand>/evidence/instagram` → `<id>_sheet.jpg` + `<id>.json`.
4. `python scripts/frame_cuts.py <brand>/evidence/instagram/<id>.json` → cortes, plano mediano, cortes/10 s.
5. Tipografia: `await window.zoom([t1,t2,…])` → decode → Read. Cores: amostre pixels com PIL nos zooms.

Limites conhecidos (não contornar):
- O áudio do IG chega zerado no WebAudio (origem cruzada) → áudio é ⛔ NÃO ANALISADO. Peça o export.
- 360p comprimido: cores ±10 por canal; punch-ins sutis podem escapar do detector.
- Screenshots do painel falham com a janela minimizada. Por isso o canvas é o caminho.
- Destaques e stories exigem login: não examinar.
- Lives (horas de duração) não são referência de edição: o script pula vídeos com mais de 400 s.

## C. Registrar
1. `reference-library.json`: uma entrada por vídeo (url/caminho, data, formato, `approval`, `priority`, timecodes, cortes, elementos, evidência, `confidence`, notas).
2. `BRAND_DNA.md`: promova a ✅ VERIFICADO só o que aparece em ≥2 vídeos. O que aparece uma vez fica 🟡. Atualize a tabela de ritmo e o histórico.
3. `editing-profile.json`: ajuste faixas (`cuts_per_10s`, `shot_median_s`, etc.) e o `status`.
4. Formato novo → crie um perfil novo (`formats.F6_…`) em vez de misturar com um existente.
