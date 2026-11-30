"""Limpa a voz sem abafar (30/11/2026: a limpeza forte cortava 7 a 12 dB acima de 8 kHz e a voz saía abafada).

Mede o piso de ruído do take e escolhe a limpeza mais leve que resolve:
- piso abaixo de -45 dB (sala quieta, caso comum do celular): só highpass 75 Hz + afftdn leve + gate suave.
- piso entre -45 e -38 dB: afftdn médio.
- piso acima de -38 dB (ruído alto: ar-condicionado, rua): afftdn forte + anlmdn. Pode tirar brilho; avisar.
Nunca usa lowpass. Depois compara os agudos com o bruto e avisa se perdeu mais de 2 dB acima de 4 kHz.

Uso: python -I denoise.py <saida_dir> <take>=<arquivo> ...
"""
import subprocess, sys, os, numpy as np

def rd(p):
    c = ["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, dtype=np.int16).astype(float) / 32768

def floor_db(x):
    h = 2400; r = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)])
    return float(np.percentile(20 * np.log10(r + 1e-9), 10))

def agudos(x):
    n = min(len(x), 48000 * 40); X = np.abs(np.fft.rfft(x[:n])) ** 2; f = np.fft.rfftfreq(n, 1 / 48000)
    b = lambda a, c: 10 * np.log10(X[(f >= a) & (f < c)].sum() + 1e-12)
    return b(4000, 12000) - b(200, 1000)

def chain(fl):
    thr = min(0.05, max(0.004, 10 ** ((max(fl, -60) + 9) / 20)))
    gate = f"agate=threshold={thr:.4f}:ratio=2:attack=5:release=250:range=0.4"
    if fl < -45: return "leve", f"highpass=f=75,afftdn=nr=10:nf=-50:tn=1,{gate}"
    if fl < -38: return "médio", f"highpass=f=80,afftdn=nr=16:nf=-48:tn=1,{gate}"
    return "forte", f"highpass=f=90,afftdn=nr=24:nf=-45:tn=1,anlmdn=s=4:p=0.002:m=11,{gate}"

def run(out, items):
    os.makedirs(out, exist_ok=True)
    for c, p in items:
        x = rd(p); fl = floor_db(x); nivel, af = chain(fl); o = f"{out}/{c}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "48000", "-af", af, o], check=True)
        y = rd(o); perda = agudos(x) - agudos(y)
        print(c, f"piso {fl:.1f} dB -> {floor_db(y):.1f} dB, limpeza {nivel}, agudos {-perda:+.1f} dB"
              + ("  ATENÇÃO: voz perdeu brilho, ouvir antes de seguir" if perda > 2 else ""))

if __name__ == "__main__":
    run(sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]])
