"""Peças visuais do estilo (jump cut + cartões animados, referência @theodacoda, 30/11/2026).

Tudo em PIL, devolve Image RGBA. Importar no render do vídeo:
    import sys; sys.path.insert(0, "<pasta da skill>/scripts"); from estilo import *

Animação: toda função que recebe `p` usa p de 0 a 1 (progresso da entrada). Use ease_out/back abaixo.
Prévia de todas as peças: python -I estilo.py <saida.png>
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
F_ANTON = os.path.join(FONTS, "Anton.ttf")                   # legenda sobre o rosto em tela cheia
F_MONO = os.path.join(FONTS, "SpaceMono-Bold.ttf")           # legenda na tela dividida, etiquetas
F_SERIF = os.path.join(FONTS, "InstrumentSerif-Regular.ttf")  # título do gancho, número gigante, títulos de cartão
F_SANS = os.path.join(FONTS, "InstrumentSans-Variable.ttf")   # texto dentro de cartão e interface

W, H = 1080, 1920
ACC = (67, 104, 163)          # #4368a3, cor de destaque
ACC_CLARO = (132, 165, 220)   # destaque sobre fundo escuro
ACC_FUNDO = (226, 233, 244)   # faixa de marca-texto e fundo de etiqueta
CREME = (240, 238, 232)       # fundo dos gráficos (o @theodacoda usa creme claro)
GRAF = (28, 28, 30)           # grafite
CINZA = (120, 120, 126)
BRANCO = (255, 255, 255)
VERDE = (52, 168, 83)         # só no ✓ do checklist

_f = {}
def F(path, sz):
    k = (path, sz)
    if k not in _f: _f[k] = ImageFont.truetype(path, sz)
    return _f[k]

def clamp(x): return max(0.0, min(1.0, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_inout(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back(x, s=1.70158):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1

def tw(d, txt, fnt): return d.textlength(txt, font=fnt)

def colar(base, im, cx, cy, escala=1.0, alfa=1.0):
    """cola im centrado em (cx, cy) com escala e opacidade"""
    if escala <= 0.01 or alfa <= 0.01: return
    if abs(escala - 1) > 0.001:
        im = im.resize((max(1, int(im.width * escala)), max(1, int(im.height * escala))), Image.LANCZOS)
    if alfa < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alfa)); im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def sombra(im, raio=18, op=40, dy=8):
    pad = raio * 2
    s = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: int(v * op / 255))
    blk = Image.new("RGBA", im.size, (0, 0, 0, 255)); blk.putalpha(a)
    s.alpha_composite(blk, (pad, pad + dy)); s = s.filter(ImageFilter.GaussianBlur(raio))
    s.alpha_composite(im, (pad, pad)); return s

def cartao(w, h, raio=34, cor=BRANCO):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), raio, fill=cor + (255,))
    return im

# ---------------- legendas ----------------
def legenda_anton(palavras, destaque=None, sz=84):
    """Rosto em tela cheia: caixa alta Anton branca com contorno escuro, sem pílula. 2 a 3 palavras.
    Uma palavra do grupo (a mais importante) em ACC_CLARO. Posição: y ~ 1440 (76% da altura)."""
    fnt = F(F_ANTON, sz); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    txt = " ".join(palavras).upper()
    w = int(tw(d0, txt, fnt)) + 40; h = int(sz * 1.45)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for p in palavras:
        p = p.upper(); cor = ACC_CLARO if destaque and p == destaque.upper() else BRANCO
        d.text((x, 6), p, font=fnt, fill=cor, stroke_width=7, stroke_fill=(10, 10, 12))
        x += tw(d, p + " ", fnt)
    return im

def legenda_mono(palavras, sz=46):
    """Tela dividida e gráfico em tela cheia: Space Mono Bold caixa alta, branca em tarja preta justa.
    Fica na emenda entre gráfico e rosto (y ~ 935) ou no meio do gráfico cheio. Sem cor de destaque."""
    fnt = F(F_MONO, sz); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    txt = " ".join(palavras).upper()
    w = int(tw(d0, txt, fnt)) + 36; h = int(sz * 1.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 8, fill=(8, 8, 10, 245))
    d.text((18, int(sz * 0.12)), txt, font=fnt, fill=BRANCO)
    return im

# ---------------- gancho e números ----------------
def titulo_gancho(linha1, linha2, destaque, etiqueta="", sz=78, fundo_escuro=False):
    """Título nos 3 primeiros segundos, no topo (y ~ 330). Duas linhas em serifa; a palavra `destaque`
    (pode ser trecho) em ACC. Etiqueta pequena em pílula ACC acima. Ex.: 'NÃO USE ENERGÉTICO' /
    'SEM SABER ESSES 3 DADOS', destaque '3 DADOS'."""
    fnt = F(F_SERIF, sz); fe = F(F_MONO, 26)
    cor = BRANCO if fundo_escuro else GRAF
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(max(tw(d0, linha1, fnt), tw(d0, linha2, fnt))) + 60
    h = int(sz * 2.4) + 70
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ew = int(tw(d, etiqueta, fe)) + 30
    d.rounded_rectangle(((w - ew) // 2, 0, (w + ew) // 2, 44), 10, fill=ACC + (255,))
    d.text(((w - ew) // 2 + 15, 5), etiqueta, font=fe, fill=BRANCO)
    for i, ln in enumerate((linha1, linha2)):
        y = 60 + i * int(sz * 1.1); x = (w - tw(d, ln, fnt)) / 2
        if destaque and destaque in ln:
            a, b = ln.split(destaque, 1)
            for parte, c in ((a, cor), (destaque, ACC), (b, cor)):
                d.text((x, y), parte, font=fnt, fill=c); x += tw(d, parte, fnt)
        else:
            d.text((x, y), ln, font=fnt, fill=cor)
    return im

def numero_gigante(n, sz=520):
    """Número sozinho em serifa ACC, no início de cada bloco ('Número 2'). Fundo CREME em tela cheia
    ou no painel de cima. Entrada: escala back() de 0,6 a 1 em 0,35 s + som forte."""
    fnt = F(F_SERIF, sz); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(tw(d0, str(n), fnt)) + 40
    im = Image.new("RGBA", (w, int(sz * 1.25)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20, 0), str(n), font=fnt, fill=ACC)
    return im

def lista_passos(itens, ativo, p_ultimo=1.0, w=900):
    """Lista numerada que se monta ('3 passos'). Itens até `ativo` aparecem; o ativo fica destacado
    (borda ACC, número cheio), os anteriores ficam esmaecidos. p_ultimo anima a entrada do último."""
    lh = 118; im = Image.new("RGBA", (w, lh * len(itens) + 20), (0, 0, 0, 0))
    fnt = F(F_SANS, 44); fn = F(F_MONO, 34)
    for i, t in enumerate(itens[:ativo + 1]):
        c = cartao(w - 20, lh - 18, 26); d = ImageDraw.Draw(c)
        on = i == ativo
        if on: d.rounded_rectangle((0, 0, w - 21, lh - 19), 26, outline=ACC + (255,), width=4)
        d.ellipse((24, 22, 82, 80), fill=(ACC if on else (205, 212, 224)) + (255,))
        d.text((53 - tw(d, str(i + 1), fn) / 2, 28), str(i + 1), font=fn, fill=BRANCO)
        d.text((108, 24), t, font=fnt, fill=(GRAF if on else CINZA) + (255,))
        c = sombra(c, 14, 30, 6)
        a = p_ultimo if i == ativo else 1.0
        colar(im, c, w / 2, i * lh + lh / 2 + 4 + 30 * (1 - ease_out(a)), 1.0, ease_out(a))
    return im

# ---------------- cartões que contam ----------------
def checklist(itens, n_marcados, p=1.0, w=900, titulo=None):
    """Checklist com ✓ verde entrando item por item (no instante da fala). p anima o último ✓."""
    lh = 96; top = 90 if titulo else 30
    c = cartao(w, top + lh * len(itens) + 20, 34); d = ImageDraw.Draw(c)
    if titulo: d.text((36, 26), titulo.upper(), font=F(F_MONO, 30), fill=CINZA)
    fnt = F(F_SANS, 44)
    for i, t in enumerate(itens):
        y = top + i * lh; feito = i < n_marcados
        r = 24; cx, cy = 60, y + lh / 2
        if feito:
            k = ease_out(p) if i == n_marcados - 1 else 1.0
            rr = r * (0.6 + 0.4 * back(k))
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=VERDE + (255,))
            if k > 0.3: d.line([(cx - 11, cy), (cx - 3, cy + 9), (cx + 12, cy - 9)], fill=BRANCO, width=6, joint="curve")
        else:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(200, 200, 205), width=4)
        d.text((110, y + 20), t, font=fnt, fill=GRAF if feito else CINZA)
    return sombra(c)

def carimbo(texto, p=1.0, angulo=-6, sz=74, cor=ACC):
    """Carimbo inclinado ('CPF: NUNCA', 'SÓ COM MÉDICO'). Entrada: escala de 1,6 para 1 (back) +
    som forte. Fundo transparente, borda grossa, texto Archivo Black."""
    fnt = F(os.path.join(FONTS, "ArchivoBlack.ttf"), sz); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(tw(d0, texto, fnt)) + 70; h = int(sz * 1.7)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), 16, fill=(255, 255, 255, 235), outline=cor + (255,), width=9)
    d.text((35, int(sz * 0.22)), texto, font=fnt, fill=cor)
    im = im.rotate(angulo, expand=True, resample=Image.BICUBIC)
    k = back(p); esc = 1.6 - 0.6 * k
    out = Image.new("RGBA", (int(im.width * 1.7), int(im.height * 1.7)), (0, 0, 0, 0))
    colar(out, im, out.width / 2, out.height / 2, esc, ease_out(p * 2))
    return out

def marca_texto(linhas, marcada, p=1.0, w=940, escuro=True):
    """Bloco de texto (trecho do estudo, regra) com uma linha sendo marcada da esquerda para a direita.
    escuro=True imita editor/terminal (fundo grafite, como no @theodacoda)."""
    fnt = F(F_MONO, 30); lh = 50
    c = cartao(w, 90 + lh * len(linhas), 26, (32, 33, 36) if escuro else BRANCO); d = ImageDraw.Draw(c)
    for i, cc in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        d.ellipse((24 + i * 30, 24, 42 + i * 30, 42), fill=cc)
    for i, t in enumerate(linhas):
        y = 70 + i * lh
        if i == marcada and p > 0:
            d.rectangle((18, y - 4, 18 + (w - 36) * ease_out(p), y + lh - 10), fill=(ACC if escuro else ACC_FUNDO) + (255,))
        d.text((30, y), t, font=fnt, fill=(235, 235, 240) if escuro else GRAF)
    return sombra(c)

def antes_depois(img_a, img_b, rot_a, rot_b, p=1.0, w=960):
    """Duas imagens lado a lado com seta ACC; a segunda entra com p."""
    cw = (w - 120) // 2; ch = int(cw * 1.1)
    out = Image.new("RGBA", (w, ch + 90), (0, 0, 0, 0))
    for k, (im, rot) in enumerate(((img_a, rot_a), (img_b, rot_b))):
        c = cartao(cw, ch + 70, 26); th = im.convert("RGBA").copy(); th.thumbnail((cw - 24, ch - 24))
        c.alpha_composite(th, ((cw - th.width) // 2, 12))
        dd = ImageDraw.Draw(c); fnt = F(F_MONO, 28)
        dd.text(((cw - tw(dd, rot, fnt)) / 2, ch + 14), rot.upper(), font=fnt, fill=GRAF)
        a = 1.0 if k == 0 else ease_out(p)
        colar(out, sombra(c, 12, 30, 5), cw / 2 + k * (cw + 120), (ch + 90) / 2, 0.9 + 0.1 * a if k else 1, a)
    d = ImageDraw.Draw(out); x0 = cw + 22; y = (ch + 90) / 2; L = 76 * ease_out(p)
    d.line([(x0, y), (x0 + L, y)], fill=ACC, width=8)
    if p > 0.6: d.polygon([(x0 + L + 4, y), (x0 + L - 22, y - 18), (x0 + L - 22, y + 18)], fill=ACC)
    return out

def digitando(texto, p, w=920, placeholder="Pergunte ao seu médico..."):
    """Caixa de interface com texto sendo digitado (cursor piscando). p 0..1 = quanto já foi digitado."""
    c = cartao(w, 170, 30); d = ImageDraw.Draw(c); fnt = F(F_SANS, 42)
    n = int(len(texto) * clamp(p)); s = texto[:n]
    if n == 0: d.text((34, 40), placeholder, font=fnt, fill=(170, 170, 176))
    else: d.text((34, 40), s, font=fnt, fill=GRAF)
    cx = 34 + (tw(d, s, fnt) if n else 0) + 4
    if int(p * 30) % 2 == 0 or p < 1: d.line([(cx, 40), (cx, 92)], fill=ACC, width=4)
    d.rounded_rectangle((w - 96, 100, w - 30, 150), 14, fill=ACC + (255,))
    d.polygon([(w - 72, 112), (w - 72, 138), (w - 50, 125)], fill=BRANCO)
    return sombra(c)

# ---------------- fecho ----------------
def cta_comenta(handle, palavra, p_digita=1.0, seguindo=False, foto=None, w=900):
    """Fim do vídeo, POR CIMA DO ROSTO (sem cartela): perfil + botão Seguir que vira 'Seguindo' +
    caixa de comentário em que `palavra` é digitada. Entra nos últimos 3 a 4 s, y ~ 1280."""
    c = cartao(w, 300, 32); d = ImageDraw.Draw(c); fh = F(F_SANS, 40); fb = F(F_MONO, 30)
    if foto is not None:
        fo = foto.convert("RGBA").resize((70, 70)); m = Image.new("L", (70, 70), 0)
        ImageDraw.Draw(m).ellipse((0, 0, 69, 69), fill=255); fo.putalpha(m); c.alpha_composite(fo, (30, 26))
    else:
        d.ellipse((30, 26, 100, 96), fill=ACC + (255,))
    d.text((118, 40), handle, font=fh, fill=GRAF)
    bx = w - 230
    if seguindo:
        d.rounded_rectangle((bx, 34, w - 30, 90), 14, fill=(232, 232, 236)); d.text((bx + 22, 44), "Seguindo", font=fb, fill=GRAF)
    else:
        d.rounded_rectangle((bx, 34, w - 30, 90), 14, fill=ACC + (255,)); d.text((bx + 42, 44), "Seguir", font=fb, fill=BRANCO)
    d.rounded_rectangle((30, 140, w - 30, 260), 24, outline=(220, 220, 226), width=3)
    n = int(len(palavra) * clamp(p_digita))
    d.text((60, 166), palavra[:n].upper() if n else "Adicione um comentário...", font=F(F_ANTON, 56) if n else F(F_SANS, 38),
           fill=GRAF if n else (170, 170, 176))
    return sombra(c)

def aviso_seguir(texto="O Instagram às vezes bloqueia o envio para quem não segue", w=900):
    """Tarja escura pequena abaixo do CTA, como no @theodacoda."""
    fnt = F(F_SANS, 32); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw_ = int(tw(d0, texto, fnt)) + 60
    im = Image.new("RGBA", (tw_, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, tw_ - 1, 63), 32, fill=(20, 20, 22, 235)); d.text((30, 12), texto, font=fnt, fill=BRANCO)
    return im

# ---------------- prévia ----------------
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "estilo_previa.png"
    tela = Image.new("RGBA", (W * 3, H), CREME + (255,))
    a = Image.new("RGBA", (W, H), CREME + (255,))
    colar(a, titulo_gancho("NÃO TOME ENERGÉTICO", "SEM SABER ESSES 3 DADOS", "3 DADOS"), 540, 330)
    colar(a, numero_gigante(2), 540, 800)
    colar(a, lista_passos(["O que o estudo viu", "Quem estava no estudo", "O que ele não mostra"], 1, 0.7), 540, 1350)
    colar(a, legenda_mono(["O ESTUDO", "VIU"]), 540, 1700)
    b = Image.new("RGBA", (W, H), (60, 70, 80, 255))
    colar(b, checklist(["Relatos voluntários", "Sem número de consumidores", "Sem revisão por pares"], 2, 0.6, titulo="o que o estudo não mostra"), 540, 380)
    colar(b, carimbo("ASSOCIAÇÃO, NÃO CAUSA", 1.0), 540, 800)
    colar(b, legenda_anton(["NÃO", "É", "CAUSA"], "CAUSA"), 540, 1440)
    c = Image.new("RGBA", (W, H), (60, 70, 80, 255))
    colar(c, marca_texto(["Resultados: 850 relatos", "18 a 34 anos", "sem revisão por pares"], 1, 0.8), 540, 330)
    colar(c, digitando("Energético faz mal ao coração?", 0.7), 540, 720)
    colar(c, cta_comenta("@felipebindercoelho", "ESTUDO", 0.6), 540, 1250)
    colar(c, aviso_seguir(), 540, 1460)
    for i, im in enumerate((a, b, c)): tela.alpha_composite(im, (i * W, 0))
    tela.convert("RGB").resize((W * 3 // 2, H // 2)).save(out, quality=88)
    print("ok", out)
