---
name: menopausa-reel-express
description: Edição rápida e completa de Reel da Menopausa Cancelada (selfie/F2 da Gio): corte de respiro, legendas L1 animadas, painéis de motion em tela dividida presos à fala, B-roll, trilha em 2 atos, SFX e CTA, renderizado fora do Premiere, com um comando. Use quando o usuário mandar um vídeo bruto da Gio/Menopausa pedindo "motion", "edição completa", "legenda animada", "trilha e SFX" ou "igual ao IMG_4370". Caminho aprovado (IMG_4370, 30/10/2026); substitui o vai-e-vem das skills hyperframes/video-use para esse formato.
---

# Reel express — Menopausa Cancelada

Um comando faz tudo, e o único arquivo por vídeo é o roteiro `beats.json`. O seu trabalho é **ler a fala e escolher os painéis**.
Exemplo completo e aprovado: `examples/IMG_4370.beats.json`.
Tempo de máquina medido no IMG_4370 (75 s): corte 78 s, montagem 27 s, lint 3 s, render 3 min 12 s, mixagem 8 s, sincronia 21 s, ≈ 6 min no total. O resto é você lendo a fala e escrevendo o `beats.json`.

## Regras de velocidade
- **Não** carregue `hyperframes*`, `video-use` nem o DNA completo da marca, e **não** faça entrevista. Tudo que este formato precisa está aqui.
- Leia só as entradas novas do `feedback-log.json` da marca (depois de FB-20261030-04).
- Não peça confirmação: recebeu o vídeo, entregue pronto (memória `video-sem-confirmacao`). Mande uma linha de status a cada etapa.
- Monte o `beats.json` reaproveitando o exemplo. Só escreva HTML/CSS novo se nenhum componente servir (ver "Componente novo").

## Passo a passo
`S=~/.claude/skills/menopausa-reel-express/scripts`. Projeto em `C:\Users\leogi\Videos\pessoal\<nome>\edit\` (memória `videos-uso-pessoal`).

1. `mkdir -p <projeto>/edit && cd <projeto>/edit && python -X utf8 $S/run.py <video.MOV>`
   - Transcreve (Scribe), corta os respiros e para, porque ainda não há `beats.json`.
   - Gera `takes_packed.md` (fala com tempo de origem) e `words_out.txt` (cada palavra com o tempo de saída).
2. Ache retomadas e gagueiras no `takes_packed.md`. Se houver, rode de novo com `--drop a-b,c-d` (tempos de origem, cortando onde o envelope do áudio cai entre as palavras).
3. Escreva o `beats.json`, copiando o exemplo e trocando textos, palavras e tempos pela fala nova.
4. `python -X utf8 $S/run.py <video.MOV> --from compose` faz montagem → lint → render → mixagem → sincronia → entrega.
   - Na primeira vez com uma combinação nova de painéis, use `--snap t1,t2,...` (1 instante por painel) e confira `verify/snaps/contact-sheet.jpg` antes de render longo.
5. Entregue: `final_mobile.mp4` (< 30 MB) com SendUserFile e o caminho do 1080p, que `run.py` copia para `Downloads/<nome> - final 1080x1920.mp4`. Anote no `feedback-log.json` da marca o que o usuário disser.

Ajuste de um painel depois da entrega: edite o `beats.json` e rode `--from compose`. Ajuste só de som: `--from mix` (cerca de 1 min, sem render).

## beats.json
- **Tempos:**
  - número (segundos de saída)
  - `"palavra@7.4"` (a palavra falada mais perto de 7,4 s)
  - `"palavra@7.4+0.05"`
  - `"cut:N"` (N-ésimo ponto de corte)
  - `"end"`
- **Janelas da tela dividida** (`from`/`to`): comece e termine em `cut:N` sempre que der, para esconder o pulo. Janelas coladas compartilham o mesmo enquadramento da Gio.
- **B-roll:** `"broll": "<arquivo>"` da biblioteca `C:\Users\leogi\Downloads\Brolls - Menopausa` (opcional `broll_in`, `"shade": "left"`). Use só com substantivo concreto falado.
- **B-roll em tela cheia:** `"full": true` na janela de `broll` (1080×1920, a Gio some, sem sombra). Misture com metade/metade quando ele pedir "alguns momentos tela inteira" (08.12 daqui a pouco v2).
- **`emphasis`:** `[tokens falados, texto na tela]`. Agora, hoje, amanhã, obrigatória e menopausa já são automáticos. Palavra que um painel mostra grande sai da legenda sozinha.
- **`act2`:** onde a trilha vira urgência/CTA (normalmente `cut:` antes do "garante/corre"). `music_a`/`music_b` vêm da pasta da equipe.
- **SFX:** automáticos por componente. `"whoosh": true` no painel põe whoosh na entrada. Extras: `"sfx": [["pop", 12.3, -9]]`.

| Tipo | Campos | Quando usar |
|---|---|---|
| `title` | `title`, `title_at`, `sub{text,at}`, `badges[{icon,label,at,pulse}]` | apresenta o produto ou ativo; selos nos benefícios |
| `chart` | `label`, `marker{text,at}`, `draw_from`, `end{text,at}`, `then{at,items[],stamp}` | "depois de X, cai/piora" → solução |
| `stack` | `items[{text,at}]`, `stamp{text,at}` | lista curta + palavra de impacto carimbada |
| `typing` | `text`, `at`, `slot`, `word{text,at,out}` | esquecimento, palavra que some |
| `fridge` | `open`, `dots`, `q` | "abriu a geladeira e esqueceu" |
| `counter` | `pre`, `count_from`, `count_to`, `at`, `end`, `items[{icon,text,at}]` | "daqui a X anos", itens que vão borrando |
| `toasts` | `head`, `title`, `sub`, `times[]` | pedidos chegando, prova social |
| `fly` | `title`, `sub`, `count`, `whoosh_at`, `stamp{text,at}` | "pedidos voando" + palavra de ação |

Faixa de baixo, em tela cheia (`lower`):
- `live{at,switch,until}`: pílula AO VIVO → LIVE ENCERRADA.
- `cta{from,to,corre,button{text,at},tag{text,at}}`: CORRE! → botão → tag.
- `end{text,at}`: LINK AQUI EMBAIXO, segura 0,8 s congelado no fim.

**Layout "flutuante" (Gio em tela cheia, sem tela dividida):** refs `DeA2TqVtXDs` e `DZ6uW5fBWkw`, primeiro uso no IMG_4402 (`Videos/pessoal/img4402/edit/beats.json`). Use `"floats": [...]` no lugar de `splits`. Cada float fica entre o queixo e a faixa de legenda (y ≤ 1440), calculado pelo rosto.

| Tipo | Campos | Quando usar |
|---|---|---|
| `lens` | `feature` (eye/forehead/mouth), `at`, `img`, `zoom`, `r` | gancho "seus olhos/testa/boca": círculo sobre o traço; com `img` mostra a foto de pele envelhecida presa ao traço quadro a quadro (YuNet, `models/`; FB-20261030-07/09), sem `img` amplia o rosto |
| `word` | `word`, `at`, `pre{text,at}`, `sub{text,at}` | palavra grande em degradê lilás + linha dourada; esconde a legenda. **Sem emoji em `word`** (o degradê pinta o emoji como uma mancha, IMG_4471); emoji só em `boxes`, chips e ênfase |
| `card` | `broll`, `broll_in`, `chip{text,at}`, `rot`, `h` | card de vídeo flutuante com etiqueta; a legenda continua embaixo |
| `boxes` | `items[{text,at,style: red/plum/white/gold,size}]` | "NÃO COMPRE", data, "EU QUERO"; esconde a legenda; pulsa e inclina de leve enquanto está na tela (FB-20261030-08) |
| `study` | `count{from,to,at,end}`, `sub`, `bars[{label,dir,at}]` | "estudo com X mulheres" |
| `bf` | `title`, `title_at`, `sub` | card Black Friday preto e dourado |
| `trio` | `items[{broll,label,at}]` | três cards lado a lado (pele/cabelo/unha) |

`"checklist": {from,to,items[{text,at,n}]}`: pílulas numeradas no topo, a ativa fica roxa com número dourado. `n` troca o número (contagem regressiva 6→1 no IMG_4421).

**Versão WhatsApp** (FB-20261102-02/03, IMG_4463): copie o projeto para `<nome>-whatsapp/edit`, recorte com `--drop` o CTA "comenta aqui", tire os floats desse trecho, use `"lower": {"end": {"text": "CLIQUE AQUI", ...}}` e `"karaoke": "#650070"` (frase inteira, palavra falada num fundo roxo; **só no WhatsApp**). Entregue ≤ 80 MB: `ffmpeg` 2 passadas, `-b:v 6000k`, áudio AAC 192k.

**Close fechado (rosto na metade de cima, IMG_4473):** número de 1 dígito em `depth` some atrás da cabeça, use `word`; card de vídeo fica minúsculo, use `boxes` de 2 itens. Bandeira (🇧🇷) sai como "BR" no Chrome do Windows.

**Camada de profundidade (`depth`, IMG_4467):** float `{"type":"depth","from","to","at","text","size":860,"y":-60,"align":"left"}`. Texto gigante na parede atrás da Gio; o recorte dela (`scripts/matte.py`, Robust Video Matting em ONNX na CPU, ~1,2–1,9 fps, cache em `edit/fg/` por janela; modelo em `~/.cache/rvm/`) fica por cima, então o rosto nunca é coberto. Usado para a contagem 7º→1º no lugar do checklist e para o "50%". Dígito estreito sozinho some atrás da cabeça: use `"align":"left"`. Card com `"enter":"flip"` entra girando em 3D.

**Quebra de moldura (`frame`, IMG_4467):** `{"type":"frame","from","to","title{text,at}","net{at}","bladder{at}","label{text,at}","sag{text,at}"}`. A Gio desliza para um quadro na parte de baixo, a cabeça dela (recorte) sai pela borda de cima e um diagrama explicativo ocupa o topo. Hoje o único diagrama é a rede de colágeno segurando a bexiga, que cede. Janela de 5 a 6 s, com legenda rodando dentro do quadro.

**Motion 3D (FB-20261103-02/03):** extrusão roxa em números, palavras, legendas e caixas. As entradas usam `SOFT` (power3.out, sem overshoot), o balanço 3D é lento e a perspectiva fica fixa (nunca animada a partir de 0). Float que não cabe acima da legenda cresce até 1560 px e a legenda desce para 1580 px.

**Cold open (FB-20261125-01):** NÃO usar `teaser` (letterbox roxo + vinheta escurecem, reprovado). Cold open fica limpo; só trilha de suspense em `music_a` até o corte + whoosh.

**Vídeo já editado / só legendar (Meno 06.11 Prova Social, ref `DffphAEBg-G`):** `build_base.py <video> --nocut` (sem corte nem punch-in) e, no `beats.json`, `"keep_audio": true` (mantém o áudio original, sem trilha nem SFX) + `"caption": "karaoke_caps"` + `"karaoke": "#650070"`. A legenda sai em Montserrat ExtraBold maiúscula, 2–4 palavras, próximas palavras a 40%, a palavra falada na caixa roxa. Plano aberto com várias pessoas: refaça `data.json > face` com YuNet pegando **todos** os rostos (o Haar perde rosto pequeno e congela uma posição velha). Sem créditos na ElevenLabs: transcreva com faster-whisper `medium` (word_timestamps) no formato Scribe e revise nomes e marcas ("short" → "shot", "pinhão sincero" → "opinião sincera").

**Arte pronta com a Gio em janelinha (10.11 Black November Reels 2):** quando a maior parte do vídeo é uma arte da equipe (cards de bônus/condição), use `"cap_y": [[from, to, y_top], ...]` para pôr a legenda na faixa vazia da arte (bônus: 1668; condição: 1500). Floats aceitam `"top"`/`"h"` para fugir do rastreio de rosto, que aponta para a janelinha. **`spot`** `{"type":"spot","from","to","at","rect":[x0,y0,x1,y1]}` faz o card citado **saltar da tela**: uma cópia ao vivo do recorte vem para a frente em 3D com brilho dourado, o resto escurece, e `boxes` com `top` explicam por cima. `"keep": [[x0,y0,x1,y1]]` mantém acesa (com contorno dourado) a janelinha da Gio durante o salto (FB-20261110-03; arte de bônus/condição: `[571,93,974,462]`). Meça os retângulos num quadro cheio (perfil de brilho). Na `depth`, use no máximo ~330 px para 4–5 caracteres, senão corta. Sem ElevenLabs: `scripts/whisper_words.py <video> <edit>` (padrão **large-v3** com dica de vocabulário da marca; o medium errava bastante). Fonte em 29,97 fps: a base sai certa, e o render tem ±1 quadro de variação (normal).

**Trend "etiqueta" (ref DbGYSn4hQVj, 11.11 Reels 1):** float `note` `{"type":"note","from","to","at","x","y","size","text"}` é um texto preto em Georgia numa caixa branca, parado, como figurinha de texto do IG (centro em `x`, topo em `y`, `<br>` quebra linha). Título no alto (y ≥ 250, size ~46, sem encostar no cabelo) + etiquetas pequenas (size 30) sobre cada objeto, entrando quando ela mexe nele. Depois da trend, volte para a legenda karaokê.

**Arte da equipe em motion = cards recortados, NUNCA tela cheia (FB-20261116-01, Lara Stories 16.11):** "extraia os cards, não é para usar em tela toda". Recorte cada card da arte em PNG transparente (cantos arredondados; textos que entram separados com bordas esfumadas) e use o float `{"type":"cutouts","from","to","items":[{img,at,x,y,w,enter,pulse,flat,out}]}` com a apresentadora em tela cheia. `enter`: right/left/up/drop/zoom/stamp. `flat` = sem sombra e fora da checagem de rosto (camada sobre outro card). Cards ficam abaixo do queixo (topo = rosto + 30) até ~1750. Lista de bônus em pilha (5 cards ≈ 0,59), preço como card único ≈ 0,74. Scripts de recorte: `Videos/pessoal/lara-stories/edit/offer/prep.py` (card sem textos, preenchimento harmônico) e `cut.py` (PNGs); exemplo em `lara-stories/edit/beats.json`.

**Placar de votos (`score`, Karina 18.11):** `{"type":"score","from","to":"end","at","items":[{"label","hits":["ômega@8.24",...]}],"winner":{"at"}}`. Pedido da equipe: "ir marcando pontos pra cada suplemento, conforme elas vão falando". Os cards ficam no topo (272–430 px, abaixo do cabeçalho do IG e acima de quem está em pé). Cada voto cai na palavra: o número sobe, aparece o +1 e acende uma bolinha. O vencedor ganha a coroa e os outros apagam. A legenda continua rodando, porque é exceção ao "card = sem legenda". Vídeo de equipe com várias pessoas: rosto com YuNet unindo todos os rostos, `--nocut --nograde --nopunch` quando já vem cortado e com cor, e corrigir "Femi Health" → "Femme Healthy" na transcrição.

**Cold open (FB-20261124-01, 24.11 Reels 1):** quando o vídeo já vem com cold open, ele precisa se diferenciar do resto como gatilho de curiosidade, **sem preto e branco e sem mexer na voz**. Use `"teaser": {"to": <fim do cold open, no corte/clarão>, "zoom": 1.12, "origin": [x, y do rosto], "label": "O QUE NINGUÉM TE CONTA", "sub": "FICA ATÉ O FIM 👀"}`. Isso dá faixas roxas com borda dourada em cima e embaixo, vinheta, frase-gancho dourada com bolinha vermelha piscando e um push-in lento na Gio. Tudo some em `to`. A legenda continua normal por cima. Troque `label` conforme o assunto. **Diferenciar bem (FB-20261124-02):** o teaser já aplica grade escura cinematográfica (`grade`, nunca P&B), grão de filme, vinheta pesada e faixas de 190 px. Use `"hits": [s, ...]` nas batidas da trilha para dar pulsos de zoom. Use **trilha de suspense só no cold open**: `"music_a": "<caminho absoluto>"`, `"act2": <fim do cold open>`, `"music_b": <trilha normal do rodízio>`, mais `"sfx": [["whoosh", <fim>-0.03, -9]]`. A trilha aprovada é `Downloads\Musicas - Envato\suspense-intro\Suspense.wav` (Envato, a partir de 0 s, com batida aos 4,5 s e aos 9,0 s).

**Componente novo:** adicione o HTML em `panel()` do `compose.py` e a animação em `PANELS` do `engine.html` (só GSAP `fromTo`, nada de `letterSpacing`, texto ≥ 28 px). Teste com `--snap` e registre aqui.

## B-roll: VARIAR SEMPRE (FB-20261202-01)
"Os broll estão ficando iguais dos outros vídeos... varie sempre, mantendo a visualização." Antes do beats.json rode `grep -ho "\"broll\": \"[^\"]*" Videos/pessoal/*/edit/beats.json | sort | uniq -c` e não reuse clipes já usados. Busque novos com `mcp__envato__search_stock_video` (1 por substantivo falado) e baixe 1080p pelo Chrome do usuário (Baixar → seta → 1080P); mova para a biblioteca. VARIAR B-ROLL.

## Vídeo chega PRONTO (FB-20261203-01)
"Sempre vou mandar o vídeo cortado, com color e a minutagem correta; se precisar mudar algo, sempre vou avisar." Padrão a partir de 03.12: `whisper_words.py` → `build_base.py <src> --nocut --nograde` (sem corte de respiro, sem grade, sem `--drop`), `final` com a duração exata do original. Só corte/cor se ele pedir.

## B-roll em tela dividida, "metade metade" (FB-20261203-02)
"Pode voltar o jeito que a gente usava os brolls, metade metade." B-roll vai em `splits` (`{"id","type":"broll","from","to","broll","broll_in","whoosh"}`): B-roll em cima, Gio embaixo. Não usar mais `card`/`trio` flutuante para B-roll. Caixas (`boxes`) continuam em `floats`. Segue valendo não repetir clipe entre vídeos (seção acima). Exemplo: `Videos/pessoal/reels3-2711-cta4/edit/beats.json`.

- **Troca direta de B-roll sem quadro errado (FB-20261203-03):** "em algum momento que vai trocar de broll fica um frame errado". Era um vão de 0,02 s entre dois `splits` colados (`to` com −0.1 e `from` com −0.08) que mostrava 1 quadro da Gio em tela cheia. O `compose.py` agora emenda sozinho splits a menos de 0,15 s; mesmo assim, use o MESMO tempo em `to` de um e `from` do próximo.
- **B-roll SEMPRE centralizado (FB-20261203-04):** "nunca deixar mais pro canto esquerdo ou direito". O `compose.py` acha rosto (YuNet) ou pessoa (HOG) no trecho usado e calcula `broll_x`/`broll_y` sozinho. Só passe `broll_x` à mão se o automático errar; confira cada B-roll no contact sheet antes de entregar.

## Card na tela = sem legenda (FB-20261112-02)
"Quando aparecer um card na tela, não precisa ter legenda também, pois ela vai estar explicando a mesma coisa." Agora o `compose.py` tira a legenda durante a janela de **todo float** (exceto `spot`). `"cap_with_cards": true` volta ao comportamento antigo, só se ele pedir.
- **Composição:** a legenda nunca desce para longe do queixo (ela tapava na UI do Insta embaixo). Não use `cap_y` para empurrar a legenda para baixo de um card: tire a legenda. Também não use `cap_y` no meio da fala em tela cheia para desviar de um objeto na mão dela: a legenda "sobe do nada" (FB-20261120-02). `cap_y` só vale sobre arte pronta da equipe.
- **Janela do card:** do primeiro item até ~2–3 s depois do último. Se a fala segue em outro assunto, encerre o card para a legenda voltar.

## Zona segura: NÃO usar (FB-20261111-02)
A zona segura do IG (inset, pullback, reframe, `cap_top`) foi testada e reprovada: "não é para usar mais". Agora é **opcional**, só com `"safe_zone": true`, e apenas se ele pedir.
- **Padrão:** legenda karaokê logo abaixo do queixo (a partir de 1300 px).
- **Listas `bonus`:** ocupam o peito (do queixo até ~1676) e a legenda desce para 1700 logo abaixo.
- **Tempo de tela:** toda ilustração fica pelo menos ~3 s depois do último item, com a janela indo até a próxima ideia da fala. Montagem intuitiva e orgânica, nada piscando.
- **Respiro inicial:** confira o silêncio antes da primeira palavra (envelope do áudio) e corte com `--drop 0-X`.
- **Transcrição:** com o Whisper, use os tempos do `medium` (as pausas saem certas e o corte de respiro funciona) e o texto do `large-v3`, alinhados com difflib (IMG_4837).

## Muita coisa na tela → a Gio salta para a box (FB-20261111-03, 11.11 Reels 3)
Quando entram lista, ingredientes ou CTA com várias caixas, a Gio **salta do quadro dela para uma box grande no topo**. Ela continua mostrando o que está fazendo, e os cards e a legenda ficam embaixo, cada um no seu espaço, sem nada sobrepondo.
- **Como usar:** `"insets": [[from, to, foco_y], ...]`. `foco_y` é o y de origem a centralizar (rosto + mãos, ~600–820).
- **Box:** 880×800 no topo (100,130)–(980,930), fundo roxo e borda dourada. A legenda fica logo abaixo da box e os floats a partir de ~1030.
- **Tempos:**
  - Comece o inset **entre frases**, porque a legenda de tela cheia é cortada no início do inset.
  - Uma janela que vai até `end` cobre checklist + CTA de uma vez.
- **Saída:** a box e o fundo dissolvem em 0,3 s (o zoom de volta foi reprovado). A legenda da box acaba 0,3 s antes da saída.
- **Foco:** ~800 nas cenas de mão na bancada (liquidificador), para mostrar menos teto e mais ação.
- **APROVADO** em 11.11 (Black November Reels 3). Exemplo completo: `examples/BN-Reels3.beats.json`.
- **Ingredientes:** bonus `style: "grid"` (`title`, `items[{text,at,wide}]`): chips numerados em 2 colunas, o último `wide` é dourado ("+ MUITOS OUTROS").
- **CTA de comentar:** sempre dentro do inset, nunca sobre a legenda.

## Caixas aprovadas — USE sempre que a fala listar bônus, benefícios ou etapas (memória `menopausa-caixas-aprovadas`)
Float `{"type":"bonus","style":...,"from","to","items":[{"text","at",...}]}`, de preferência dentro de um inset:
| style | item | movimento |
|---|---|---|
| `checklist` | `text` | a lista aparece apagada e cada item acende com ✓ verde |
| `price` | `text`, `price`, `tag` (GRÁTIS) | o card entra, o preço é riscado e o selo bate |
| `notify` | `icon`, `title`, `text` | notificação cai do topo e a anterior desce |
| `gift` | `text` (+`label`) | cartão roxo com fita, abre como tampa |
| `coupon` | `sub`, `text` (+`label`, ex. "MAIS") | cupom com canhoto picotado #n |
| `receipt` | `text`, `price` (+`title`,`total`,`total_at`) | notinha imprimindo, total R$ 0,00 |
| `fan` | `icon`, `text` | cartas distribuídas que abrem em leque |
Varie entre vídeos. Mockups: `Videos/pessoal/black-november-1111-reels1/edit/mockups/`.

## Visual e som aprovados (não mudar sem pedido)
- Corte seco para entrar e sair da tela dividida. A emenda é um degradê de ~70 px. Painéis/B-roll com 1000 px de altura.
- **Legenda L1:** Poppins 84 px, minúscula, pop palavra a palavra. Ênfase em Montserrat ExtraBold até 128 px. Abaixo do queixo em tela cheia, na base da metade de cima na tela dividida. Nunca sobre o rosto: o build aborta se acontecer.
- **Cores:** plum #602963, deep #2B0F2E, lilac #CFB5E2, gold #F7D88B, vermelho #EA231E.
- **Color grading vivo (aprovado IMG_4837, 11/11/2026):** `build_base.py` aplica `GRADE` em todo corte (mais saturação e contraste, médios levemente esfriados para a pele não alaranjar, nitidez leve). `--nograde` desliga. Vídeo já montado sem grade: aplicar `GRADE` no `base.mp4` (guardar `base_ungraded.mp4`) e rodar `--from compose`.
- **Duração da trilha (FB-20261125-02):** alexrockbeat_vlog_short-01/02/03 têm ~34 s e o loop 11 s: a música PARA no meio de vídeo longo. Para vídeo > 30 s use faixa longa (main-01_full 111 s, watermello 128 s, Hip Hop, bombinsound, soundsurfer). Ao trocar trilha depois do compose, editar também `mix.json` antes de `--from mix`.
- **Legenda PADRÃO = karaoke_caps (19/12/2026, "a legenda está errada, não é igual o nosso padrão"):** todo Reel/CTA/Stories leva `"caption": "karaoke_caps"` e `"karaoke": "#650070"` no beats.json (maiúscula, palavra falada na caixa roxa). Sem isso sai a L1 antiga em minúscula, que foi reprovada.
- **Trilha PADRÃO = bombinsound-hip-hop-vlog-no-one-564654.mp3 (17/12/2026, "pode usar essa"):** `music_a` = `music_b` = `"bombinsound-hip-hop-vlog-no-one-564654.mp3"`, `music_db_a`/`music_db_b` = −15, em todo Reel/CTA/Stories. Substitui o rodízio abaixo; só troque se ele pedir.
- ~~Trilha — VARIAR (FB-20261112-01)~~ (substituída): "está sempre usando as mesmas músicas". Use as trilhas vlog do usuário em rodízio (Hip Hop.wav, watermello_vlog_main.wav, alexrockbeat_vlog_main-01_full/short-01/02/03), uma por vídeo, no vídeo inteiro (`music_a` = `music_b`) e em −15 dB (`music_db_a`/`music_db_b`). Vídeos seguidos não repetem a trilha.
- **Trilha (antigo padrão IMG_4837, 11/11/2026):** Chill.WAV → soundsurfer-hip-hop-music-575123.mp3 (antes: Study Time → Hip-Hop Upbeat) (entra num corte, no tempo da batida, com o fim natural no último quadro). Bed ~16 dB abaixo da fala, −14 LUFS, pico ≤ −1.
- **SFX:** 9 aprovados em `sfx/`. SFX novo pelo conector ElevenLabs (`creative_generate_in_flow`, node `sfx`, `eleven_text_to_sound_v2`, 1 geração). A chave da API não tem `sound_generation`/`music_generation`.

## Garantias já embutidas (não desfazer)
- A voz vem do .MOV original com `atrim` exato por trecho + 1 quadro, nunca do `base.mp4` (o concat de AAC deriva).
- `run.py` aborta se a sincronia variar mais de 10 ms entre trechos.
- Cortes na grade de 30 fps. Mapeamento de tempo pelas durações reais dos trechos.
- Render com `--workers 10` (máquina de 12 núcleos), quadros em JPG.
- Tela dividida: a Gio de baixo é um clipe próprio de `base.mp4` já posicionado por grupo (`sg*`, `.splitcam`), nunca o `#camwrap` movido por GSAP. O movimento chegava 1–2 quadros atrasado em relação ao B-roll, deixando a Gio fora de posição na entrada e o topo preto na saída (FB-20261120-01). Confira as trocas quadro a quadro no `final.mp4`.
- Recorte da Gio (depth/frame) na GPU: `~/.cache/rvm/venv` (onnxruntime-directml), ~5,7 quadros/s. Medido no IMG_4465 (84 s, 9 camadas + 1 quebra): recortes 7,7 min, render 8,5 min. Sem camadas de recorte o render cai para ~3–4 min.
- Vídeos das empresas fora deste formato seguem a regra do Premiere (memória `editar-dentro-do-premiere`).

## Grupo × Reels × Stories (17.11, IMG_5084/5085)
- Mesmo vídeo com **duas CTAs** gravadas ("link aqui embaixo" e "link na bio"): uma pasta por versão (`<nome>-reels`, `<nome>-grupo`), mesmo `beats.json` (legenda e cards padronizados), `--drop` corta a CTA que não serve. Só muda a CTA.
- **Grupo** = edição completa + **capa no início**: um quadro bom da Gio (sorrindo, olhos abertos, olhando para a câmera), **sem título**, segurado 0,5 s como primeiro quadro (miniatura do WhatsApp). Normalmente é o primeiro ou o último quadro. `scripts/cover.py final.mp4 base.mp4 <T> out.mp4`. Exportar ~6 Mbps (≤ 80 MB).
- **Stories** = só corte (base.mp4 com o áudio original), sem legenda nem cards.
- Entregar organizado em `Downloads/<dd.mm> - Menopausa/IMG_xxxx/` (versões + bruto).

## Corte de respiros SEM pegar palavra (17.11, reclamação forte)
- Vídeo bruto: `python scripts/breaths.py <MOV> transcripts/<nome>.json --out 0.12 --inn 0.10 [--extra a-b]` → `build_base.py <MOV> --nocut --drop "<lista>"` (`--nopunch` para Stories "só corte"). NÃO usar o corte automático por tempo de palavra: o large-v3 adianta ~0,15 s e come fala.
- Retomada/gagueira: lacuna longa ou palavra esticada na transcrição → transcrever o trecho isolado, cortar do fim da palavra boa até antes do recomeço com `--extra`, e corrigir as palavras do trecho na transcrição.
- Antes de entregar: transcrever o `final.mp4` e comparar com `data.json` (difflib). Nenhuma palavra pode faltar.

## Abertura com comentários (motion antes do vídeo) — APROVADA 18.11 (Reels 12h)
- **Ritmo (FB-20261118-03/04/05, versão final APROVADA):** 6 s no total. Título já no quadro 0, e os **6 comentários existentes** entram de 0,35 s até ~5 s (um a cada ~0,95 s). Selo em 5,3 s, corte com zoom+flash em 5,5–6 s. Nunca tela parada ("faz as pessoas desistirem"). Não acrescentar comentários sem pedido: esticar o intervalo entre os que existem.
- Template: `examples/abertura-comentarios/index.html` (HyperFrames, 8 s) + `final_mix.py` (trilha única do motion até o fim).
  - Gio recortada (foto da equipe) sobre fundo roxo com raios dourados girando.
  - "VOCÊ TAMBÉM" (selo vermelho) + "ESQUECE?" (dourado 3D).
  - 6 comentários estilo IG pipocando um a cada ~0,7 s, coração vermelho, sem cobrir o rosto.
  - Selo "+2.347 comentários", e no fim zoom + flash branco cortando para o vídeo.
  - O vídeo editado entra depois com fade do branco de 0,3 s. Projeto original em `Videos/pessoal/reels-1811-12h/edit/intro`.
- Foto em fundo branco: `scripts/still_matte.py <foto> <out.png>` (RVM numa foto parada) e depois `scripts/unmix_white.py <foto> <out.png> <x_esq> <x_dir> <y_max>`. O segundo tira a parede branca que aparece entre os fios do cabelo (só nas laterais, para não apagar a estampa branca da camiseta nem os brincos). Sem isso o cabelo fica "pixelado" ou com halo branco (FB-20261118-01). Nada de brilho/drop-shadow claro no recorte.
- Som (FB-20261118-02): a música começa no 1º quadro do motion e segue até o fim (−6 dB no motion, −15 dB e com ducking sob a voz depois do corte). SFX: no motion só pop dos comentários, carimbo do título e whoosh no corte; no vídeo, **um som por card** (o `mix.py` já filtra: nada a menos de 2,5 s do anterior, ≤ −13 dB).

## B-roll colado em corte de cena da fonte (07.12 Reels 3)
Vídeo já montado com cortes de demonstração (liquidificador): ache os cortes com `select='gt(scene,0.3)'` **no base.mp4** (frame n). Use `from = n/30` (o split cam ganhou +1 quadro de media-start no compose.py) e `to = (n + 1.5)/30` (meio quadro, senão sobra 1 quadro da Gio ou do corte). Confira as bordas quadro a quadro no final.mp4 antes de entregar.

## B-roll: densidade e regras (aprovado 14.12, Reels 1 v7 — 14 B-rolls em 127 s)
- **Quantidade:** no mínimo ~1 B-roll a cada 10 s de Reels; em lacuna sem card, coloque B-roll. Caixa que só repete a fala (marido, chorosa, libido...) → troque por B-roll e deixe a legenda falar.
- **Nunca repetir** B-roll entre vídeos: baixe novos no Envato (1080p, Chrome do usuário) em `Downloads\Brolls - Menopausa`; .mov → mp4 `ffmpeg -an -vf "scale=-2:1080,fps=30" -c:v libx264 -crf 18`.
- **Não travar:** clipe (a partir de `broll_in`) ≥ janela do split.
- **Centralizar o assunto** com `broll_x` (0–1) e escolher `broll_in` onde o rosto/objeto aparece; split nunca corta o rosto da Gio.
- **Tela cheia** (`"full": true`) em 2–4 momentos fortes; legenda desce para o terço de baixo.
- Split precisa de `"type":"broll"` e não pode sobrepor float: encurte o float (`to`) para abrir espaço.
- **Suplementos** (ômega 3, Femme Healthy, colágeno, proteína) = caixas `notify`, uma por vez, sem B-roll.
- Sintomas no fim ("queda de cabelo, unhas, flacidez") = B-roll em tela cheia, um por sintoma.
- **Duração = a do vídeo enviado**, sempre (TAIL=0; capa do Grupo só substitui o quadro 0).

## Gancho "tela dividida + título fixo" (ref. instagram.com/reels/Dga5tiIoPmU, 15.12 Reels 2)
Primeiros ~7 s: splits de B-roll emocional em sequência no alto (choro, tensão, mão no peito), Gio embaixo, sem legenda (`"nocap": [[0, fim_do_gancho]]`) e sem caixas. Título fixo de 3 linhas centrado na emenda (y≈990): 1ª linha em caixa plum com texto branco, 2ª e 3ª em caixa branca com texto plum, Montserrat Bold 44. PNG feito com PIL (`edit/hook_title.png`) e sobreposto no final com ffmpeg `overlay=0:990-h/2:enable='lt(t,FIM)'` (áudio `-c:a copy`). Projeto: `Videos/pessoal/reels2-1512/edit`.
