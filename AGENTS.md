# binder (instruções para o Codex e outros agentes)

Este repositório é a skill **binder**: edição de Reel de fala para a câmera no estilo jump cut didático.

- **Instruções completas: `SKILL.md`** (fluxo, layouts, peças, legenda, som, armadilhas). Seguir igual; onde ele fala "skill", é esta pasta.
- **Imagens: `IMAGENS.md`.** No Codex, usar a geração de imagem nativa do GPT quando estiver disponível; senão `python -I scripts/gerar_imagem.py --plano img/plano.json` (API da OpenAI com `OPENAI_API_KEY`).
- Scripts em `scripts/` (Python 3.10+ e ffmpeg). Exemplo completo em `exemplo/hipotireoidismo/`.
- Rodar Python com `-I`. Render longo (HDR do iPhone, ~15 a 25 min) em segundo plano.
- Nada é publicado: entregar o MP4 e quem pediu posta.
- Nunca enviar para o Git o `.env`, vídeos ou a pasta `trab/`.
