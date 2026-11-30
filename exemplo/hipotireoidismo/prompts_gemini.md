# Prompts do Gemini usados no Reel "Hipotireoidismo em 60 segundos"

`python -I scripts/gerar_imagem.py "<prompt>" img/saida.jpg --proporcao 1:1 [--ref img/eixo.jpg]`. 4 imagens, ~US$ 0,13 no total.

**Bloco de estilo (toda imagem):**
> Educational medical illustration, minimalist clean flat vector infographic, square 1:1. Plain warm cream background (#F0EEE8), flat shapes with soft subtle shading, restricted palette: muted blue (#4368a3), light blue, white and soft grey; orange (#E8833A) used ONLY for what is abnormal. Lots of empty space, centered composition. ABSOLUTELY NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS anywhere in the image (labels will be added later).

**eixo.jpg (base da série):**
> Hypothalamic-pituitary-thyroid axis drawn as a clean vertical diagram: at the top a stylized simplified brain silhouette with the small hypothalamus region highlighted in blue; in the middle the small pituitary gland (bean shape hanging from a thin stalk) in blue; at the bottom a butterfly-shaped thyroid gland in blue. Thick solid blue arrows pointing downward connecting hypothalamus to pituitary and pituitary to thyroid. From the thyroid, two small round hormone molecules float out to the right (one larger, one smaller). Thin dashed grey curved arrows go from the thyroid back up to the pituitary and the hypothalamus on the left side (negative feedback). The three structures are evenly spaced vertically, each with empty space to its right side for labels. Healthy, balanced look.

**Variações da série (`--ref img/eixo.jpg`), começam com:**
> Keep EXACTLY the same composition, positions, sizes, cream background and flat vector style as the reference image. ABSOLUTELY NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS.

- **primario.jpg:** "Change only this: the thyroid gland at the bottom is now the problem: draw it smaller, shrunken and faded, filled in orange (#E8833A) with a dull washed-out look. The pituitary gland in the middle is bright, glowing more intensely in blue with a soft halo, and the arrow from the pituitary down to the thyroid is much thicker and bolder (pushing hard). Only one tiny faint hormone molecule near the thyroid instead of three."
- **secundario.jpg:** "Change only this: the pituitary gland in the middle is now the problem: draw it faded and dull, filled in orange (#E8833A), no glow. The arrow from the pituitary down to the thyroid becomes thin, pale and dashed (weak signal). The thyroid at the bottom keeps its normal shape and size, in a slightly paler blue (understimulated). Only one tiny faint hormone molecule near the thyroid instead of three."

**levo.jpg (sem ref):**
> Educational minimalist clean flat vector illustration, square 1:1, plain warm cream background (#F0EEE8), soft subtle shading, palette muted blue (#4368a3), light blue, white, soft grey, with orange (#E8833A) accent only on the clock. Minimal breakfast table scene seen from the front: on the left, one small round white pill and a clear glass of water, sharp and in focus; on the right, a coffee cup and a bread roll on a small plate, faded, semi-transparent and slightly blurred (they come later). Between them, a simple horizontal timeline line with a small round orange clock in the middle. Lots of empty space above for a title. ABSOLUTELY NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS.

**Por que fundo creme e não escuro:** a imagem entra no painel de cima da tela dividida e no layout `graf`, que são creme; fundo escuro quebraria a moldura. Laranja só para o que está alterado.
