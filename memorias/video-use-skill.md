---
name: video-use-skill
description: Skill video-use (browser-use) instalada em ~/Developer/video-use para edição de vídeo por conversa; transcrição via ElevenLabs Scribe
metadata:
  node_type: memory
  type: project
  originSessionId: ce9d3c0b-bdf1-49fa-a494-099d090776df
  modified: 2026-10-05T21:08:44.682Z
---

Skill `video-use` (github.com/browser-use/video-use) instalada em 2026-10-05:
- Repo em `C:\Users\leogi\Developer\video-use`, ligado por junction em `~/.claude/skills/video-use` (Windows: junction no lugar de symlink).
- Dependências Python instaladas com `pip install -e .` (Python 3.14). ffmpeg 9.0 já existe no PATH.
- `.env` na raiz do repo tem a chave da ElevenLabs (ignorado pelo git). Atualizar com `git pull --ff-only`.
- Saídas sempre em `<pasta_dos_videos>/edit/`.
- A skill só edita material gravado (transcreve, corta, aplica cor, legenda, animações). Ela não gera locução: para isso uso a API de TTS com a voz padrão de [[elevenlabs-locucao]].

**Why:** o usuário dedicou um chat só para criação de vídeo (Pro Edition, ver [[pro-edition-perfis-de-edicao]]).
**How to apply:** em pedidos de edição de vídeo, carregar a skill video-use. Permissões da chave OK para TTS, vozes e speech_to_text (testado 2026-10-05); user_read falta, mas não é essencial.
