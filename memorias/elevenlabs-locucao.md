---
name: elevenlabs-locucao
description: "ElevenLabs para locução de vídeos — chave na env var de usuário ELEVENLABS_API_KEY, conta com 12 vozes clonadas pt"
metadata:
  node_type: memory
  type: reference
  originSessionId: ce9d3c0b-bdf1-49fa-a494-099d090776df
  modified: 2026-10-05T21:03:57.453Z
---

Chave da ElevenLabs salva como variável de ambiente de usuário do Windows `ELEVENLABS_API_KEY` (ler com `[Environment]::GetEnvironmentVariable('ELEVENLABS_API_KEY','User')` se o processo não enxergar). Permissões text_to_speech e voices_read liberadas em 2026-10-05.

A conta tem ~1100 vozes salvas (222 em pt), incluindo 12 clonadas pelo usuário com nomes tipo cor/número: Azul 4, ague, armarelo 6, branc 10, carec 14, colombi 13, listrad 11, pret 7/8/9, preto 5, ty. Usar modelo `eleven_multilingual_v2` (ou mais novo) para pt-BR.

**Voz padrão: Yuri — Deep, Imposing and Confident (`WSBwiRQRmi2mEG7BfKwS`)**, escolhida pelo usuário em 2026-10-05 para vídeos curtos de Instagram (queria voz séria e masculina; Yuri tem o ritmo mais rápido das 6 testadas). Usar sempre, salvo pedido diferente. Alternativa: Eric (`JcJSwKJ3l1HpINgnIA4X`).

Uso: locução dos vídeos do Pro Edition — ver [[pro-edition-perfis-de-edicao]].

**Permissões faltando (testado 2026-10-30):** a chave não tem `music_generation` nem `sound_generation` (HTTP 401). Para SFX, usar o conector ElevenLabs do app (`creative_generate_in_flow`, node_type `sfx`, model `eleven_text_to_sound_v2`) e baixar o `content_url` retornado por `creative_get_flow_run_status`. Música não sai por nenhum dos dois: usar a pasta de trilhas da equipe (ver [[menopausa-trilhas-locais]]).
