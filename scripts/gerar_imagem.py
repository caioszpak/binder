"""Gera 1 imagem pela API do Gemini (modo econômico, 1K, ~US$ 0,03 por imagem).

Uso:
    python -I gerar_imagem.py "prompt" saida.jpg [--ref base.jpg] [--proporcao 1:1] [--modelo nome]

Chave: variável de ambiente GEMINI_API_KEY ou arquivo .env na pasta da skill com a linha
GEMINI_API_KEY=... (o .env nunca vai para o Git). Pegue a chave em https://aistudio.google.com/apikey

Regras: 1 imagem por ideia visual, sem gerar várias versões "para escolher"; sem texto na imagem
(o rótulo entra por código); --ref com a primeira imagem da série para o layout bater.
Sai com 0 (ok) ou 1 (erro da API / resposta sem imagem).
"""
import base64, io, json, os, sys, urllib.error, urllib.request
from pathlib import Path

MODELO = "gemini-3.1-flash-lite-image"
SKILL = Path(__file__).resolve().parent.parent


def chave():
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    env = SKILL / ".env"
    if env.exists():
        for linha in env.read_text(encoding="utf-8").splitlines():
            if linha.startswith("GEMINI_API_KEY="):
                return linha.split("=", 1)[1].strip().strip('"')
    sys.exit("Falta GEMINI_API_KEY (ambiente ou .env na pasta da skill).")


def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    prompt, saida = a[0], Path(a[1])
    def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
    ref, prop, modelo = opt("--ref"), opt("--proporcao", "1:1"), opt("--modelo", MODELO)
    partes = [{"text": prompt}]
    if ref:
        mime = "image/png" if ref.lower().endswith(".png") else "image/jpeg"
        partes.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(Path(ref).read_bytes()).decode()}})
    corpo = {"contents": [{"parts": partes}],
             "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": prop}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
        data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": chave()})
    try:
        resp = json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        print(f"Erro {e.code}: {e.read().decode()[:400]}"); return 1
    for p in (resp.get("candidates") or [{}])[0].get("content", {}).get("parts", []):
        if "inlineData" in p:
            from PIL import Image
            im = Image.open(io.BytesIO(base64.b64decode(p["inlineData"]["data"]))).convert("RGB")
            saida.parent.mkdir(parents=True, exist_ok=True)
            im.save(saida, quality=92) if saida.suffix.lower() in (".jpg", ".jpeg") else im.save(saida)
            print(f"OK {saida} ({im.width}x{im.height}, {modelo})"); return 0
    print("Sem imagem na resposta:", str(resp)[:400]); return 1


if __name__ == "__main__":
    sys.exit(main())
