# Skills de edição — Menopausa Cancelada (Gio)

> **Claude, leia primeiro:** se alguém te mandou este link pedindo para instalar, faça isto no Mac, sem perguntar nada além do que está marcado como pendente:
> 1. `command -v brew || ls /opt/homebrew/bin/brew` — sem Homebrew, peça para a pessoa colar no app Terminal: `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"` (pede a senha do Mac) e espere.
> 2. `brew install gh` e `gh auth status || gh auth login --web -h github.com -p https` (mostre o código para a pessoa aprovar no navegador; a conta dela precisa ter aceitado o convite do repositório).
> 3. `gh repo clone leogiora/menopausa-skills ~/menopausa-skills || git -C ~/menopausa-skills pull`
> 4. `bash ~/menopausa-skills/instalar-mac.sh` (demora alguns minutos) e repasse as linhas `PENDENTE:` e `PRECISA_DO_USUARIO:` para a pessoa.
> 5. Diga para fechar e abrir o Claude Code. Para editar, ela só manda o vídeo da Gio na conversa.


Pipeline de Reels da Gio para o Claude Code: corte, legenda, motion, trilha, SFX e versão WhatsApp.
Comando principal: skill `menopausa-reel-express` (`scripts/run.py`).

Padrão atual (18/12/2026): legenda `karaoke_caps` roxa, trilha `bombinsound-hip-hop-vlog-no-one` a −15 dB, B-roll novo do Envato (precisa estar logado no Envato pelo Chrome).

## O que tem aqui
| Pasta | Vai para |
|---|---|
| `skills/*` | `C:\Users\<você>\.claude\skills\` |
| `marca/menopausa-cancelada` | `C:\Users\<você>\Desktop\Instalar Skill Menopausa\marca\menopausa-cancelada\` (caminho canônico da marca) |
| `musicas/01. Assets` | pasta de trilhas da equipe (ver `memorias/menopausa-trilhas-locais.md`) |
| `memorias/*.md` | memória do Claude (`.claude\projects\C--Users-<você>\memory\`) |

**Fora do repositório:**
- **B-rolls** (3,3 GB, maior que o limite do GitHub): copie `Brolls - Menopausa` por pen drive ou Drive para `C:\Users\<você>\Downloads\Brolls - Menopausa`.
- **Chave da ElevenLabs:** crie `skills\video-use\.env` com `ELEVENLABS_API_KEY=...` (modelo em `.env.example`). Também pode definir a variável de ambiente `ELEVENLABS_API_KEY` no Windows.

## Instalar no Mac
Mande o link deste repositório numa conversa do Claude Code no Mac pedindo para instalar. Ele roda `instalar-mac.sh`, que faz tudo; o passo a passo manual está em [INSTALAR-MAC.md](INSTALAR-MAC.md).

## Instalar em outro Windows
Pré-requisitos: Claude Code, Git, Python 3.11+, Node 22+, ffmpeg no PATH.

```bash
git clone https://github.com/leogiora/menopausa-skills.git
cd menopausa-skills
cp -r skills/* ~/.claude/skills/
mkdir -p ~/Desktop/"Instalar Skill Menopausa" && cp -r marca ~/Desktop/"Instalar Skill Menopausa"/
pip install -e ~/.claude/skills/video-use
npm i -g hyperframes
```

Depois, abra o Claude Code e peça: "leia o README de menopausa-skills e termine a instalação".
O Claude copia as memórias, ajusta os caminhos e testa com um vídeo.

## Caminhos fixos
As skills usam `C:\Users\leogi\...`. Se o usuário do Windows na outra máquina tiver outro nome, peça ao Claude para trocar `C:\Users\leogi` pelo caminho novo em `skills/menopausa-*` e em `memorias/`.

## Atualizar depois de mudanças
Nesta máquina, rode o script `sync.sh`, depois `git commit` e `git push`. Na outra máquina, rode `git pull` e copie `skills/*` de novo.
