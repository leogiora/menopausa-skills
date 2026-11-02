---
name: menopausa-broll-selector
description: Escolhe B-roll para vídeos da Menopausa Cancelada relacionando a transcrição ao DNA da marca e pesquisando no Envato MCP. Use quando uma edição da Menopausa Cancelada precisar de imagens de apoio, stock, renders médicos 3D ou detalhes de objeto.
---

# Seletor de B-roll — Menopausa Cancelada

Memória: `broll-library.json` + seção 5 do `BRAND_DNA.md` (ver `menopausa-brand-style`).

## Regras verificadas nas referências
- Layout: **tela dividida 50/50, B-roll em cima, apresentadora embaixo**. Legenda na linha da divisão. Corte seco de entrada e saída.
- Duração: 1,4–3 s por inserção.
- Gatilho: um **substantivo concreto falado** (tomada, glicose, inflamação, neurônio, DHA, coração). A legenda mostra essa palavra.
- Não usar B-roll: no corpo do F3 (bancada), em depoimentos (F4) e quando a apresentadora está gesticulando com o produto ou fazendo o CTA.
- Categorias aprovadas: mulher madura/idosa em situação de sintoma · render médico 3D (órgãos com brilho vermelho de dor, cérebro, neurônios, moléculas) · detalhe de objeto · clipe de humor de terceiro só no gancho do F1, com crédito.

## Primeiro: a biblioteca da equipe
`C:\Users\leogi\Downloads\Brolls - Menopausa` (82 clipes já baixados: Envato, Pexels, Adobe Stock, IA) e `Downloads\Brolls - 2026`. Busque ali pelo nome do arquivo **antes** do Envato MCP. Registre o uso em `broll-library.json` como `biblioteca_equipe`.

## Processo por frase
1. Na transcrição (`takes_packed.md`), marque frases com substantivo concreto e benefício narrativo. Limite inicial: 1 inserção a cada ~6–10 s no F2 e só na explicação do F1 (consulte `learned_preferences` antes: “muito B-roll” reduz isso).
2. Busque no Envato MCP (`mcp__envato__search_stock_video`), em pt-BR e em inglês: `{"searchTerms": "...", "filters": {"orientation": "vertical"}}`. Para renders: `"3d brain neurons"`, `"inflammation body red glow"`, `"dha molecule"`. Para pessoas: `"mature brazilian woman forgetful"`, `"senior latina woman headache"`.
3. Avalie: mulher brasileira madura e realista? Coerente com a fala? Nada estereotipado ou publicitário demais? Funciona cortado na metade de cima?
4. Registre os escolhidos em `broll-library.json > items` (url, autor, frase, keyword, in/out, `license.status: "pendente"`).
5. **O MCP só pesquisa.** Peça ao usuário para baixar e licenciar na conta Envato e colocar os arquivos no projeto. Depois, marque `licenciado` com a prova da licença.
6. Nunca use preview com marca-d'água no render final. Sem arquivo licenciado = sem inserção (avise no relatório).
