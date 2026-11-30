# binder-imagens: imagens didáticas do vídeo

Parte da skill binder que decide, escreve o prompt e gera as imagens. Vale no Claude Code e no Codex.

## Por onde gerar
1. **Codex / ChatGPT com geração de imagem nativa** (padrão quando o agente é o Codex): o próprio GPT gera cada imagem do plano com o prompt montado aqui e salva em `img/<nome>.png`. Série com referência: anexar a imagem-base.
2. **API da OpenAI** (`OPENAI_API_KEY`): `python -I scripts/gerar_imagem.py --plano img/plano.json` (modelo `gpt-image-1`; troca com `OPENAI_IMAGE_MODEL`).
3. **API do Gemini** (`GEMINI_API_KEY`): mesmo comando com `--provedor gemini`.
4. **Sem chave e sem geração nativa** (ex.: Claude Code puro): `scripts/gerar_imagem.py --plano ...` imprime os prompts prontos; gerar à mão no ChatGPT (ou de graça em gemini.google.com, mais lento e com limite diário) e salvar com o nome indicado em `img/`.

Perguntar à pessoa por qual caminho só se nenhum dos três primeiros estiver disponível.

## Dois modos

### A. Pedido curto
A pessoa diz em poucas palavras ("eixo da tireoide", "remédio em jejum"). O agente:
1. Lê a transcrição em volta do momento (se houver vídeo) para saber o que a imagem precisa mostrar.
2. Escreve o prompt completo: **bloco de estilo** + cena detalhada (o que aparece, onde, o que está normal e o que está alterado, espaço vazio onde vai rótulo). Em inglês, que os geradores seguem melhor.
3. Grava em `img/plano.json` e gera.

### B. Automático (pela transcrição)
O agente lê `words_t.json` (ou a transcrição) inteira e monta o plano sozinho:
1. Lista cada **ideia visual** da fala: estrutura/órgão explicado, mecanismo, comparação, exame, tratamento, hábito. Uma imagem por ideia, **3 a 5 por Reel**. Lista, checklist, número, carimbo e cartão de exame **não** viram imagem (saem por código no `estilo.py`).
2. Para cada uma: `nome`, `momento` (segundo em que entra), `palavra` (palavra-âncora), `descricao` (1 frase em português do que mostra) e `prompt`.
3. **Série que compara** (normal × doença A × doença B; antes × depois): gerar primeiro a base e as outras com `"ref": "<nome da base>"` e prompt começando por *"Keep EXACTLY the same composition, positions, sizes, background and flat vector style as the reference image. ABSOLUTELY NO TEXT... Change only this: ..."*.
4. **Mostrar a lista planejada** (momento, palavra, descrição) antes de gerar e seguir com o "ok" (ou ajustes) da pessoa.
5. Gerar, abrir e olhar cada imagem. Errada (texto escrito, anatomia errada, fundo diferente): corrigir o prompt e gerar só aquela de novo.

## Bloco de estilo (campo `estilo` do plano)
> Educational medical illustration, minimalist clean flat vector infographic, square 1:1. Plain warm cream background (#F0EEE8), flat shapes with soft subtle shading, restricted palette: muted blue (#4368a3), light blue, white and soft grey; orange (#E8833A) used ONLY for what is abnormal. Lots of empty space, centered composition. ABSOLUTELY NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS anywhere in the image (labels will be added later).

Trocou a cor da marca (`ACC` em `scripts/estilo.py`)? Trocar o azul aqui também. Fundo sempre creme: a imagem entra no painel creme da tela dividida.

## Regras do prompt
- **Sem texto na imagem**, nunca: sigla e acento saem errados no gerador; o rótulo entra por código na hora da palavra.
- Anatomia simplificada mas correta; nada de sangue, órgão realista ou pessoa real.
- Deixar **espaço vazio** do lado onde vão os rótulos (dizer qual lado no prompt).
- Laranja só no que está alterado; o resto em azul/cinza.
- 1 imagem por item. Nada de várias versões "para escolher".

## Formato do plano (`img/plano.json`)
```json
{"estilo": "<bloco de estilo>",
 "imagens": [
  {"nome": "eixo", "momento": 12.1, "palavra": "hipotálamo", "descricao": "eixo hipotálamo-hipófise-tireoide normal",
   "prompt": "Hypothalamic-pituitary-thyroid axis drawn as a clean vertical diagram: ...", "ref": null},
  {"nome": "primario", "momento": 20.2, "palavra": "tireoide", "descricao": "tireoide alterada, hipófise forçando",
   "prompt": "Keep EXACTLY the same composition ... Change only this: the thyroid ...", "ref": "eixo"}]}
```
Exemplo completo e real: `exemplo/hipotireoidismo/img/plano.json` (as 4 imagens do Reel do hipotireoidismo).

## Depois de gerar
No `render.py`, cada imagem entra pelo nome (`painel_img("eixo")`, etc.), em `img/<nome>.png` ou `.jpg`, no momento e na palavra do plano.
