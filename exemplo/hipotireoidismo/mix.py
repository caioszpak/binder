"""Mix do Reel (modelo: hipotireoidismo). Uso: python -I mix.py (depois do render.py e do denoise.py dn <take>=<video>).
 voz (trechos cortados, fade 8 ms) + efeitos de eventos.json + beat contínuo.
Alvo -14 LUFS, pico real <= -1 dBTP."""
import json, subprocess, os
B = os.path.dirname(os.path.abspath(__file__))
_cima = os.path.abspath(os.path.join(B, "..", ".."))
SKILL = os.environ.get("MK_SKILL") or (_cima if os.path.exists(os.path.join(_cima, "scripts", "estilo.py")) else os.path.expanduser("~/.claude/skills/binder"))
K = os.path.join(SKILL, "assets", "sfx")
MUS = os.path.join(SKILL, "assets", "beat.wav")
TAKE = "hipotireoidismo"
VOZ_EQ = "equalizer=f=3500:t=q:w=1:g=2,treble=g=1.5:f=9000"   # presença leve para a voz passar por cima do beat
_d = json.load(open(K + "/sounds.json", encoding="utf-8")); S = {x["id"]: x for x in (_d["sounds"] if isinstance(_d, dict) else _d)}
BND = json.load(open(B + "/bounds.json"))[TAKE]
ev = json.load(open(B + "/eventos.json")); TOT = ev["total"]; EV = ev["eventos"]
inp = []; fc = []; vl = []
for i, (a, b) in enumerate(BND):
    d = round((b - a) * 30) / 30
    inp += ["-ss", str(a), "-t", str(b - a), "-i", B + "/dn/" + TAKE + ".wav"]
    fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,atrim=0:{d:.4f},apad=whole_dur={d:.4f},asetpts=N/SR/TB,"
              f"afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.008):.4f}:d=0.008[v{i}]")
    vl.append(f"[v{i}]")
fc.append("".join(vl) + f"concat=n={len(vl)}:v=0:a=1,{VOZ_EQ},apad=whole_dur={TOT:.4f},atrim=0:{TOT:.4f}[voz]")
n = len(BND); lab = []
AJUSTE = {"swish-soft": -5, "whoosh-fast-soft": -3, "pop-small-in": -2, "writing-marker-tick": 0, "impact-heavy-soft": -1,
          "impact-medium-firm": 0, "notification-error-soft": -4, "pop-large-bubble": 0, "click-button-medium": 0}
for j, (t, sid) in enumerate(EV):
    s = S[sid]; start = max(0, t - s.get("sync", {}).get("at", 0)); ms = int(start * 1000)
    g = s.get("under_voiceover_db", -3) - 6 + AJUSTE.get(sid, 0)
    inp += ["-i", K + "/" + s["file"]]
    fc.append(f"[{n + j}:a]aformat=channel_layouts=mono,volume={g}dB,adelay={ms},apad=whole_dur={TOT:.3f},atrim=0:{TOT:.3f}[s{j}]")
    lab.append(f"[s{j}]")
inp += ["-stream_loop", "3", "-i", MUS]; mi = n + len(EV)
fc.append(f"[{mi}:a]aformat=channel_layouts=mono,volume=-15dB,equalizer=f=300:t=q:w=1:g=-3,equalizer=f=3000:t=q:w=1.5:g=-3,atrim=0:{TOT:.3f},afade=t=in:d=0.3,afade=t=out:st={TOT - 1.2:.2f}:d=1.2[mus]")
lab.append("[mus]")
fc.append("[voz]" + "".join(lab) + f"amix=inputs={len(lab) + 1}:normalize=0:duration=first,pan=stereo|c0=c0|c1=c0[mix]")
subprocess.check_call(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[mix]", "-c:a", "pcm_s16le", "-ar", "48000", B + "/mix_raw.wav"])
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", B + "/mix_raw.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); g = -14 - I
print("lufs bruto", I, "ganho", round(g, 2))
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", B + "/mix_raw.wav", "-af", f"volume={g}dB,alimiter=limit=0.85:level=disabled",
                       "-c:a", "aac", "-b:a", "192k", B + "/audio.m4a"])
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", B + "/video.mp4", "-i", B + "/audio.m4a", "-c:v", "copy", "-c:a", "copy",
                       "-shortest", B + "/reel_" + TAKE + ".mp4"])
print("ok")
