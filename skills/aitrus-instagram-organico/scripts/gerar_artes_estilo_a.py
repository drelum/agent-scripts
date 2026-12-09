#!/usr/bin/env python3
"""Gera artes limpas (1:1, zero texto) no Estilo A via OpenRouter (GPT Image 2.6 Flare ou Sunburst),
com retry automático e suporte opcional a `input_references` (encadeando `s1.png` em `s2..s4` para
garantir continuidade exata de personagem e vestuário).

Uso (requer OPENROUTER_API_KEY via Infisical):
  infisical run --silent --recursive --project-config-dir /home/drelu/Projects/painel -- \
    uv run --no-project --with pillow python \
      /home/drelu/Projects/agent-scripts/skills/aitrus-instagram-organico/scripts/gerar_artes_estilo_a.py \
      --spec carrossel.json --saida-dir ./artes [--modelo sunburst|flare] [--qualidade high|medium] [--encadear-s1]
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

API = "https://openrouter.ai/api/v1/images"
MODELS = {
    "flare": "openai/gpt-image-2.6-flare",
    "sunburst": "openai/gpt-image-2.6-sunburst",
}


def img_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{b64}"


def gerar_uma(slide: dict, out_dir: Path, model_id: str, qualidade: str, chave: str, refs: list[Path] | None = None) -> str:
    dest = out_dir / slide["arte"]
    if dest.exists() and dest.stat().st_size > 20_000:
        return f"CACHE {dest.name}"
    corpo: dict = {
        "model": model_id,
        "prompt": slide["prompt"],
        "aspect_ratio": slide.get("aspect_ratio", "1:1"),
        "quality": qualidade,
        "n": 1,
        "output_format": "png",
    }
    if refs:
        corpo["input_references"] = [
            {"type": "image_url", "image_url": {"url": img_data_uri(r)}}
            for r in refs
            if r.exists()
        ]
    req = urllib.request.Request(
        API,
        data=json.dumps(corpo).encode(),
        headers={"Authorization": f"Bearer {chave}", "Content-Type": "application/json"},
    )
    t0 = time.monotonic()
    for tent in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                dados = json.load(resp)
            break
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")[:300]
            if tent < 3 and e.code in (402, 429, 500, 502, 503):
                time.sleep(4 * (tent + 1))
                continue
            raise RuntimeError(f"HTTP {e.code} em {dest.name}: {body}")
        except Exception as e:
            if tent < 3:
                time.sleep(3 * (tent + 1))
                continue
            raise RuntimeError(f"Erro rede em {dest.name}: {e}")
    b64 = dados["data"][0].get("b64_json")
    if b64:
        dest.write_bytes(base64.b64decode(b64))
    else:
        with urllib.request.urlopen(dados["data"][0]["url"], timeout=90) as r:
            dest.write_bytes(r.read())
    return f"OK {dest.name} ({time.monotonic() - t0:.1f}s)"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True, type=Path)
    ap.add_argument("--saida-dir", required=True, type=Path)
    ap.add_argument("--modelo", default="sunburst", choices=list(MODELS))
    ap.add_argument("--qualidade", default="high", choices=["low", "medium", "high"])
    ap.add_argument("--encadear-s1", action="store_true", help="Gera s1 primeiro e passa s1 como input_reference em s2..sN")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()

    chave = os.environ.get("OPENROUTER_API_KEY")
    if not chave:
        raise SystemExit("OPENROUTER_API_KEY ausente. Rode via Infisical.")

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    slides = spec["slides"]
    args.saida_dir.mkdir(parents=True, exist_ok=True)
    model_id = MODELS[args.modelo]

    if args.encadear_s1 and len(slides) > 1:
        print(gerar_uma(slides[0], args.saida_dir, model_id, args.qualidade, chave), flush=True)
        s1_path = args.saida_dir / slides[0]["arte"]
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(gerar_uma, s, args.saida_dir, model_id, args.qualidade, chave, [s1_path]) for s in slides[1:]]
            for f in as_completed(futs):
                print(f.result(), flush=True)
    else:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(gerar_uma, s, args.saida_dir, model_id, args.qualidade, chave) for s in slides]
            for f in as_completed(futs):
                print(f.result(), flush=True)


if __name__ == "__main__":
    main()
