---
name: menopausa-abertura-comentarios
description: Abertura em motion com balões de comentário antes do vídeo — versão FINAL APROVADA 18/11/2026: 6 s, comentários entrando até o corte; template na skill menopausa-reel-express
metadata:
  node_type: memory
  type: project
  originSessionId: ac49da65-b5c9-4c97-96b4-dd7362909d25
  modified: 2026-11-18T13:27:12.397Z
---

Aprovada em 2026-11-18 ("aprovado, salva isso"). Foi feita para o "18.11 - Reels 12h", que fala sobre esquecer de tomar o suplemento.

**Fórmula:**
- **Duração:** 8 s de motion ("deixar 8 segundos de motion, daí corta pro vídeo").
- **Imagem:** uma foto da Gio enviada pela equipe, recortada (a aprovada foi a da camiseta Black Friday, pose pensativa), sobre fundo roxo com raios dourados.
- **Título:** "VOCÊ TAMBÉM / ESQUECE?".
- **Comentários:** 6 balões estilo Instagram pipocando ("Eu SEMPRE esqueço de tomar 😩", "Comprei e tá parado no armário 🙈"…), mais o selo "+2.347 comentários".
- **Saída:** zoom + flash branco e corta para o vídeo.
- **Capa:** o frame sem lettering (só a Gio no fundo) também foi entregue como imagem.

**Arquivos:**
- Template: `~/.claude/skills/menopausa-reel-express/examples/abertura-comentarios/`.
- Projeto: `Videos/pessoal/reels-1811-12h/edit/` (`intro/`, `final_mix.py`).

**Ajustes pedidos até aprovar:**
1. "refine o cabelo, ficou pixelado": o recorte em fundo branco precisa de `still_matte.py` + `unmix_white.py`, sem brilho claro em volta.
2. Duração de 8 s.
3. "não ficou com música e tem sfx que tem som a mais": a música vai do 1º quadro do motion até o fim, e entra um SFX só por card. O `mix.py` agora filtra isso por padrão.

**Why:** aprovado depois desses ajustes.
Depois da aprovação, um áudio pediu: abrir mais rápido (1º comentário já no 1º segundo) e cortar logo depois do último comentário, porque "tela estática faz as pessoas desistirem". Depois, pediram 6 s, "mantendo os depoimentos entrando até esses 6 segundos" e "não acrescentar, usar os que já tem". Ficou assim: os 6 comentários de 0,35 s a 5 s e o corte em ~5,5–6 s. Regra: **nada parado no motion**. Essa versão de 6 s foi a APROVADA final ("aprovado, salva isso e coloca no reels de 12h"), com a foto da Gio sorrindo de frente com a camiseta Black Friday.
**How to apply:** pedido de "balões/comentários antes do vídeo" → copiar o template, trocar os textos dos comentários pelo tema da fala e a foto da Gio. Ver [[menopausa-motion-oferta]] e [[menopausa-corte-respiros]].
