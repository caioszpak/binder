"""Gera as imagens do vídeo pela API da OpenAI (GPT, padrão) ou do Gemini.

Uso:
    python -I gerar_imagem.py --plano img/plano.json          # todas as imagens do plano, na ordem
    python -I gerar_imagem.py "prompt" img/saida.png [--ref img/base.png]
Opções: --provedor openai|gemini (padrão: openai se houver OPENAI_API_KEY, senão gemini)
        --modelo <nome>   (padrão: gpt-image-1 / gemini-3.1-flash-lite-image; ou OPENAI_IMAGE_MODEL / GEMINI_IMAGE_MODEL)
        --refazer         (gera de novo mesmo se o arquivo já existir)

Plano (img/plano.json), escrito pelo agente seguindo IMAGENS.md:
    {"estilo": "<bloco de estilo>", "imagens": [
       {"nome": "eixo", "momento": "12.1", "palavra": "hipotálamo", "descricao": "...", "prompt": "...", "ref": null},
       {"nome": "primario", "ref": "eixo", "prompt": "Keep EXACTLY ... Change only this: ..."}]}
    Cada imagem sai em img/<nome>.png. "ref" = nome de outra imagem do plano (gerada antes) ou caminho.
    O prompt final = estilo + prompt (o estilo não entra quando a imagem tem ref; o prompt já pede para manter tudo).

Chaves: OPENAI_API_KEY / GEMINI_API_KEY no ambiente ou num .env na pasta da skill (nunca vai para o Git).
Sem chave nenhuma: o script avisa e imprime os prompts, para gerar à mão (ChatGPT ou gemini.google.com)
e salvar em img/<nome>.png. Nunca gera várias versões "para escolher": 1 imagem por item do plano.
Sai com 0 (tudo ok), 1 (alguma falhou) ou 2 (sem chave: prompts impressos).
"""
import base64, io, json, os, sys, urllib.error, urllib.request, uuid
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent


def env(nome):
    if os.environ.get(nome):
        return os.environ[nome].strip()
    f = SKILL / ".env"
    if f.exists():
        for linha in f.read_text(encoding="utf-8").splitlines():
            if linha.startswith(nome + "="):
                return linha.split("=", 1)[1].strip().strip('"')
    return None


def _post(url, data, headers, timeout=300):
    req = urllib.request.Request(url, data=data, headers=headers)
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def openai(prompt, ref, modelo):
    key = env("OPENAI_API_KEY")
    if not ref:
        r = _post("https://api.openai.com/v1/images/generations",
                  json.dumps({"model": modelo, "prompt": prompt, "size": "1024x1024", "n": 1}).encode(),
                  {"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    else:  # edição com imagem de referência (multipart)
        b = uuid.uuid4().hex
        parts = []
        for k, v in (("model", modelo), ("prompt", prompt), ("size", "1024x1024"), ("n", "1")):
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        mime = "image/png" if str(ref).lower().endswith(".png") else "image/jpeg"
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{Path(ref).name}"\r\n'
                     f'Content-Type: {mime}\r\n\r\n'.encode() + Path(ref).read_bytes() + b"\r\n")
        parts.append(f"--{b}--\r\n".encode())
        r = _post("https://api.openai.com/v1/images/edits", b"".join(parts),
                  {"Content-Type": f"multipart/form-data; boundary={b}", "Authorization": f"Bearer {key}"})
    return base64.b64decode(r["data"][0]["b64_json"])


def gemini(prompt, ref, modelo):
    partes = [{"text": prompt}]
    if ref:
        mime = "image/png" if str(ref).lower().endswith(".png") else "image/jpeg"
        partes.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(Path(ref).read_bytes()).decode()}})
    corpo = {"contents": [{"parts": partes}],
             "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "1:1"}}}
    r = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
              json.dumps(corpo).encode(), {"Content-Type": "application/json", "x-goog-api-key": env("GEMINI_API_KEY")})
    for p in (r.get("candidates") or [{}])[0].get("content", {}).get("parts", []):
        if "inlineData" in p:
            return base64.b64decode(p["inlineData"]["data"])
    raise RuntimeError("resposta sem imagem: " + str(r)[:300])


def gerar(prompt, saida, ref, provedor, modelo):
    from PIL import Image
    fn = openai if provedor == "openai" else gemini
    try:
        img = fn(prompt, ref, modelo)
    except urllib.error.HTTPError as e:
        print(f"ERRO {saida}: {e.code} {e.read().decode()[:300]}"); return False
    except Exception as e:
        print(f"ERRO {saida}: {e}"); return False
    saida = Path(saida); saida.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(io.BytesIO(img)).convert("RGB")
    im.save(saida, quality=92) if saida.suffix.lower() in (".jpg", ".jpeg") else im.save(saida)
    print(f"OK {saida} ({im.width}x{im.height}, {provedor} {modelo})"); return True


def main():
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
    provedor = opt("--provedor") or ("openai" if env("OPENAI_API_KEY") else "gemini" if env("GEMINI_API_KEY") else None)
    if provedor == "openai":
        modelo = opt("--modelo") or env("OPENAI_IMAGE_MODEL") or "gpt-image-1"
    else:
        modelo = opt("--modelo") or env("GEMINI_IMAGE_MODEL") or "gemini-3.1-flash-lite-image"
    if "--plano" in a:
        pf = Path(opt("--plano")); plano = json.loads(pf.read_text(encoding="utf-8"))
        pasta = pf.parent; estilo = plano.get("estilo", "")
        itens = []
        for x in plano["imagens"]:
            ref = x.get("ref")
            if ref and not Path(ref).suffix: ref = pasta / f"{ref}.png"
            prompt = x["prompt"] if ref else f"{estilo} {x['prompt']}".strip()
            itens.append((pasta / f"{x['nome']}.png", prompt, ref))
    else:
        itens = [(Path(a[1]), a[0], opt("--ref"))]
    if not provedor:
        print("Sem OPENAI_API_KEY nem GEMINI_API_KEY. Gere à mão (ChatGPT ou gemini.google.com), 1:1, e salve assim:\n")
        for saida, prompt, ref in itens:
            print(f"== {saida}" + (f"  (anexar {ref} como referência)" if ref else "") + f"\n{prompt}\n")
        return 2
    ok = True
    for saida, prompt, ref in itens:
        if saida.exists() and "--refazer" not in a:
            print(f"já existe {saida}"); continue
        ok &= gerar(prompt, saida, ref, provedor, modelo)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
