"""Render do Reel 'Hipotireoidismo em 60 segundos' no estilo novo (@theodacoda), 30/11/2026.
Uso: MK_VIDEO=<video> python -I render.py [--seco] [--quadros t1,t2,...]
  --seco: só imprime a linha do tempo dos eventos
  --quadros: salva só esses instantes (s) em stills/ para conferir, sem gerar vídeo
  --desde T: refaz só do trecho que contém T em diante, em video_fim.mp4 (emendar com o concat do SKILL.md)
"""
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
B = os.path.dirname(os.path.abspath(__file__))
# pasta da skill: a de cima (rodando de dentro de exemplo/) ou a instalada em ~/.claude/skills
_cima = os.path.abspath(os.path.join(B, "..", ".."))
SKILL = os.environ.get("MK_SKILL") or (_cima if os.path.exists(os.path.join(_cima, "scripts", "estilo.py")) else os.path.expanduser("~/.claude/skills/binder"))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
from estilo import *

SRC = os.environ.get("MK_VIDEO") or os.path.join(B, "hipotireoidismo.mp4")
IMG = B + "/img"
# marca: handle, etiqueta do título e foto do perfil (MK_MARCA = pasta com marca.json e a foto)
MDIR = os.environ.get("MK_MARCA") or os.path.join(SKILL, "marca")
MARCA = json.load(open(MDIR + "/marca.json", encoding="utf-8"))
LOGO = os.path.join(MDIR, MARCA["foto"])
FPS = 30
TAKE = "hipotireoidismo"
# iPhone grava em HDR (HLG): sem o tonemap a cor sai lavada. Vídeo comum (SDR) usa o filtro simples.
def _hdr(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                        "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return any(k in o for k in ("arib-std-b67", "smpte2084"))
VF = (("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,") if _hdr(SRC) else "") + \
     "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=rgb24"

BND = json.load(open(B + "/bounds.json"))[TAKE]
SEGF = [round((b - a) * FPS) for a, b in BND]
NF = sum(SEGF)
TOT = NF / FPS
CUTS = json.load(open(B + "/cuts.json"))[TAKE]

# ---------- palavras, com correção do que o Whisper ouviu errado (não muda o que foi dito) ----------
raw = json.load(open(B + "/words_t.json", encoding="utf-8"))[TAKE]
def cl(w): return w.strip().strip(".,;:!?").upper()
ws = []
i = 0
while i < len(raw):
    w, a, b = raw[i]
    c = cl(w)
    if c == "LEVO" and i + 2 < len(raw) and cl(raw[i + 2][0]) == "TIROXINA":
        ws.append(["levotiroxina", a, raw[i + 2][2]]); i += 3; continue
    if c == "ANTI" and i + 1 < len(raw) and "TPO" in cl(raw[i + 1][0]):
        ws.append(["anti-TPO,", a, raw[i + 1][2]]); i += 2; continue
    if c == "O" and ws and cl(ws[-1][0]) == "FICA" and i + 1 < len(raw) and cl(raw[i + 1][0]) == "BAIXO":
        i += 1; continue
    if c == "TIREODIANO": w = w.replace("tireodiano", "tireoidiano")
    if c == "TIREODITE": w = w.replace("tireodite", "tireoidite")
    if c == "TIREOIDE" and i + 2 < len(raw) and cl(raw[i + 2][0]) == "HASHIMOTO": w = "tireoidite"
    ws.append([w, a, b]); i += 1

def tw(tok, depois=0.0, fim=False):
    for w, a, b in ws:
        if a >= depois - 0.01 and cl(w) == tok: return b if fim else a
    raise SystemExit(f"palavra {tok} depois de {depois} não achada")

# ---------- legenda: grupos de até 3 palavras / 20 caracteres ----------
HL = {"HIPOTIREOIDISMO", "CANSAÇO", "PESO", "FRIO", "SECA", "HORMÔNIO", "T3", "T4", "HIPOTÁLAMO", "TRH", "TSH", "HIPÓFISE",
      "TIREOIDE", "PRIMÁRIO", "SECUNDÁRIO", "HASHIMOTO", "IODO", "MEDICAMENTOS", "TUMOR", "HIPOFISITE", "LIVRE", "FALHA",
      "DIAGNÓSTICO", "ANTI-TPO", "POSITIVO", "JEJUM", "LEVOTIROXINA", "MINUTOS", "CURTE", "SEGUE", "INSISTINDO", "NORMAL", "PARECIDOS"}
grupos = []; g = []
for w in ws:
    txt = " ".join(x[0] for x in g + [w])
    if g and (len(g) >= 3 or len(txt) > 20): grupos.append(g); g = []
    g.append(w)
    if w[0][-1] in ".,?!": grupos.append(g); g = []
if g: grupos.append(g)
def grupo_em(t):
    atual = None
    for k, gg in enumerate(grupos):
        if t >= gg[0][1] - 0.04: atual = k
    if atual is None: return None
    gg = grupos[atual]
    nxt = grupos[atual + 1][0][1] if atual + 1 < len(grupos) else TOT
    if t > gg[-1][2] + 0.5 and t < nxt - 0.04: return None
    return atual
_cap = {}
def legenda(k, estilo):
    key = (k, estilo)
    if key not in _cap:
        pal = [x[0].strip(".,;:!?") for x in grupos[k]]
        if estilo == "anton":
            dest = next((p for p in pal if p.upper() in HL), None)
            _cap[key] = legenda_anton(pal, dest, 86)
        else:
            _cap[key] = legenda_mono(pal, 46)
    return _cap[key]

# ---------- linha do tempo (segundos na linha cortada) ----------
C = CUTS
T = {}
T["sint"] = C[0]; T["def"] = C[2]; T["eixo"] = C[3]; T["eixo2"] = C[5]; T["n1"] = C[7]; T["prim"] = C[8]
T["causas1"] = C[9]; T["prim2"] = C[12]; T["n2"] = C[15]; T["sec"] = tw("O", 33.5); T["causas2"] = C[16]
T["sec2"] = C[18]; T["diag0"] = C[21]; T["diag"] = C[22]; T["levo"] = C[25]; T["tsh"] = C[27]; T["cta"] = C[28]
FASES = [(0, "full", "gancho"), (T["sint"], "split", "sintomas"), (T["def"], "full", "def"), (T["eixo"], "graf", "eixo"),
         (T["eixo2"], "split", "eixo"), (T["n1"], "graf", "n1"), (T["prim"], "split", "prim"), (T["causas1"], "split", "causas1"),
         (T["prim2"], "split", "prim2"), (T["n2"], "graf", "n2"), (T["sec"], "split", "sec"), (T["causas2"], "split", "causas2"),
         (T["sec2"], "split", "sec2"), (T["diag0"], "full", "diag0"), (T["diag"], "split", "diag"), (T["levo"], "split", "levo"),
         (T["tsh"], "full", "tsh"), (T["cta"], "full", "cta")]
def fase(t):
    f = FASES[0]
    for x in FASES:
        if t >= x[0]: f = x
    return f

E = {  # instantes dos elementos (palavra dita)
    "s1": tw("CANSAÇO"), "s2": tw("PESO"), "s3": tw("FRIO"), "s4": tw("SECA"),
    "h_falta": tw("FALTA"), "h_t3": tw("T3"), "h_t4": tw("T4"),
    "e_hipot": tw("HIPOTÁLAMO"), "e_trh": tw("TRH"), "e_hipof": tw("HIPÓFISE"), "e_tsh": tw("TSH"), "e_tir": tw("TIREOIDE"),
    "e_t3t4": tw("T3", tw("TIREOIDE")),
    "p_tag": tw("PROBLEMA"), "c1": tw("HASHIMOTO"), "c2": tw("CIRURGIA"), "c3": tw("IODO"), "c4": tw("MEDICAMENTOS"),
    "p_tsh": tw("TSH", T["prim2"]), "p_t4": tw("LIVRE", T["prim2"]),
    "q_tag": tw("PROBLEMA", T["sec"]), "d1": tw("TUMOR"), "d2": tw("HIPOFISITE"), "d3": tw("CIRURGIA", T["causas2"]),
    "q_t4": tw("LIVRE", T["sec2"]), "q_tsh": tw("TSH", T["sec2"]), "q_norm": tw("BAIXO", tw("TSH", T["sec2"])),
    "x_tsh": tw("TSH", T["diag"]), "x_t4": tw("LIVRE", T["diag"]), "x_tpo": tw("ANTI-TPO", T["diag"]), "x_pos": tw("POSITIVO"),
    "l_jejum": tw("JEJUM"), "l_min": tw("30"), "l_cafe": tw("CAFÉ"),
    "o_cans": tw("CANSAÇO", T["tsh"]), "o_tsh": tw("TSH", T["tsh"]),
    "f_curte": tw("CURTE"), "f_segue": tw("SEGUE", T["cta"]),
}

# ---------- peças ----------
def load_img(nome, lado):
    im = Image.open(next(f"{IMG}/{nome}{e}" for e in (".png", ".jpg") if os.path.exists(f"{IMG}/{nome}{e}"))).convert("RGBA").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, lado - 1, lado - 1), 40, fill=255)
    im.putalpha(m); return im
IM = {}
for nome in ("eixo", "primario", "secundario", "levo"):
    IM[(nome, 1000)] = load_img(nome, 1000); IM[(nome, 900)] = load_img(nome, 900)

def seta(cima, cor, sz=46):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = sz * 0.36
    if cima:
        d.polygon([(sz / 2, 2), (sz - 3, sz * 0.5), (3, sz * 0.5)], fill=cor); d.rectangle((sz / 2 - w / 2, sz * 0.48, sz / 2 + w / 2, sz - 2), fill=cor)
    else:
        d.polygon([(sz / 2, sz - 2), (sz - 3, sz * 0.5), (3, sz * 0.5)], fill=cor); d.rectangle((sz / 2 - w / 2, 2, sz / 2 + w / 2, sz * 0.52), fill=cor)
    return im

LARANJA = (232, 131, 58)
def chip(txt, cor_f=ACC, cor_t=BRANCO, sz=36, seta_dir=None, font=None):
    fnt = F(font or F_MONO, sz); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(d0.textlength(txt, font=fnt)) + 44 + (sz + 10 if seta_dir else 0); h = int(sz * 1.75)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2 if sz < 40 else 22, fill=cor_f + (255,))
    d.text((22, int(sz * 0.22)), txt, font=fnt, fill=cor_t)
    if seta_dir: im.alpha_composite(seta(seta_dir == "up", cor_t, sz), (w - sz - 20, int((h - sz) / 2)))
    return im

def indicador(nome, cima, sub=None):
    """cartão de exame: nome + seta grande laranja"""
    c = cartao(330, 150 if not sub else 190, 28); d = ImageDraw.Draw(c)
    d.text((28, 22), nome, font=F(F_SERIF, 74), fill=GRAF)
    c.alpha_composite(seta(cima, LARANJA + (255,), 84), (226, 30))
    if sub: d.text((30, 132), sub, font=F(F_MONO, 30), fill=LARANJA)
    return sombra(c, 14, 35, 6)

def rotulo_eixo(nome, horm):
    c = Image.new("RGBA", (360, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.text((0, 0), nome.upper(), font=F(F_MONO, 28), fill=CINZA)
    d.text((0, 34), horm, font=F(F_SERIF, 84), fill=ACC)
    return c
ROT = {"hipot": rotulo_eixo("Hipotálamo", "TRH"), "hipof": rotulo_eixo("Hipófise", "TSH"), "tir": rotulo_eixo("Tireoide", "T3 + T4")}

def entra(t, t0, dur=0.3): return back((t - t0) / dur), ease_out((t - t0) / (dur * 0.6))

def eixo(canvas, t, ox, oy, lado):
    k = lado / 1024
    canvas.alpha_composite(IM[("eixo", lado)], (ox, oy))
    for key, (ix, iy), t0 in (("hipot", (690, 150), E["e_hipot"]), ("hipof", (650, 470), E["e_hipof"]), ("tir", (735, 770), E["e_tir"])):
        if t >= t0:
            r = ROT[key]
            if key == "hipot" and t < E["e_trh"]: r = r.crop((0, 0, 360, 34))
            if key == "hipof" and t < E["e_tsh"]: r = r.crop((0, 0, 360, 34))
            if key == "tir" and t < E["e_t3t4"]: r = r.crop((0, 0, 360, 34))
            sc, a = entra(t, t0)
            colar(canvas, r, ox + ix * k + r.width / 2, oy + iy * k + r.height / 2, 0.9 + 0.1 * sc, a)

def checklist_em(canvas, t, titulo, itens, tempos, cy):
    n = sum(1 for x in tempos if t >= x)
    p = (t - tempos[n - 1]) / 0.25 if n else 1.0
    colar(canvas, checklist(itens, n, p, 940, titulo), 540, cy, 1.0, 1.0)

def painel(nome, t):
    p = Image.new("RGBA", (W, 960), CREME + (255,))
    if nome == "sintomas":
        checklist_em(p, t, "sintomas comuns", ["Cansaço", "Ganho de peso", "Frio o tempo todo", "Pele seca"],
                     [E["s1"], E["s2"], E["s3"], E["s4"]], 540)
    elif nome == "eixo":
        eixo(p, t, 30, 30, 900)
    elif nome in ("prim", "prim2", "sec", "sec2"):
        img = "primario" if nome.startswith("prim") else "secundario"
        ox = 30 if nome in ("prim", "sec") else -60
        p.alpha_composite(IM[(img, 900)], (ox, 30))
        tag_t = E["p_tag"] if img == "primario" else E["q_tag"]
        tag = chip("PROBLEMA NA " + ("TIREOIDE" if img == "primario" else "HIPÓFISE"), LARANJA, BRANCO, 34)
        sc, a = entra(t, tag_t)
        colar(p, tag, 540, 300 if False else 120, sc, a) if nome in ("prim", "sec") else colar(p, tag, 380, 90, 1, 1)
        if nome == "prim2":
            for t0, card, y in ((E["p_tsh"], indicador("TSH", True), 330), (E["p_t4"], indicador("T4", False, "livre"), 560)):
                sc, a = entra(t, t0); colar(p, card, 870, y, sc, a)
        if nome == "sec2":
            for t0, card, y in ((E["q_t4"], indicador("T4", False, "livre"), 330),):
                sc, a = entra(t, t0); colar(p, card, 870, y, sc, a)
            if t >= E["q_tsh"]:
                card = indicador("TSH", False, "ou normal") if t >= E["q_norm"] else indicador("TSH", False, "não sobe")
                sc, a = entra(t, E["q_tsh"]); colar(p, card, 870, 590, sc, a)
    elif nome == "causas1":
        p.alpha_composite(IM[("primario", 900)].resize((300, 300)), (390, 24))
        checklist_em(p, t, "causas principais", ["Tireoidite de Hashimoto", "Cirurgia prévia", "Falta de iodo", "Alguns medicamentos"],
                     [E["c1"], E["c2"], E["c3"], E["c4"]], 600)
    elif nome == "causas2":
        p.alpha_composite(IM[("secundario", 900)].resize((300, 300)), (390, 24))
        checklist_em(p, t, "causas principais", ["Tumor", "Hipofisite", "Cirurgia prévia"], [E["d1"], E["d2"], E["d3"]], 590)
    elif nome == "diag":
        c = cartao(940, 560, 34); d = ImageDraw.Draw(c)
        d.text((40, 34), "EXAMES DE SANGUE", font=F(F_MONO, 32), fill=CINZA)
        linhas = [("TSH", "ver se sobe ou desce", E["x_tsh"]), ("T4 livre", "ver se está baixo", E["x_t4"]),
                  ("Anti-TPO", "positivo no Hashimoto", E["x_tpo"])]
        for i, (nm, obs, t0) in enumerate(linhas):
            if i == 2 and t < t0: continue
            y = 110 + i * 140; pm = ease_out((t - t0) / 0.35)
            if pm > 0: d.rounded_rectangle((24, y - 6, 24 + (892) * pm, y + 116), 20, fill=ACC_FUNDO + (255,))
            d.text((50, y + 6), nm, font=F(F_SERIF, 76), fill=GRAF)
            d.text((430, y + 40), obs, font=F(F_SANS, 38), fill=ACC if pm > 0.5 else CINZA)
        colar(p, sombra(c), 540, 430)
        if t >= E["x_pos"]:
            sc, a = entra(t, E["x_pos"]); colar(p, carimbo("POSITIVO", 1.0, -8, 58), 760, 820, sc, a)
    elif nome == "levo":
        p.alpha_composite(IM[("levo", 900)], (90, 40))
        d = ImageDraw.Draw(p); ti = "Levotiroxina"; fnt = F(F_SERIF, 110)
        d.text((540 - d.textlength(ti, font=fnt) / 2, 120), ti, font=fnt, fill=GRAF)
        if t >= E["l_jejum"]:
            sc, a = entra(t, E["l_jejum"]); colar(p, chip("EM JEJUM, COM ÁGUA", ACC, BRANCO, 36), 540, 300, sc, a)
        if t >= E["l_min"]:
            sc, a = entra(t, E["l_min"], 0.35); colar(p, carimbo("30 A 60 MIN ANTES", 1.0, -5, 54), 540, 760, sc, a)
    return p

def gancho(canvas, t):
    tit = titulo_gancho("UMA DOENÇA EM 60 SEGUNDOS", "HIPOTIREOIDISMO", "HIPOTIREOIDISMO", MARCA["etiqueta"], 74)
    card = cartao(tit.width + 60, tit.height + 40, 36, CREME); card.alpha_composite(tit, (30, 20))
    sc, a = entra(t, 0.05, 0.35)
    if t > TOT: return
    colar(canvas, sombra(card, 16, 45, 8), 540, 400, sc, a)

def def_cards(canvas, t):
    if t >= E["h_falta"]:
        sc, a = entra(t, E["h_falta"]); colar(canvas, chip("FALTA DE HORMÔNIO DA TIREOIDE", BRANCO, GRAF, 34), 540, 330, sc, a)
    for key, x, nm in (("h_t3", 335, "T3"), ("h_t4", 745, "T4")):
        if t >= E[key]:
            sc, a = entra(t, E[key]); colar(canvas, indicador(nm, False), x, 500, sc, a)

def numero(canvas, t, n, nome, t0):
    sc, a = entra(t, t0, 0.35)
    colar(canvas, numero_gigante(n, 560), 540, 760, 0.6 + 0.4 * sc, a)
    fnt = F(F_SERIF, 120); im = Image.new("RGBA", (900, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((450 - d.textlength(nome, font=fnt) / 2, 0), nome, font=fnt, fill=GRAF)
    sc2, a2 = entra(t, t0 + 0.25)
    colar(canvas, im, 540, 1180, 1.0, a2)

def cta(canvas, t):
    t0 = E["f_curte"] - 0.3
    if t < t0: return
    c = cartao(900, 150, 36); d = ImageDraw.Draw(c)
    lg = Image.open(LOGO).convert("RGBA").resize((96, 96)); m = Image.new("L", (96, 96), 0); ImageDraw.Draw(m).ellipse((0, 0, 95, 95), fill=255); lg.putalpha(m)
    c.alpha_composite(lg, (28, 27)); fh = F(F_SANS, 42 if len(MARCA["handle"]) <= 16 else 34)
    d.text((142, 75), MARCA["handle"], font=fh, fill=GRAF, anchor="lm")
    # coração (curte)
    hx, hy = 640, 75; cheio = t >= E["f_curte"] + 0.15
    hc = (237, 73, 86) if cheio else (190, 190, 196)
    hs = 1.0 + (0.25 * (1 - ease_out((t - E["f_curte"] - 0.15) / 0.3)) if cheio else 0)
    r = 17 * hs
    d.ellipse((hx - 2 * r, hy - 1.4 * r, hx, hy + 0.6 * r), fill=hc); d.ellipse((hx, hy - 1.4 * r, hx + 2 * r, hy + 0.6 * r), fill=hc)
    d.polygon([(hx - 2 * r + 1, hy - 0.2 * r), (hx + 2 * r - 1, hy - 0.2 * r), (hx, hy + 2 * r)], fill=hc)
    seg = t >= E["f_segue"] + 0.15
    bx = 700
    d.rounded_rectangle((bx, 44, 872, 106), 16, fill=((232, 232, 236) if seg else ACC) + (255,))
    tx = "Seguindo" if seg else "Seguir"; fb = F(F_MONO, 30)
    d.text((bx + 86 - d.textlength(tx, font=fb) / 2, 56), tx, font=fb, fill=GRAF if seg else BRANCO)
    sc, a = entra(t, t0)
    colar(canvas, sombra(c), 540, 1210, sc, a)

# ---------- rosto ----------
def _warp(fr, fx, fy, s, tx_, ty_, size):
    ox = tx_ - s * fx; oy = ty_ - s * fy
    ox = min(0.0, max(size[0] - s * 1080, ox)); oy = min(0.0, max(size[1] - s * 1920, oy))
    M = np.float32([[s, 0, ox], [0, s, oy]])
    return cv2.warpAffine(fr, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

CAS = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
def achar_rosto(fr):
    g = cv2.cvtColor(cv2.resize(fr, (540, 960)), cv2.COLOR_RGB2GRAY)
    f = CAS.detectMultiScale(g, 1.1, 5, minSize=(100, 100))
    if not len(f): return None
    x, y, w, h = max(f, key=lambda q: q[2] * q[3]); return ((x + w / 2) * 2, (y + h / 2) * 2)

LEGENDA_QUEIMADA = True   # este vídeo veio com legenda branca queimada no peito; vídeo limpo: False
def apagar_legenda_queimada(fr):
    """A legenda branca queimada fica sempre no mesmo lugar do quadro original (centro, y 1470-1555,
    x 250-830), sobre a camiseta marrom. Só o branco dentro desse retângulo vai para o inpaint."""
    if not LEGENDA_QUEIMADA: return fr
    y0, y1, x0, x1 = 1462, 1562, 240, 840
    roi = fr[y0:y1, x0:x1]
    hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 2] > 165) & (hsv[..., 1] < 110)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=2)
    if m.any():
        fr = fr.copy(); fr[y0:y1, x0:x1] = cv2.inpaint(roi, m, 5, cv2.INPAINT_TELEA)
    return fr

ZOOMS = (1.00, 1.12, 1.22)
def zoom_at(t):
    i = sum(1 for x in CUTS if t >= x)
    return ZOOMS[i % 3] + 0.015 * ((t % 2.0) / 2.0)

# ---------- quadro ----------
def compose(t, fr, face):
    _, lay, nome = fase(t)
    fx, fy = face
    k = grupo_em(t)
    if lay == "full":
        canvas = Image.fromarray(_warp(fr, fx, fy, zoom_at(t), 540, 820, (1080, 1920))).convert("RGBA")
        if nome == "gancho" and t < CUTS[0]: gancho(canvas, t)
        if nome == "def": def_cards(canvas, t)
        if nome == "tsh":
            if t >= E["o_cans"]:
                sc, a = entra(t, E["o_cans"]); colar(canvas, chip("CANSAÇO QUE NÃO PASSA?", BRANCO, GRAF, 36), 540, 330, sc, a)
            if t >= E["o_tsh"]:
                sc, a = entra(t, E["o_tsh"], 0.35); colar(canvas, carimbo("PEÇA O TSH", 1.0, -6, 70), 540, 520, sc, a)
        if nome == "cta": cta(canvas, t)
        if k is not None:
            im = legenda(k, "anton"); colar(canvas, im, 540, 1440 if nome != "cta" else 1400)
    elif lay == "split":
        canvas = Image.new("RGBA", (1080, 1920), CREME + (255,))
        canvas.paste(Image.fromarray(_warp(fr, fx, fy, 1.05, 540, 430, (1080, 960))).convert("RGBA"), (0, 960))
        canvas.alpha_composite(painel(nome, t), (0, 0))
        if k is not None: colar(canvas, legenda(k, "mono"), 540, 960)
    else:
        canvas = Image.new("RGBA", (1080, 1920), CREME + (255,))
        if nome == "eixo": eixo(canvas, t, 40, 330, 1000)
        if nome == "n1": numero(canvas, t, 1, "Primário", T["n1"])
        if nome == "n2": numero(canvas, t, 2, "Secundário", T["n2"])
        if k is not None: colar(canvas, legenda(k, "mono"), 540, 1560)
    return canvas.convert("RGB")

# ---------- sons (o mix lê eventos.json) ----------
def eventos():
    ev = []
    for t0, _, nome in FASES[1:]:
        ev.append((t0, "whoosh-fast-soft"))
    for key in ("s1", "s2", "s3", "s4", "c1", "c2", "c3", "c4", "d1", "d2", "d3"):
        ev.append((E[key], "pop-small-in"))
    for key in ("h_t3", "h_t4", "p_tsh", "p_t4", "q_t4", "q_tsh", "e_trh", "e_tsh", "e_t3t4"):
        ev.append((E[key], "pop-medium-in"))
    for key in ("x_tsh", "x_t4", "x_tpo"):
        ev.append((E[key], "writing-marker-tick"))
    ev += [(0.05, "pop-medium-in"), (T["n1"], "impact-medium-firm"), (T["n2"], "impact-medium-firm"),
           (E["p_tag"], "notification-error-soft"), (E["q_tag"], "notification-error-soft"),
           (E["x_pos"], "impact-heavy-soft"), (E["l_min"], "impact-heavy-soft"), (E["o_tsh"], "impact-heavy-soft"),
           (E["l_jejum"], "pop-medium-in"), (E["h_falta"], "pop-medium-in"), (E["o_cans"], "pop-medium-in"),
           (E["f_curte"] - 0.3, "pop-medium-in"), (E["f_curte"] + 0.15, "pop-large-bubble"), (E["f_segue"] + 0.15, "click-button-medium")]
    # som suave em todo jump cut que ainda não tem som perto
    for c in CUTS:
        if not any(abs(c - t) < 0.15 for t, _ in ev): ev.append((c, "swish-soft"))
    return sorted(ev)

def main():
    args = sys.argv[1:]
    if "--seco" in args:
        for t0, lay, nome in FASES: print(f"{t0:6.2f} {lay:5s} {nome}")
        print(json.dumps({k: round(v, 2) for k, v in E.items()}))
        print("total", round(TOT, 2), "eventos", len(eventos())); return
    quadros = None
    if "--quadros" in args: quadros = [float(x) for x in args[args.index("--quadros") + 1].split(",")]
    desde = float(args[args.index("--desde") + 1]) if "--desde" in args else 0.0   # refazer só do trecho em diante
    os.makedirs(B + "/stills", exist_ok=True)
    out = B + ("/video_fim.mp4" if desde else "/video.mp4")
    enc = None if quadros else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    k = 0; last = None
    for si, ((a, b), nseg) in enumerate(zip(BND, SEGF)):
        t_ini, t_fim = k / FPS, (k + nseg) / FPS
        if quadros and not any(t_ini <= q < t_fim for q in quadros): k += nseg; continue
        if t_fim <= desde: k += nseg; continue
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC, "-vf", VF, "-f", "rawvideo", "-"],
                               stdout=subprocess.PIPE)
        face = None
        for j in range(nseg):
            buf = dec.stdout.read(1080 * 1920 * 3)
            fr = last if len(buf) < 1080 * 1920 * 3 else np.frombuffer(buf, np.uint8).reshape(1920, 1080, 3)
            last = fr
            if face is None: face = achar_rosto(fr) or (540, 1000)
            t = k / FPS
            if quadros:
                if any(abs(t - q) < 0.5 / FPS for q in quadros):
                    compose(t, apagar_legenda_queimada(fr), face).save(f"{B}/stills/q_{t:05.2f}.jpg", quality=88)
            else:
                enc.stdin.write(compose(t, apagar_legenda_queimada(fr), face).tobytes())
            k += 1
        dec.stdout.close(); dec.wait()
        print("seg", si, f"{t_fim:.1f}s", flush=True)
    if enc: enc.stdin.close(); enc.wait()
    json.dump({"total": TOT, "eventos": eventos()}, open(B + "/eventos.json", "w"))
    print("done", TOT)

if __name__ == "__main__":
    main()
