"""Folha de quadros: 1 quadro a cada N segundos numa imagem só (para olhar enquadramento,
cenário e se o vídeo veio com legenda queimada).

Uso: python -I folha.py <video> <saida.jpg> [--cada 3] [--colunas 9]
"""
import math, subprocess, sys

args = sys.argv[1:]
if len(args) < 2: sys.exit(__doc__)
video, saida = args[0], args[1]
cada = float(args[args.index("--cada") + 1]) if "--cada" in args else 3.0
col = int(args[args.index("--colunas") + 1]) if "--colunas" in args else 9
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", video]).decode().split()[0])
n = max(1, int(dur // cada))
lin = math.ceil(n / col)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf",
                f"fps=1/{cada},scale=240:-2,tile={col}x{lin}", "-frames:v", "1", "-q:v", "3", saida], check=True)
print(f"{saida}: {n} quadros, {dur:.1f}s")
