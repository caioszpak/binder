# binder

Skill do Claude Code para editar Reel de fala para a câmera no estilo jump cut didático: pausas cortadas por dentro do take, zoom alternado a cada corte, título do gancho, número gigante por bloco, tela dividida com gráfico, cartões animados (checklist, carimbo, exame), imagens didáticas geradas no Gemini, legenda palavra a palavra, beat contínuo com som em todo corte e cartão de perfil com "curte" e "segue" no fim. Sai um MP4 vertical 1080x1920.

Exemplo completo em `exemplo/hipotireoidismo/` (Reel "Uma doença em 60 segundos: hipotireoidismo").

## Instalar

Peça ao seu Claude Code:

> Instala a skill de https://github.com/caioszpak/binder em ~/.claude/skills/binder e os requisitos dela.

Ou à mão:

```
git clone https://github.com/caioszpak/binder ~/.claude/skills/binder
pip install -r ~/.claude/skills/binder/requirements.txt
```

Precisa também de **ffmpeg** (com zscale: o do Homebrew no Mac, `winget install Gyan.FFmpeg` no Windows) e, para as imagens, de uma chave do Gemini (https://aistudio.google.com/apikey) em `GEMINI_API_KEY` ou num arquivo `.env` dentro da pasta da skill:

```
GEMINI_API_KEY=sua_chave
```

## Usar

Mande o caminho do vídeo para o Claude: "edita esse vídeo: /caminho/video.mov". Ele ouve, confere, corta, gera as imagens, renderiza e mixa.

Para trocar o @, a foto ou o selo do título: `marca/marca.json` e a foto em `marca/`.

## Créditos

- Efeitos sonoros: SFX Kit da Wyzowl (CC0), em `assets/sfx/`.
- Fontes: Anton, Space Mono, Instrument Serif e Instrument Sans (SIL Open Font License), em `assets/fonts/`.
- Beat e imagens do exemplo: feitos para este projeto.
