---
name: menopausa-motion-director
description: Reproduz a linguagem aprovada de legendas, caixas de CTA, tela dividida, cartelas e textos animados da Menopausa Cancelada (sistemas L1/L2/L3, caixa vermelha "19:30 DA NOITE", caixa roxa "AULA", cartela 3D lilás/dourada). Use ao criar legendas, overlays, lower-thirds ou animações para vídeos da Menopausa Cancelada. Motor: hyperframes (ou PIL/ffmpeg via video-use).
---

# Diretor de motion — Menopausa Cancelada

Specs: `editing-profile.json > captions`, `cta_kit`, `palette`. Evidência visual: `evidence/instagram/*_zoom.jpg` (abra antes de desenhar).
Motor: skills `hyperframes` (composição, timing, GSAP) e `hyperframes-animation`. Para legenda simples, o `render.py` do video-use resolve (legenda sempre por último na cadeia).

## Sistema de legenda por formato (não misturar)
- **L1** (F1, F2, F4): branco, minúsculo, semibold, 1–3 palavras por vez, centralizado (~62% da altura; na linha da divisão quando há tela dividida), sombra suave. Ênfase: palavra-chave em MAIÚSCULA bold ~1,6×, emoji permitido.
- **L2** (F3 bancada): MAIÚSCULA bold com contorno preto, frase-chave em amarelo #E2D053, ~68% da altura.
- **L3** (F5 promo): MAIÚSCULA condensada, palavra ativa em caixa ameixa #4E0653 (karaokê), ~78% da altura.
- Fonte exata ⛔ não verificada: use uma sans geométrica bold (ex.: Montserrat/Poppins), declare como substituta e peça o arquivo de fonte à equipe.

## Kit de CTA (verificado em 3 formatos)
- Caixa vermelha #EA231E, branco bold em 2 linhas: “19:30 / DA NOITE”.
- Caixa roxa #602963: palavra-chave grande entre aspas (“AULA”, “CORAÇÃO”) + “COMENTE **AGORA MESMO**”.
- Pílula vermelha #E83439 “AO VIVO” sob o horário.
- Palavra-chave entrando em slide lateral (🟡 visto 1×).
- Cartela final promocional (🟡 1×, Perfil B): fundo fluido lilás #CFB5E2, faixa de pincel #804B96, texto 3D extrudado branco→dourado #F7D88B, botão 3D vermelho #AF2727 “LIVE AO VIVO”. Use só em peça promocional/convite de live.

## Regra absoluta: nenhum texto sobre o rosto (FB-20261026-01)
- Legenda, ênfase e caixas de CTA **nunca** tocam no rosto (testa ao queixo). Posicione pela detecção de rosto (OpenCV 4.x Haar, caixa +8% abaixo do queixo, 36 px de margem): em tela cheia, abaixo do queixo e acima de y=1690 (área da interface do IG); na tela dividida, na base da metade de cima.
- Se não houver espaço, diminua o texto. Nunca suba o texto para cima do rosto.
- Implementação de referência: `Post Meno 26.10 - Reels 1/edit/build_reel.py` (`face_track`, `place`, `face_check`). O render aborta se houver sobreposição.
- L1 com ~84 px; ênfase até 128 px, ajustada à largura útil de 960 px.

## Layout
- Tela dividida 50/50: B-roll em cima, apresentadora embaixo. O rosto nunca fica coberto por texto.
- React (F1): clipe em cima com crédito “@autor” pequeno + caixa de título branca arredondada com texto preto.
- Safe zone do Reels: nada essencial nos 12% inferiores nem nos 8% superiores (UI do Instagram).

## Movimento
- Sem transições com efeito entre planos (cortes secos verificados).
- Entradas curtas e funcionais. Easing e durações exatas ⛔ não medidos: default 150–250 ms ease-out para entrada, sem saída animada para legenda. Declare como default.
- Sincronize a entrada das caixas de CTA com a palavra falada (timestamp da transcrição).
