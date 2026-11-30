---
name: binder
description: Edita vídeo de fala para a câmera (Reels de medicina e saúde, "uma doença em 60 segundos", explicação, dica) no estilo jump cut didático — pausas cortadas por dentro do take, zoom alternado a cada corte, título do gancho, número gigante por bloco, tela dividida com gráfico em cima, cartões animados (checklist, carimbo, exame), imagens didáticas geradas pelo GPT (ou Gemini), legenda Anton/mono palavra a palavra, beat contínuo e som em todo corte, cartão de perfil com "curte" e "segue" no fim. Devolve MP4 vertical 1080x1920. Usar quando pedirem "edita esse vídeo", "monta o Reel", "edita no estilo binder", mandarem o caminho de um vídeo ou takes, ou pedirem roteiro para regravar.
---

# Binder: edição de Reel didático em jump cut

Funciona no **Claude Code** (como skill) e no **Codex** (o `AGENTS.md` aponta para cá). Os scripts são Python + ffmpeg, sem nada específico de um agente.

Estilo tirado de 3 Reels de referência analisados quadro a quadro (corte, imagem, som). **Modelo pronto:** `exemplo/hipotireoidismo/` (Reel "Uma doença em 60 segundos: hipotireoidismo", 65 s). Para um vídeo novo, copiar `render.py` e `mix.py` do exemplo para uma pasta de trabalho e trocar só a linha do tempo (`FASES`), os painéis e as palavras-âncora.

Nada é publicado por aqui: entrega o MP4 e a pessoa posta.

## Antes da primeira vez
- Python 3.10+, `pip install -r requirements.txt` (faster-whisper, opencv-python, numpy, pillow).
- **ffmpeg com zscale** (o do Homebrew, do winget/gyan.dev ou do apt `ffmpeg` completo já têm).
- Imagens: ver **`IMAGENS.md`**. Padrão = o próprio GPT (geração nativa do Codex/ChatGPT) ou a API da OpenAI (`OPENAI_API_KEY`); Gemini (`GEMINI_API_KEY`) é alternativa. Chaves no ambiente ou num `.env` na pasta da skill.
- **Marca** em `marca/marca.json`: `handle` (o @ do cartão final), `etiqueta` (selo em cima do título do gancho) e `foto` (foto de perfil quadrada, em `marca/`). Cor de destaque em `scripts/estilo.py` (`ACC`, hoje #4368a3).

## Onde as coisas ficam
- `scripts/estilo.py`: todas as peças visuais (legendas, título do gancho, número gigante, lista de passos, checklist, carimbo, marca-texto, antes/depois, caixa digitando, CTA). `python -I scripts/estilo.py previa.png` mostra tudo.
- `scripts/transcrever.py` (Whisper com tempo por palavra), `scripts/cortar_pausas.py` (espaço morto), `scripts/denoise.py` (limpa a voz), `scripts/folha.py` (folha de quadros), `scripts/gerar_imagem.py` (OpenAI ou Gemini, a partir de `img/plano.json`).
- `assets/beat.wav` (beat hip-hop de 84 bpm, 28,6 s, em laço), `assets/sfx/` (efeitos CC0 do SFX Kit da Wyzowl, com `sounds.json`), `assets/fonts/` (Anton, Space Mono, Instrument Serif e Sans, OFL).

## Fluxo (sempre nesta ordem; mandar o caminho do vídeo já é o pedido)
Trabalhar numa pasta só do vídeo (`trab/`). `SKILL` = pasta desta skill.
1. **Ouvir antes de tudo**: `ffprobe` (HDR? 60 fps? rotação?) e `python -I $SKILL/scripts/transcrever.py <video> --termos "<siglas e nomes do tema>"`. Ler a transcrição inteira. **Conferir os fatos**: erro de fato ou frase acima da evidência é avisado a quem pediu, nunca corrigido por conta.
2. **Folha de quadros**: `python -I $SKILL/scripts/folha.py <video> folha.jpg` e olhar: enquadramento, cenário e **legenda queimada** (ver armadilhas).
3. **Cortar pausas**: `MK_TAKES=<pasta do vídeo> python -I $SKILL/scripts/cortar_pausas.py words_raw.json`. Sai `bounds.json` (trechos), `words_t.json` (tempos na linha cortada) e `cuts.json` (jump cuts). Meta: **200 a 250 palavras por minuto**. Começa na primeira palavra, termina na última.
4. **Roteiro visual** a partir das frases: tempo, fala, layout, o que entra e em qual palavra. Blocos de 2 a 6 s; layout troca **num corte**.
5. **Imagens** em `trab/img/`, seguindo `IMAGENS.md` (plano pela transcrição ou pedido curto da pessoa).
6. **Render**: copiar `exemplo/hipotireoidismo/render.py` e `mix.py` para `trab/`, trocar `TAKE` (nome do arquivo sem extensão), as correções do Whisper, `HL` (palavras em destaque), `E` (palavras-âncora), `FASES` e os painéis. `MK_VIDEO=<video> python -I render.py --seco` (lê os tempos), depois `--quadros 1,5,12,...` (10 a 15 quadros em `stills/`, olhar todos), e só então o render inteiro **em segundo plano**.
7. **Voz + mix**: `python -I $SKILL/scripts/denoise.py dn <TAKE>=<video>` e `python -I mix.py` (beat, voz, efeitos de `eventos.json`, -14 LUFS, pico ≤ -1 dBTP).
8. **Conferir**: folha de quadros do resultado e escuta. Som em quase todo corte, nenhum trecho de silêncio, voz na frente.
9. **Entregar**: MP4 cheio e um leve (`ffmpeg -i reel.mp4 -c:v libx264 -crf 24 -c:a copy reel_leve.mp4`, < 30 MB).

## Estrutura do vídeo
1. **Gancho 0 a 3 s**: rosto em tela cheia + **título do gancho** (`titulo_gancho`: 2 linhas em serifa, palavra-chave na cor de destaque, `etiqueta` da marca) em cartão creme no topo (y ~400). Sem "oi, gente".
2. **Prova/contexto logo em seguida** (sintomas, o que é), já com gráfico.
3. **Blocos numerados**: cada bloco abre com **número gigante** (`numero_gigante`) + nome em serifa, **gráfico em tela cheia sem rosto por 1,5 a 3 s**, depois tela dividida com o conteúdo.
4. Cada ideia de 2 a 5 s ganha um elemento novo **no instante da palavra** (`tw("PALAVRA", depois=t)`, sempre com `depois` para não pegar a primeira ocorrência errada).
5. **CTA sobre o rosto, sem cartela**: cartão com a foto, o @ da marca, coração que enche no "curte" e botão Seguir que vira "Seguindo" no "segue". Se o vídeo pedir comentário: `cta_comenta(handle, palavra)` + `aviso_seguir()`.

## Layouts
- **full**: rosto em tela cheia, **jump cut com zoom alternado 1,00 / 1,12 / 1,22** a cada trecho (`zoom_at`), deriva leve de 1,5% dentro do plano, rosto em (540, 820). Legenda Anton em y ~1440.
- **split**: painel creme 1080x960 em cima (gráfico), rosto embaixo (escala 1,05, rosto em y 430 do painel). Legenda mono **na emenda** (y 960).
- **graf**: gráfico em tela cheia sobre creme, sem rosto (número gigante, eixo, esquema). Legenda mono em y ~1560.
- Zona segura do Instagram: nada importante acima de y 250 nem abaixo de y 1500.

## Peças (`estilo.py`) e quando usar
- `checklist` (lista que ganha ✓ verde item por item): sintomas, causas, critérios.
- `indicador` / `chip` com seta (no render do exemplo): exame que sobe ou desce (laranja = alterado).
- `carimbo` inclinado, 2 a 3 palavras: a mensagem que tem que ficar ("PEÇA O TSH", "30 A 60 MIN ANTES", "POSITIVO").
- Cartão de exame com linha marcada (no exemplo) ou `marca_texto`: diagnóstico, trecho de estudo.
- `lista_passos`, `antes_depois`, `digitando`: passo a passo, comparação, pergunta de paciente.
- Tudo entra com `back()`/`ease_out()` em 0,3 s e **nada fica parado mais de ~2 s sem algo novo**.

## Cores
- Destaque **#4368a3** (`ACC`) em faixa, botão, número gigante, carimbo, rótulo, etiqueta. Sobre fundo escuro, a palavra da legenda usa `ACC_CLARO` #84A5DC.
- Laranja #E8833A **só para o que está alterado** (órgão doente, seta de exame alterado, "problema na...").
- Fundo dos gráficos **creme #F0EEE8**, cartões brancos com canto arredondado e sombra leve, grafite no texto.
- Fontes: Anton (legenda sobre o rosto), **Space Mono Bold** (legenda na tela dividida, etiquetas), **Instrument Serif** (título do gancho, número gigante, títulos), Instrument Sans (texto de cartão).

## Legenda
- 2 a 3 palavras ou até 20 caracteres por vez, quebra em pontuação; o grupo aparece inteiro.
- Full: Anton 86, branca com contorno grosso escuro, **sem pílula**, 1 palavra do grupo na cor de destaque (a mais importante, lista `HL`).
- Split/graf: Space Mono Bold 46 em tarja preta justa.
- Corrigir só o que o Whisper ouviu errado ("tireodite" → tireoidite, "levo de tiroxina" → levotiroxina). Palavra ou número **dito** errado não se corrige: avisar.

## Imagens (`IMAGENS.md`, a sub-skill binder-imagens)
- **Ler `IMAGENS.md` antes de gerar qualquer imagem.** Dois modos: **pedido curto** (a pessoa diz em poucas palavras, ex. "eixo da tireoide", e o agente escreve o prompt completo e gera) e **automático** (o agente lê a transcrição, decide quais imagens o vídeo precisa e em que palavra entram, mostra a lista e gera depois do ok).
- Por onde: geração nativa do GPT no Codex/ChatGPT → API da OpenAI → API do Gemini → à mão (o script imprime os prompts).
- **Sem texto na imagem**: rótulo com acento e sigla entra por código, na hora da palavra. Estilo fixo: infográfico flat, fundo creme, cor da marca, laranja só no alterado, 1:1, série com imagem de referência.
- 3 a 5 por Reel, 1 por ideia visual, nada de várias versões. Abrir e olhar cada uma antes de usar.
- Exemplo real: `exemplo/hipotireoidismo/img/plano.json`.

## Som
- **Beat contínuo** (`assets/beat.wav`) a -15 dB sob a voz, sem silêncio nenhum, fade de 0,3 s na entrada e 1,2 s no fim.
- **Som em todo corte**: troca de layout = `whoosh-fast-soft`; jump cut sem outro som perto = `swish-soft`. Elemento entrando = `pop-small-in` (item de lista) ou `pop-medium-in` (cartão). Marca-texto = `writing-marker-tick`. Número gigante = `impact-medium-firm`. Carimbo = `impact-heavy-soft`. "Problema" = `notification-error-soft`. CTA: `pop-large-bubble` no coração, `click-button-medium` no Seguir.
- **Voz sem abafar** (30/11/2026: a 1ª versão saiu abafada): o `denoise.py` mede o piso e usa a limpeza mais leve que resolve (sala quieta = só highpass + afftdn leve, sem lowpass) e avisa se a voz perdeu mais de 2 dB de agudo. No mix, a voz leva presença leve (`VOZ_EQ`: +2 dB em 3,5 kHz, +1,5 dB acima de 9 kHz) e o beat abre espaço (-3 dB em 300 Hz e 3 kHz). Conferir comparando com o áudio bruto antes de entregar.
- Ganho = `under_voiceover_db - 6` + ajuste por som (tabela `AJUSTE` no mix). Mix mono → estéreo, normalizar para -14 LUFS, `alimiter=limit=0.85`, AAC 192k.

## Armadilhas
1. **Vídeo com legenda queimada** (o do exemplo veio com legenda branca no peito, y 1470-1555): `LEGENDA_QUEIMADA = True` no render apaga com `cv2.inpaint` **só num retângulo fixo no miolo** (x 240-840) e só nos pixels brancos. Ajustar o retângulo ao vídeo novo; vídeo limpo: `False`.
2. **HDR do iPhone (HLG)**: o render detecta e usa `tonemap=hable`; 60 fps vira 30. Decodificar 4K HDR é lento (~15 a 25 min para 65 s): render sempre em segundo plano.
3. `tw()` pega a primeira ocorrência: "segue" aparece em "ela segue uma linha". Sempre passar `depois=`. Rodar `--seco` e ler os tempos antes do render.
4. `_warp` limita a translação para o quadro cobrir a tela (nunca remover: faixa esticada na borda).
5. Whisper "medium" pode faltar memória com outro processo pesado junto: o `transcrever.py` cai sozinho para o "small".
6. Dois renders ao mesmo tempo gravam no mesmo arquivo: esperar um acabar.
7. **Falta de memória no meio do render** (outro processo pesado junto): não refazer tudo. `render.py --desde <início do trecho que faltou>` grava `video_fim.mp4`; emendar com `ffmpeg -i video_parcial.mp4 -i video_fim.mp4 -filter_complex "[0:v]trim=end_frame=<quadro do início>,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]" -map "[v]" -c:v libx264 -crf 17 video.mp4` (quadro do início = soma dos quadros dos trechos anteriores, o `--seco` e o log mostram).

## Gancho (vídeo novo com roteiro)
Formatos que funcionam: **"UMA DOENÇA EM 60 SEGUNDOS: [NOME]"**, **"NÃO [FAÇA X] SEM [N COISAS]"**, **"ESQUECE [A], [B] FAZ [C]"**. Afirmação, número, nome da coisa; o verbo respeita a evidência (estudo observacional = "foi associado a", nunca "causa").

## Entrega
MP4 cheio e leve, com um resumo curto: duração, o que a pessoa precisa decidir (fato a conferir, legenda queimada, frase acima da evidência) e o que não foi conferido.
