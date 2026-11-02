---
name: menopausa-learning-system
description: Registra aprovações e correções do usuário sobre edições da Menopausa Cancelada em feedback-log.json e promove preferências recorrentes para editing-profile.json e BRAND_DNA.md. Use sempre que o usuário aprovar, reprovar ou corrigir uma edição da Menopausa Cancelada ("ficou robótico", "muito B-roll", "música alta", "ficou perfeito, use como referência").
---

# Sistema de aprendizado — Menopausa Cancelada

Arquivos (ver o passo 1 de `menopausa-brand-style`): `feedback-log.json` (histórico), `editing-profile.json > learned_preferences` (regras promovidas), `BRAND_DNA.md` (histórico de alterações), `reference-library.json` (novas referências).

## A cada feedback
1. **Registre** uma entrada em `feedback-log.json` (schema no próprio arquivo): citação exata, área, timecodes, formato.
2. **Diagnostique com medição**, não com impressão:
   - “robótico” → duração das pausas removidas, padding, respirações cortadas, continuidade visual no corte (`timeline_view.py`).
   - “muito B-roll” → contar inserções por minuto e quais não tinham substantivo concreto.
   - “música alta” → medir voz e trilha (ebur128 por trecho) e a diferença em dB.
   - “lento/corrido” → cortes/10 s e plano mediano contra a faixa do formato.
3. **Classifique o escopo**: `so_este_video` (ligado ao conteúdo/briefing) · `preferencia_recorrente` (fala de estilo) · `a_confirmar`.
4. **Corrija** a edição e anote a ação na entrada.
5. **Promova** para `learned_preferences` quando houver 2+ feedbacks convergentes **ou** instrução explícita (“sempre”, “nunca”, “padrão”). Cada regra cita os IDs `FB-…` que a sustentam e o parâmetro alterado (`caminho.json: antes → depois`). Marque `promoted: true`.
6. **Aprovação** (“ficou perfeito, use como referência”) → adicione o render em `reference-library.json` com `approval: "aprovado_equipe"`, `priority: 1`, rode `menopausa-reference-analyzer` (modo local) nele e reavalie as faixas do formato. Referência nível 1 vence as de nível 3.
7. Atualize o “Histórico de alterações” do `BRAND_DNA.md` em toda mudança de regra.

## Não fazer
- Generalizar um ajuste de um único vídeo sem evidência.
- Apagar entradas antigas: se uma preferência mudar, registre a nova e marque a antiga como substituída.
