# Auditoria de ferramentas e integrações (2026-10-26)

| Item | Estado | Detalhe |
|---|---|---|
| ffmpeg / ffprobe | ✅ 9.0 (gyan full) | Cortes, loudness (ebur128), silencedetect, render. drawtext avisa sobre o Fontconfig, mas funciona. |
| Python 3.14 + faster-whisper 1.2.1 | ✅ com ressalva | `av.open(metadata_errors=…)` quebra ao abrir mídia direto: decodificar para WAV 16 kHz com ffmpeg e passar o array. Qualidade “small” serve para triagem; para corte por palavra, usar ElevenLabs Scribe (video-use). |
| Node 24 | ✅ | HyperFrames (motion) roda via `npx hyperframes`. |
| Skill **video-use** | ✅ instalada | Motor de corte (transcrição Scribe por palavra, EDL, render, legendas). As skills Menopausa a estendem, não a substituem. |
| Skills **hyperframes*** | ✅ instaladas | Motor de motion/legendas animadas/cartela 3D. |
| Skill **media-use** | ✅ instalada | Resolução de BGM/SFX; aqui a música e os SFX vêm do Envato e da ElevenLabs. |
| **Envato MCP** | ✅ conectado (só busca) | `search_stock_video`, `search_music`, `search_sound_effects`, `search_video_templates`, `search_graphics`, `search_graphic_templates`, `search_photos`, `search_fonts`, `search_3d`. Retorna título, autor e link elements.envato.com. **Não baixa nem licencia**: o download e a licença são feitos pela equipe na conta Envato e o arquivo é colocado no projeto. |
| **ElevenLabs** | 🟡 chave presente | `ELEVENLABS_API_KEY` no ambiente do usuário (valor nunca exibido). A chave **não tem a permissão `user_read`**, então cota e consumo não podem ser consultados pela API. A permissão de geração de SFX não foi testada para não gastar créditos: testar na primeira geração real. |
| **Premiere Pro 2026** + After Effects 2026 + Media Encoder + UXP Developer Tools | ✅ instalados | Integração viável sem plugin: exportar a EDL do video-use como **FCP7 XML / CMX3600** para importar no Premiere. Ainda não testado. |
| Instagram oficial | 🟡 parcial | A página pública abre sem login: lista de posts, legenda, data, curtidas e quadros de vídeo (360p) via canvas. **O áudio chega zerado** (origem cruzada) e não foi contornado. Destaques e stories exigem login: não examinados. Nenhum arquivo foi baixado. |

## Como reanalisar o Instagram
Ver `~/.claude/skills/menopausa-reference-analyzer/SKILL.md`. Script de navegador `scripts/ig_scan.js` → `decode_report.py` → `frame_cuts.py`.

## Custos e limites
- ElevenLabs: limite de gerações por projeto em `audio-library.json > budget`. Cache por hash do prompt (`menopausa-sound-designer/scripts/sfx_generate.py`).
- Envato: as buscas não têm custo; downloads dependem da assinatura da equipe.
