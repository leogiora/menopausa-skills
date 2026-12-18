#!/bin/bash
# Instala as skills da Menopausa Cancelada no Mac, do zero. Pode rodar de novo (atualiza).
# Uso: bash instalar-mac.sh   (de dentro da pasta clonada do repositório)
set -e
REPO="$(cd "$(dirname "$0")" && pwd)"
say() { printf '\n==> %s\n' "$1"; }
falta=()

# 1. Homebrew (a instalação dele pede a senha do Mac: só a pessoa pode digitar)
if ! command -v brew >/dev/null; then
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do [ -x "$b" ] && eval "$("$b" shellenv)"; done
fi
if ! command -v brew >/dev/null; then
  echo 'PRECISA_DO_USUARIO: Homebrew não está instalado. Abra o app Terminal, cole a linha abaixo, digite a senha do Mac e rode este script de novo:'
  echo '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
  exit 2
fi
grep -q 'brew shellenv' ~/.zprofile 2>/dev/null || echo "eval \"\$($(command -v brew) shellenv)\"" >> ~/.zprofile

say "Programas (ffmpeg, python, node, git, gh)"
brew install git gh ffmpeg python@3.12 node >/dev/null

say "Skills -> ~/.claude/skills"
mkdir -p ~/.claude/skills
cp -R "$REPO"/skills/* ~/.claude/skills/

say "Python próprio em ~/.venvs/menopausa"
PY="$(brew --prefix python@3.12)/bin/python3.12"
[ -x ~/.venvs/menopausa/bin/python ] || "$PY" -m venv ~/.venvs/menopausa
grep -q 'venvs/menopausa/bin/activate' ~/.zshrc 2>/dev/null || echo 'source ~/.venvs/menopausa/bin/activate' >> ~/.zshrc
# shellcheck disable=SC1090
source ~/.venvs/menopausa/bin/activate
pip install -q -U pip
pip install -q faster-whisper onnxruntime opencv-python numpy scipy pillow requests librosa matplotlib
pip install -q -e ~/.claude/skills/video-use

say "HyperFrames (render do motion)"
npm i -g hyperframes >/dev/null 2>&1 || npm i -g hyperframes

say "Modelo de recorte da Gio (107 MB)"
mkdir -p ~/.cache/rvm
[ -s ~/.cache/rvm/rvm_resnet50_fp32.onnx ] || curl -fL -o ~/.cache/rvm/rvm_resnet50_fp32.onnx \
  https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx

say "Trilhas, marca e pastas"
mkdir -p ~/"Menopausa Cancelada" ~/Desktop/"Instalar Skill Menopausa" ~/Videos/pessoal ~/Downloads/"Brolls - Menopausa"
cp -R "$REPO/musicas/01. Assets" ~/"Menopausa Cancelada/"
cp -R "$REPO/marca" ~/Desktop/"Instalar Skill Menopausa"/

say "Memórias (regras da marca)"
MEM=~/.claude/projects/"$(echo "$HOME" | tr '/' '-')"/memory
mkdir -p "$MEM"
cp "$REPO"/memorias/*.md "$MEM"/

say "Trocando caminhos do Windows pelos do Mac"
python - "$MEM" <<'EOF'
import re, sys
from pathlib import Path
H = str(Path.home()); MEM = Path(sys.argv[1])
REPL = [
    (r"C:\Edição\1. Menopausa Cancelada\01. Assets", f"{H}/Menopausa Cancelada/01. Assets"),
    (r"C:\Users\leogi\Videos\pessoal", f"{H}/Videos/pessoal"),
    (r"C:\Users\leogi\Downloads", f"{H}/Downloads"),
    (r"C:\Users\leogi\Desktop", f"{H}/Desktop"),
    (r"C:\Users\leogi", H),
    ("C:/Users/leogi", H),
]
files = list(Path(H, ".claude/skills").glob("menopausa-*/**/*.md")) + list(MEM.glob("*.md"))
for f in files:
    s = o = f.read_text(encoding="utf-8")
    for a, b in REPL:
        s = s.replace(a, b).replace(a.replace("\\", "/"), b)
    s = re.sub(re.escape(H) + r"[^`\"'\n)]*", lambda m: m.group(0).replace("\\", "/"), s)
    if s != o:
        f.write_text(s, encoding="utf-8")
# índice MEMORY.md: uma linha por memória (mantém as que já existirem)
idx = MEM / "MEMORY.md"
lines = idx.read_text(encoding="utf-8").splitlines() if idx.exists() else []
for f in sorted(MEM.glob("*.md")):
    if f.name == "MEMORY.md" or any(f"({f.name})" in l for l in lines):
        continue
    t = f.read_text(encoding="utf-8")
    name = re.search(r"^name:\s*(.+)$", t, re.M); desc = re.search(r"^description:\s*(.+)$", t, re.M)
    lines.append(f"- [{(name.group(1) if name else f.stem).strip()}]({f.name}) — {(desc.group(1) if desc else '').strip()}")
idx.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("ok:", len(files), "arquivos conferidos")
EOF

say "Conferindo"
ffmpeg -version >/dev/null && echo "ffmpeg ok"
python -c "import faster_whisper, onnxruntime, cv2, librosa; print('python ok')"
npx --yes hyperframes --version >/dev/null 2>&1 && echo "hyperframes ok" || falta+=("hyperframes não respondeu")
[ -n "$(ls -A ~/Downloads/"Brolls - Menopausa" 2>/dev/null)" ] || falta+=("B-rolls: copiar a pasta 'Brolls - Menopausa' (Drive/pen drive) para ~/Downloads/Brolls - Menopausa")
[ -n "$ELEVENLABS_API_KEY" ] || grep -q ELEVENLABS_API_KEY ~/.zshrc 2>/dev/null || falta+=("Opcional: chave da ElevenLabs (sem ela a transcrição usa o Whisper local)")

say "Pronto."
for f in "${falta[@]}"; do echo "PENDENTE: $f"; done
echo "Feche e abra o Claude Code para ele carregar as skills novas."
