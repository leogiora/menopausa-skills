---
name: menopausa-broll-troca-centro
description: B-roll Menopausa: troca direta sem quadro da Gio no meio, e sujeito sempre centralizado no crop
metadata:
  type: feedback
---
03.12: "já é o segundo vídeo que na troca de broll fica um frame errado" e "sempre centralizar os broll, nunca deixar mais pro canto".

**Why:** splits colados com `to` −0.1 e `from` −0.08 deixavam 1 quadro da Gio em tela cheia; o crop padrão era o centro do arquivo, não o da pessoa.
**How to apply:** compose.py agora emenda splits < 0,15 s e centraliza no rosto/pessoa (broll_center). Ainda assim usar o mesmo tempo no fim de um e início do outro, e conferir enquadramento de cada B-roll no contact sheet. Ver [[menopausa-video-pronto]], [[menopausa-broll-variar]].
