"""Transcreve a fala com tempo de cada palavra (faster-whisper).

Uso (rodar na pasta de trabalho):
    python -I transcrever.py <video> [--termos "tireoide, TSH, T4 livre"] [--modelo medium]

Saída: words_raw.json  {nome_do_arquivo_sem_extensão: [[palavra, ini, fim], ...]}
Se o arquivo já existir, junta a chave nova (dá para transcrever vários takes, um por vez).
--termos vira o initial_prompt: ajuda o Whisper com siglas e nomes do tema.
Sem memória para o "medium", cai sozinho para o "small".
"""
import json, os, subprocess, sys, tempfile

args = sys.argv[1:]
if not args: sys.exit(__doc__)
video = args[0]
def opt(n, d):
    return args[args.index(n) + 1] if n in args else d
termos = opt("--termos", None)
modelo = opt("--modelo", "medium")

from faster_whisper import WhisperModel

wav = os.path.join(tempfile.gettempdir(), "transcrever_tmp.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)

def rodar(nome):
    m = WhisperModel(nome, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(wav, language="pt", word_timestamps=True, initial_prompt=termos)
    return [[x.word, round(x.start, 2), round(x.end, 2)] for s in segs for x in s.words]

try:
    ws = rodar(modelo)
except (MemoryError, RuntimeError) as e:
    print(f"{modelo} falhou ({e}); usando small", flush=True)
    ws = rodar("small")

chave = os.path.splitext(os.path.basename(video))[0]
out = json.load(open("words_raw.json", encoding="utf-8")) if os.path.exists("words_raw.json") else {}
out[chave] = ws
json.dump(out, open("words_raw.json", "w", encoding="utf-8"), ensure_ascii=False)
print(chave, "|", "".join(w[0] for w in ws))
print(f"{len(ws)} palavras, {ws[0][1] if ws else 0:.2f}s a {ws[-1][2] if ws else 0:.2f}s")
