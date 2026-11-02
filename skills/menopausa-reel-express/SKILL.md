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
| `word` | `word`, `at`, `pre{text,at}`, `sub{text,at}` | palavra grande em degradê lilás + linha dourada; esconde a legenda |
| `card` | `broll`, `broll_in`, `chip{text,at}`, `rot`, `h` | card de vídeo flutuante com etiqueta; a legenda continua embaixo |
| `boxes` | `items[{text,at,style: red/plum/white/gold,size}]` | "NÃO COMPRE", data, "EU QUERO"; esconde a legenda; pulsa e inclina de leve enquanto está na tela (FB-20261030-08) |
| `study` | `count{from,to,at,end}`, `sub`, `bars[{label,dir,at}]` | "estudo com X mulheres" |
| `bf` | `title`, `title_at`, `sub` | card Black Friday preto e dourado |
| `trio` | `items[{broll,label,at}]` | três cards lado a lado (pele/cabelo/unha) |

`"checklist": {from,to,items[{text,at,n}]}`: pílulas numeradas no topo, a ativa fica roxa com número dourado. `n` troca o número (contagem regressiva 6→1 no IMG_4421).

**Versão WhatsApp** (FB-20261102-02/03, IMG_4463): copie o projeto para `<nome>-whatsapp/edit`, recorte com `--drop` o CTA "comenta aqui", tire os floats desse trecho, use `"lower": {"end": {"text": "CLIQUE AQUI", ...}}` e `"karaoke": "#650070"` (frase inteira, palavra falada num fundo roxo; **só no WhatsApp**). Entregue ≤ 80 MB: `ffmpeg` 2 passadas, `-b:v 6000k`, áudio AAC 192k.

**Componente novo:** adicione o HTML em `panel()` do `compose.py` e a animação em `PANELS` do `engine.html` (só GSAP `fromTo`, nada de `letterSpacing`, texto ≥ 28 px). Teste com `--snap` e registre aqui.

## Visual e som aprovados (não mudar sem pedido)
- Corte seco para entrar e sair da tela dividida. A emenda é um degradê de ~70 px. Painéis/B-roll com 1000 px de altura.
- **Legenda L1:** Poppins 84 px, minúscula, pop palavra a palavra. Ênfase em Montserrat ExtraBold até 128 px. Abaixo do queixo em tela cheia, na base da metade de cima na tela dividida. Nunca sobre o rosto: o build aborta se acontecer.
- **Cores:** plum #602963, deep #2B0F2E, lilac #CFB5E2, gold #F7D88B, vermelho #EA231E.
- **Trilha:** Study Time → Hip-Hop Upbeat (entra num corte, no tempo da batida, com o fim natural no último quadro). Bed ~16 dB abaixo da fala, −14 LUFS, pico ≤ −1.
- **SFX:** 9 aprovados em `sfx/`. SFX novo pelo conector ElevenLabs (`creative_generate_in_flow`, node `sfx`, `eleven_text_to_sound_v2`, 1 geração). A chave da API não tem `sound_generation`/`music_generation`.

## Garantias já embutidas (não desfazer)
- A voz vem do .MOV original com `atrim` exato por trecho + 1 quadro, nunca do `base.mp4` (o concat de AAC deriva).
- `run.py` aborta se a sincronia variar mais de 10 ms entre trechos.
- Cortes na grade de 30 fps. Mapeamento de tempo pelas durações reais dos trechos.
- Render com `--workers 6`, uma camada de vídeo só, quadros em JPG.
- Vídeos das empresas fora deste formato seguem a regra do Premiere (memória `editar-dentro-do-premiere`).
