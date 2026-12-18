# Instalar no Mac — skills Menopausa Cancelada

Guia para o **Claude Code no Mac** seguir quando a pessoa pedir "instala a skill da Menopausa".
Faça os passos em ordem, rode os comandos no Terminal (zsh) e confirme cada um antes de seguir.
Os passos que dependem da pessoa estão marcados com **👤** (login, chave, arquivos que ela precisa copiar). Peça e espere.

## 1. Ferramentas do sistema
```bash
# Homebrew (pula se `brew -v` já funciona). 👤 Pede a senha do Mac: a pessoa digita.
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
eval "$(/opt/homebrew/bin/brew shellenv)"   # Mac M1/M2/M3; no Intel é /usr/local/bin/brew

brew install git gh ffmpeg python@3.12 node
```
Confira: `ffmpeg -version`, `node -v` (22 ou mais), `python3.12 --version`.

## 2. Baixar o repositório (privado)
👤 A pessoa precisa ter aceitado o convite do GitHub e fazer login:
```bash
gh auth login            # GitHub.com → HTTPS → login pelo navegador
git clone https://github.com/leogiora/menopausa-skills.git ~/menopausa-skills
cd ~/menopausa-skills
```

## 3. Skills
```bash
mkdir -p ~/.claude/skills
cp -R skills/* ~/.claude/skills/
```

## 4. Python (ambiente próprio, com `python` apontando para ele)
O Python do Homebrew não aceita `pip install` global, então use um ambiente virtual e ative-o em todo terminal:
```bash
python3.12 -m venv ~/.venvs/menopausa
echo 'source ~/.venvs/menopausa/bin/activate' >> ~/.zshrc
source ~/.venvs/menopausa/bin/activate
pip install -U pip
pip install faster-whisper onnxruntime opencv-python numpy scipy pillow requests librosa matplotlib
pip install -e ~/.claude/skills/video-use
```
Os scripts são chamados como `python -X utf8 ...`. Com o ambiente ativo, `python` já é o Python 3.12 dele.
Teste: `python -c "import faster_whisper, onnxruntime, cv2, librosa; print('ok')"`.

## 5. HyperFrames (render do motion)
```bash
npm i -g hyperframes
npx --yes hyperframes --version
```
Na primeira renderização ele baixa um Chrome próprio, então demora mais.

## 6. Modelo de recorte da Gio (107 MB, fora do GitHub)
```bash
mkdir -p ~/.cache/rvm
curl -L -o ~/.cache/rvm/rvm_resnet50_fp32.onnx \
  https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx
```
No Mac o recorte usa CoreML se estiver disponível, senão CPU (mais lento que no PC com placa de vídeo, mas funciona).

## 7. Trilhas, marca e pastas de trabalho
```bash
mkdir -p ~/"Menopausa Cancelada" && cp -R "musicas/01. Assets" ~/"Menopausa Cancelada/"
mkdir -p ~/Desktop/"Instalar Skill Menopausa" && cp -R marca ~/Desktop/"Instalar Skill Menopausa"/
mkdir -p ~/Videos/pessoal ~/Downloads/"Brolls - Menopausa"
```
O `mix.py` acha as trilhas sozinho em `~/Menopausa Cancelada/01. Assets` (ou na variável `MENOPAUSA_ASSETS`).

👤 **B-rolls**: a biblioteca (`Brolls - Menopausa`, ~3 GB) não cabe no GitHub. A pessoa recebe por Drive/pen drive e copia o conteúdo para `~/Downloads/Brolls - Menopausa/`.

## 8. Trocar caminhos do Windows pelos do Mac
As skills e memórias foram escritas no Windows. Rode este ajuste (Claude: confira o resultado com `grep -rn "C:\\\\" ~/.claude/skills/menopausa-*`):
```bash
python3 - <<'EOF'
import re
from pathlib import Path
H = str(Path.home())
REPL = [
    (r"C:\Edição\1. Menopausa Cancelada\01. Assets", f"{H}/Menopausa Cancelada/01. Assets"),
    (r"C:\Users\leogi\Videos\pessoal", f"{H}/Videos/pessoal"),
    (r"C:\Users\leogi\Downloads", f"{H}/Downloads"),
    (r"C:\Users\leogi\Desktop", f"{H}/Desktop"),
    (r"C:\Users\leogi", H),
    ("C:/Users/leogi", H),
]
files = list(Path(H, ".claude/skills").glob("menopausa-*/**/*.md")) + list(Path(H, "menopausa-skills/memorias").glob("*.md"))
for f in files:
    s = o = f.read_text(encoding="utf-8")
    for a, b in REPL:
        s = s.replace(a, b)
        s = s.replace(a.replace("\\", "/"), b)
    s = re.sub(re.escape(H) + r"[^`\"'\n)]*", lambda m: m.group(0).replace("\\", "/"), s)  # barras que sobraram
    if s != o:
        f.write_text(s, encoding="utf-8"); print("ajustado:", f)
EOF
```

## 9. Memórias do Claude (as regras da marca)
O Claude Code guarda memória em `~/.claude/projects/<pasta>/memory/`, onde `<pasta>` é o caminho de onde o Claude é aberto com `/` trocado por `-` (abrindo na pasta de usuário: `-Users-<nome>`).
```bash
M=~/.claude/projects/"$(echo "$HOME" | tr '/' '-')"/memory
mkdir -p "$M" && cp memorias/*.md "$M/"
```
Claude: depois de copiar, crie ou complete `"$M/MEMORY.md"` com uma linha por arquivo no formato
`- [Título](arquivo.md) — descrição`, usando o `description:` do cabeçalho de cada um.

## 10. Chaves e contas (👤 opcionais, mas recomendadas)
- **ElevenLabs** (transcrição melhor): `echo 'export ELEVENLABS_API_KEY=COLE_A_CHAVE' >> ~/.zshrc`. A pessoa cola a própria chave; nunca escreva a chave por ela. Sem chave, a skill transcreve com o Whisper local (`scripts/whisper_words.py`).
- **Envato** (B-roll novo): login no Envato no Chrome + extensão Claude in Chrome. Sem isso, use só a biblioteca local.

## 11. Teste
Peça um vídeo curto da Gio (`.mp4` ou `.mov`) e rode o fluxo da skill `menopausa-reel-express`:
```bash
mkdir -p ~/Videos/pessoal/teste/edit && cd ~/Videos/pessoal/teste/edit
cp "/caminho/do/video.mov" ../src.mp4
python -X utf8 ~/.claude/skills/menopausa-reel-express/scripts/whisper_words.py ../src.mp4 .
python -X utf8 ~/.claude/skills/menopausa-reel-express/scripts/build_base.py ../src.mp4 --nocut --nograde
```
Depois escreva um `beats.json` simples (legenda `karaoke_caps`, uma caixa) e rode `run.py ../src.mp4 --from compose`.
O vídeo sai em `~/Downloads/teste - final 1080x1920.mp4`.

## Atualizar depois
```bash
cd ~/menopausa-skills && git pull && cp -R skills/* ~/.claude/skills/
```
e repita o passo 8 (caminhos) para as skills novas.
