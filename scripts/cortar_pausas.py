"""Corta o espaço morto DENTRO de cada take (estilo @theodacoda, 30/11/2026).

Uso (rodar na pasta de trabalho, MK_TAKES apontando para os takes):
    python -I cortar_pausas.py words_new_raw.json [--pad 0.06] [--min 0.15] [--db -32]

Entrada: words_new_raw.json do tr2.py ({take: [[palavra, ini, fim], ...]}, tempos do arquivo original).
Saída na pasta atual:
    bounds.json   {take: [[a, b], [a, b], ...]}  trechos mantidos, em segundos do arquivo original
    words_t.json  {take: [[palavra, ini, fim], ...]}  tempos já na linha do tempo cortada do take
    cuts.json     {take: [t, ...]}  onde cada jump cut cai, na linha do tempo cortada (zoom alternado e som)

Regra: o começo é a primeira palavra menos PAD, o fim é a última palavra mais PAD+0,02.
Dentro disso, todo silêncio (silencedetect) com MIN s ou mais é cortado, sobrando PAD de cada lado.
O Whisper só define começo e fim; o corte interno vem do áudio, para não comer sílaba.
"""
import json, os, re, subprocess, sys

args = sys.argv[1:]
src = args[0]
def opt(name, default):
    return float(args[args.index(name) + 1]) if name in args else default
PAD = opt("--pad", 0.06)
MIN = opt("--min", 0.15)
DB = opt("--db", -32)
TAKES = os.environ.get("MK_TAKES", ".")

def find_take(c):
    for ext in (".mov", ".MOV", ".mp4", ".MP4", ".wav"):
        for pre in ("IMG_", ""):
            p = os.path.join(TAKES, pre + c + ext)
            if os.path.exists(p): return p
    raise SystemExit(f"take {c} não encontrado em {TAKES}")

def silences(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", f"silencedetect=n={DB}dB:d={MIN}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", o)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
    return list(zip(st, en))

raw = json.load(open(src, encoding="utf-8"))
bounds, words_t, cuts = {}, {}, {}
total_in = total_out = 0.0
for c, ws in raw.items():
    ws = [w for w in ws if w[0].strip()]
    if not ws: continue
    a0 = max(0.0, ws[0][1] - PAD); b0 = ws[-1][2] + PAD + 0.02
    segs = []; cur = a0
    for s, e in silences(find_take(c)):
        if e <= a0 or s >= b0: continue
        s2, e2 = max(s, a0) + PAD, min(e, b0) - PAD
        if e2 - s2 < 0.05: continue
        if s2 > cur: segs.append([round(cur, 3), round(s2, 3)])
        cur = e2
    if b0 > cur: segs.append([round(cur, 3), round(b0, 3)])
    segs = [x for x in segs if x[1] - x[0] >= 0.08]
    # mapa original -> cortado
    offs = []; acc = 0.0
    for x in segs:
        offs.append((x[0], x[1], acc)); acc += x[1] - x[0]
    def remap(t):
        for s, e, o in offs:
            if t < s: return round(o, 2)
            if t <= e: return round(o + t - s, 2)
        return round(acc, 2)
    bounds[c] = segs
    words_t[c] = [[w[0], remap(w[1]), remap(w[2])] for w in ws]
    cuts[c] = [round(o, 3) for _, _, o in offs[1:]]
    total_in += ws[-1][2] - ws[0][1]; total_out += acc
    n = len(ws)
    print(f"{c}: {len(segs)} trechos, {b0 - a0:.2f}s -> {acc:.2f}s, {n / acc * 60:.0f} palavras/min", flush=True)

json.dump(bounds, open("bounds.json", "w"))
json.dump(words_t, open("words_t.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(cuts, open("cuts.json", "w"))
nw = sum(len(v) for v in words_t.values())
print(f"total: {total_out:.1f}s, {nw / max(total_out, 0.01) * 60:.0f} palavras/min (meta 200 a 240)")
