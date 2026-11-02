---
name: menopausa-intelligent-cuts
description: Corte de pausas e jump cuts no ritmo da Menopausa Cancelada, calibrado pelos Reels de referência e pelo feedback. Use ao cortar material bruto da apresentadora da Menopausa Cancelada (selfie, bancada, react, depoimento). Estende a skill video-use; não a substitui.
---

# Cortes inteligentes — Menopausa Cancelada

O motor é o **video-use** (transcrição Scribe por palavra → `takes_packed.md` → `edl.json` → `render.py`). Siga as Hard Rules dele: nunca cortar dentro de palavra, padding de 30–200 ms, fade de 30 ms, confirmar a estratégia antes de cortar.
Esta skill só define **quanto e onde** cortar no estilo da marca.

## 1. Carregue os parâmetros
`editing-profile.json > formats.<formato>` + `cuts_engine_defaults` + `learned_preferences` (memória: ver `menopausa-brand-style`).

## 2. Ritmo-alvo por formato (verificado nas referências)
| Formato | Cortes/10 s | Plano mediano | Tratamento |
|---|---|---|---|
| F1 react | 1,5–2,0 | ~3 s | O trecho react fica contínuo. Na explicação, corte as pausas mortas. |
| F2 selfie | 1,1–3,0 | 1,5–4 s | Jump cuts com punch-in/out alternado (escala 1,0 ↔ ~1,15) para esconder o pulo. |
| F3 bancada | 0,4–1,1 | take longo | **Não picotar.** Corte só erros e retomadas. Takes de 40–97 s sem corte são o padrão. |
| F4 depoimentos | 1,8–2,6 | 2,4–3,6 s | Um bloco por cliente. Preserve pausas emocionais e não edite o sentido do relato. |
| F5 lançamento | ~0,6 | plano aberto | Contínuo. |

## 3. Pausas: sem limiar fixo
`cuts_engine_defaults` ainda é **genérico (não calibrado)**: o áudio das referências não pôde ser medido. Até chegarem exports originais:
- Silêncio ≥ 400 ms entre frases → candidato a corte. 150–400 ms → só com checagem visual. < 150 ms → não cortar.
- **Preserve** (não corte): pausa antes de revelação ou número de impacto, pausa após pergunta retórica, respiração que antecede uma ênfase, risos.
- **Remova**: hesitações (“é…”, “né…” soltos), retomadas, frases repetidas (fique com a melhor tomada).
- Padding: 50 ms antes / 80 ms depois (ajuste para cima se ficar robótico).
- Cheque cada corte com `timeline_view.py` (forma de onda + quadros) para não picotar sílaba nem cortar no meio de um gesto.

## 4. Depois do corte
- Compare o resultado com a faixa do formato: `python ~/.claude/skills/menopausa-reference-analyzer/scripts/analyze_video.py <preview.mp4>`.
- Fora da faixa → ajuste ou justifique no relatório (o briefing pode pedir outro ritmo).
- Feedback “robótico” / “corrido” / “arrastado” → registre via `menopausa-learning-system` com o diagnóstico medido (duração da pausa, padding, continuidade visual).
