#!/bin/sh
# Recopia skills, marca e memorias desta maquina para o repo (sem .env).
set -e; cd "$(dirname "$0")"
S=~/.claude/skills
for s in $S/menopausa-* $S/hyperframes* $S/media-use; do rm -rf "skills/$(basename "$s")"; cp -r "$s" skills/; done
rm -rf skills/video-use && cp -rL $S/video-use skills/video-use && rm -rf skills/video-use/.env skills/video-use/.git skills/video-use/*.egg-info
find skills -type d \( -name __pycache__ -o -name node_modules \) -prune -exec rm -rf {} +
[ -d ~/Desktop/"Instalar Skill Menopausa"/marca ] && { rm -rf marca && cp -r ~/Desktop/"Instalar Skill Menopausa"/marca marca; }
for f in memorias/*.md; do cp ~/.claude/projects/C--Users-leogi/memory/"$(basename "$f")" memorias/; done
