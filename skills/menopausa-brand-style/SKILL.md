---
name: menopausa-brand-style
description: Carrega o DNA editorial da Menopausa Cancelada (@menopausa.cancelada / Giovanna / MenoFarma) e valida decisões visuais. Use SEMPRE antes de editar, cortar, legendar, animar, sonorizar ou revisar qualquer vídeo/Reel da Menopausa Cancelada, e quando o usuário falar em "Meno", "Menopausa Cancelada", "aula ao vivo", "kit MenoFarma" ou mandar material bruto da apresentadora. Ponto de entrada das skills menopausa-*.
---

# Menopausa Cancelada — estilo da marca (ponto de entrada)

## 1. Localize a memória da marca
1. `./brand/menopausa-cancelada/` no projeto atual, se existir.
2. Senão, o caminho canônico: `C:\Users\leogi\Desktop\Instalar Skill Menopausa\marca\menopausa-cancelada\` (desde 02/11/2026; a pasta antiga "Post Meno 26.10 - Reels 1" sumiu)
   (se a pasta tiver mudado de lugar, pergunte ao usuário e atualize este caminho em todas as skills `menopausa-*`).

## 2. Leia, nesta ordem
| Arquivo | Para quê |
|---|---|
| `BRAND_DNA.md` | Regras verificadas, formatos F1–F5, lacunas. **Leia inteiro.** |
| `editing-profile.json` | Parâmetros por formato (ritmo, legenda, cores, CTA) + `learned_preferences`. |
| `feedback-log.json` | Correções e aprovações anteriores. Elas têm prioridade sobre o DNA quando são mais recentes. |
| `reference-library.json` | Referências com timecodes e evidência (`evidence/`). |
| `broll-library.json`, `audio-library.json` | Só quando for escolher B-roll, trilha ou SFX. |

## 3. Classifique o vídeo em um formato antes de qualquer decisão
F1 react em tela dividida · F2 selfie educativo · F3 bancada · F4 depoimentos · F5 lançamento · D institucional (sem referência: avise o usuário).
Na dúvida, pergunte. Cada formato tem ritmo, legenda (L1/L2/L3) e uso de B-roll próprios. **Não misture.**

## 4. Regras de validação
- Status `verificado` → seguir. `observado_1x` → seguir, mas citar no relatório. `hipotese` / `nao_verificado` / `null` → usar o default indicado e **declarar** que é default, nunca apresentar como padrão da marca.
- Hierarquia: aprovado pela equipe > export original > Reel publicado > guia > boas práticas genéricas. Tendência genérica nunca vence referência aprovada.
- Identidade feminina ≠ infantilização. Sem transições com efeito e sem elementos sem propósito.
- A voz original da apresentadora é intocável: nada de síntese, clonagem ou alteração do que foi dito.

## 5. Quem faz o quê
| Etapa | Skill | Motor |
|---|---|---|
| **Reel F2 completo e rápido (corte + motion + trilha + SFX)** | `menopausa-reel-express` | video-use + hyperframes |
| Analisar referências | `menopausa-reference-analyzer` | navegador + ffmpeg |
| Cortar pausas | `menopausa-intelligent-cuts` | `video-use` |
| B-roll | `menopausa-broll-selector` | Envato MCP |
| Trilha/SFX | `menopausa-sound-designer` | Envato MCP + ElevenLabs |
| Legendas/motion/CTA | `menopausa-motion-director` | `hyperframes` |
| QA + nota 0–100 | `menopausa-editing-qa` | ffmpeg + revisão visual |
| Aprender com feedback | `menopausa-learning-system` | `feedback-log.json` |

Ordem de edição (Etapa D do briefing): transcrever → cortes → narrativa → B-roll → trilha/SFX → motion/legendas → render → QA → entrega + relatório → aprendizado.
Confirme a estratégia em linguagem simples com o usuário antes de cortar (regra do video-use).
