---
name: menopausa-sound-designer
description: Trilha, SFX e mixagem para vídeos da Menopausa Cancelada. Busca primeiro em material licenciado (Envato MCP / audio-library.json) e só gera SFX na ElevenLabs quando isso traz vantagem real, com cache e orçamento. Use ao sonorizar, mixar ou escolher música para um vídeo da Menopausa Cancelada.
---

# Sound designer — Menopausa Cancelada

Memória: `audio-library.json` + seção 8 do `BRAND_DNA.md`.
**Atenção:** trilha, SFX e níveis da marca estão ⛔ NÃO ANALISADOS (o áudio do IG não é mensurável). Até chegarem exports originais, tudo aqui é default declarado, não padrão da marca.

## Prioridades
1. A voz da apresentadora manda. Nunca sintetizar, clonar ou alterar a fala. Narração extra só com autorização explícita.
2. Limpeza convencional quando preciso: highpass ~80 Hz, de-noise leve, compressão suave, normalização.
3. Trilha: função > gosto. Busque no Envato MCP (`mcp__envato__search_music`) por mood/tempo coerentes com o formato (ex.: F2 educativo → `mood: inspiring|chill`, `tempo: Medium (90-110 BPM)`, `vocals_in_audio: No Vocals`). **Nunca** reutilize a música de um Reel de referência sem licença.
4. SFX: primeiro o licenciado (`audio-library.json`, `mcp__envato__search_sound_effects`). Gere na ElevenLabs só se faltar algo específico (whoosh suave para o slide do “EU QUERO”, impacto leve para a caixa “19:30 DA NOITE”, riser discreto antes do CTA).

## Mix (defaults até calibrar)
- Voz em −14 LUFS integrado (Reels), true peak ≤ −1 dBTP. Medir: `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -`.
- Trilha com ducking ≥ 12 dB sob a voz. SFX nunca mais alto que a fala.
- Referência medida: o export de depoimentos estava em −23 LUFS (mais baixo que o padrão de plataforma). Pergunte à equipe se é proposital antes de copiar.

## ElevenLabs SFX
```bash
python ~/.claude/skills/menopausa-sound-designer/scripts/sfx_generate.py --prompt "<descrição>" --duration 0.8 --out "<projeto>/edit/sfx/<nome>.mp3" --library "<brand>/audio-library.json"
```
- O prompt sempre descreve: natureza, intensidade, duração, acústica (seco ou com reverb), contexto, ataque e decaimento. Ex.: `"soft airy whoosh, gentle, 0.6 s, dry, no reverb, quick fade-in, smooth tail, for a text sliding into frame in a calm educational video"`.
- O script usa cache por hash (não gera duplicado), respeita `budget.elevenlabs_sfx_max_generations_per_project` e pede `--allow-over-budget` acima do limite: **peça autorização ao usuário antes** de usar essa flag.
- A chave vem de `ELEVENLABS_API_KEY` e nunca é impressa. Ela não tem `user_read` (não dá para ver a cota). Se a geração der 401/403, avise que falta a permissão de sound generation.
- Registre cada geração em `audio-library.json > generated_cache` (o script faz isso) e marque `approval` depois do feedback.
