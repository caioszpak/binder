# binder

Skill para editar Reel de fala para a câmera no estilo jump cut didático: pausas cortadas por dentro do take, zoom alternado a cada corte, título do gancho, número gigante por bloco, tela dividida com gráfico, cartões animados (checklist, carimbo, exame), imagens didáticas geradas pelo GPT, legenda palavra a palavra, beat contínuo com som em todo corte e cartão de perfil com "curte" e "segue" no fim. Sai um MP4 vertical 1080x1920.

Funciona no **Codex** (OpenAI) e no **Claude Code**. Exemplo completo em `exemplo/hipotireoidismo/` (Reel "Uma doença em 60 segundos: hipotireoidismo").

## Instalar

**Codex:** peça a ele

> Instala a skill de https://github.com/caioszpak/binder em ~/.codex/skills/binder e os requisitos dela.

**Claude Code:** peça a ele

> Instala a skill de https://github.com/caioszpak/binder em ~/.claude/skills/binder e os requisitos dela.

Ou à mão (troque a pasta conforme o agente):

```
git clone https://github.com/caioszpak/binder ~/.codex/skills/binder
pip install -r ~/.codex/skills/binder/requirements.txt
```

Precisa também de **ffmpeg** com zscale (Mac: `brew install ffmpeg`; Windows: `winget install Gyan.FFmpeg`).

## Imagens

Detalhes em `IMAGENS.md`. Você pode só dizer o que quer ("eixo da tireoide", "remédio em jejum") e a skill escreve o prompt e gera; ou deixar que ela leia a fala do vídeo, monte a lista de imagens que o vídeo precisa, mostre para você e gere tudo.

Por onde gera, na ordem:
1. **O próprio GPT**, quando o Codex tem geração de imagem na sessão.
2. **API da OpenAI**: chave em `OPENAI_API_KEY` ou num arquivo `.env` dentro da pasta da skill (`OPENAI_API_KEY=sua_chave`).
3. **API do Gemini** (alternativa): `GEMINI_API_KEY` no mesmo `.env` (https://aistudio.google.com/apikey).
4. Sem nada disso: a skill imprime os prompts prontos para gerar no ChatGPT (ou de graça em gemini.google.com, mais lento e com limite por dia) e salvar com o nome que ela indicar.

O `.env` nunca vai para o Git.

## Usar

Mande o caminho do vídeo: "edita esse vídeo: /caminho/video.mov". O agente ouve, confere os fatos, corta, gera as imagens, renderiza e mixa.

Para trocar o @, a foto ou o selo do título: `marca/marca.json` e a foto em `marca/`. Cor de destaque: `ACC` em `scripts/estilo.py` (e o azul do bloco de estilo em `IMAGENS.md`).

## Créditos

- Efeitos sonoros: SFX Kit da Wyzowl (CC0), em `assets/sfx/`.
- Fontes: Anton, Archivo Black, Space Mono, Instrument Serif e Instrument Sans (SIL Open Font License), em `assets/fonts/`.
- Beat e imagens do exemplo: feitos para este projeto. Código sob licença MIT.
