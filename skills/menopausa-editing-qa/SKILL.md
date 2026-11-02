---
name: menopausa-editing-qa
description: Controle de qualidade de edições da Menopausa Cancelada. Mede o render (cortes, ritmo, loudness, true peak), compara com o editing-profile.json do formato e com as referências, e dá uma nota interna de 0 a 100 justificada com timecodes. Use depois de renderizar qualquer vídeo da Menopausa Cancelada e antes de entregar ao usuário.
---

# QA editorial — Menopausa Cancelada

## 1. Medição objetiva
```bash
python ~/.claude/skills/menopausa-editing-qa/scripts/qa_check.py "<C:/…/final.mp4>" --format <F1_react_split|F2_selfie_educativo|F3_bancada|F4_depoimentos|F5_lancamento> --profile "<brand>/editing-profile.json"
```
Use também a autoavaliação do video-use: `timeline_view.py` no **render** a ±1,5 s de cada corte (salto, pop de áudio, legenda escondida por overlay), primeiros e últimos 2 s.

Obrigatório: `verify/face_check.json` com 0 violações (nenhum texto sobre o rosto, regra absoluta). Confira também uma grade de quadros a olho.
Observação: o `cuts_per_10s` do `qa_check.py` (scene > 0,3) não conta jump cuts com punch-in. Conte os cortes pela EDL + as entradas e saídas de B-roll.

## 2. Revisão visual contra as referências
Abra os `evidence/instagram/*_sheet.jpg` do mesmo formato ao lado de um contact sheet do render. Confira: layout de tela dividida, sistema de legenda (L1/L2/L3), kit de CTA, cores da paleta, rosto livre de texto, safe zone.

## 3. Nota 0–100 (avaliação interna, não científica)
| Critério | Pontos | O que verificar |
|---|---|---|
| Ritmo narrativo | 20 | gancho → identificação → mecanismo → virada → CTA; cortes/10 s na faixa do formato |
| Naturalidade e precisão dos cortes | 20 | nenhuma palavra mutilada, respirações de ênfase preservadas, sem pop |
| Relevância dos B-rolls | 15 | substantivo concreto, 1,4–3 s, metade de cima, licenciado |
| Identidade visual e motion | 15 | legenda certa do formato, CTA kit, paleta, sem efeitos gratuitos |
| Trilha, SFX e mixagem | 15 | voz inteligível, ducking, true peak ≤ −1, LUFS (declarar se é default) |
| Coerência com referências aprovadas | 15 | parece feito pela equipe? compare lado a lado |

- Cada critério leva **nota + exemplo com timecode**. Nada de nota alta automática: sem evidência, a nota não passa da metade do critério.
- Desvio justificado pelo briefing → registre como decisão, sem penalizar.
- Problemas técnicos objetivos (pop, clip, legenda cortada, fora da safe zone) → corrigir e re-renderizar (máx. 3 passadas).
- Decisões editoriais ambíguas → listar para revisão humana.

## 4. Entrega
Relatório curto: nota por critério com timecodes, métricas do `qa_check.py`, defaults genéricos usados (ex.: LUFS, fonte substituta), licenças de B-roll/trilha/SFX e pendências. Depois do feedback do usuário → `menopausa-learning-system`.
