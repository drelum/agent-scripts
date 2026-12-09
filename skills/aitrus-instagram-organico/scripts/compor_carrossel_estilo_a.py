#!/usr/bin/env python3
"""Compositor reutilizável de Carrosséis Estilo A (4:5, 1080×1350) da @aitrus.br.

Uso:
  uv run --no-project --with pillow python compor_carrossel_estilo_a.py \
    --spec carrossel.json --artes-dir ./artes --saida-dir ./prontos [--previa ./previa.jpg]

Formato de carrossel.json:
{
  "slug": "carrossel-06-exemplo",
  "titulo_previa": "Carrossel 06 · Título",
  "legenda": "Texto da legenda...",
  "slides": [
    {"n": 1, "arte": "s1.png", "texto": "Manchete curta.", "sub": null},
    ...
  ]
}
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

MARCA = Path("/home/drelu/Projects/context/aitrus/marca")
W, H = 1080, 1350
NOITE = (14, 26, 43)
PAPEL = (246, 248, 250)
BRANCO = (255, 255, 255)
COBALTO = (49, 106, 184)
COBALTO_CLARO = (139, 176, 224)
SIG_COL = (142, 158, 178)

_FONT_CACHE: dict[tuple[int, int, bool], ImageFont.FreeTypeFont] = {}


def get_font(tam: int, peso: int = 500, display: bool = False) -> ImageFont.FreeTypeFont:
    key = (tam, peso, display)
    if key not in _FONT_CACHE:
        fname = "Archivo-variavel.ttf" if display else "DMSans-variavel.ttf"
        f = ImageFont.truetype(str(MARCA / "fontes" / fname), tam)
        vals = []
        for a in f.get_variation_axes():
            nome = a.get("name", b"")
            if b"Weight" in nome:
                vals.append(max(a["minimum"], min(a["maximum"], peso)))
            elif b"Optical" in nome:
                vals.append(max(a["minimum"], min(a["maximum"], tam * 0.75)))
            else:
                vals.append(a["default"])
        f.set_variation_by_axes(vals)
        _FONT_CACHE[key] = f
    return _FONT_CACHE[key]


def wrap_lines(d: ImageDraw.ImageDraw, text: str, max_w: int, font: ImageFont.FreeTypeFont) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if d.textlength(cand, font=font) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def harmonizar_fundo(art: Image.Image) -> Image.Image:
    art = art.convert("RGB")
    px = art.load()
    w, h = art.size
    corners = [px[4, 4], px[w - 5, 4], px[4, h - 5], px[w - 5, h - 5]]
    bg_r = sum(c[0] for c in corners) / 4
    bg_g = sum(c[1] for c in corners) / 4
    bg_b = sum(c[2] for c in corners) / 4
    if min(bg_r, bg_g, bg_b) > 232:
        dr, dg, db = PAPEL[0] - bg_r, PAPEL[1] - bg_g, PAPEL[2] - bg_b
        lut_r = [max(0, min(255, int(round(i + dr * max(0.0, (i - 200) / 55.0))))) for i in range(256)]
        lut_g = [max(0, min(255, int(round(i + dg * max(0.0, (i - 200) / 55.0))))) for i in range(256)]
        lut_b = [max(0, min(255, int(round(i + db * max(0.0, (i - 200) / 55.0))))) for i in range(256)]
        r, g, b = art.split()
        art = Image.merge("RGB", (r.point(lut_r), g.point(lut_g), b.point(lut_b)))
    return art


def compor(spec: dict, artes_dir: Path, saida_dir: Path, previa: Path | None) -> None:
    slides = spec["slides"]
    total = len(slides)
    dest = saida_dir / spec["slug"]
    dest.mkdir(parents=True, exist_ok=True)
    out_paths: list[Path] = []

    for s in slides:
        im = Image.new("RGB", (W, H), PAPEL)
        d = ImageDraw.Draw(im)

        ay = 250
        f_h = get_font(56, 800, display=True)
        lines = wrap_lines(d, s["texto"], W - 144, f_h)
        if len(lines) > 2:
            for sz in (48, 44, 40, 36):
                cand = get_font(sz, 800, display=True)
                cand_lines = wrap_lines(d, s["texto"], W - 128, cand)
                lh_c = sz + 12
                if len(cand_lines) <= 2 or (48 + len(cand_lines) * lh_c <= ay - 14):
                    f_h, lines = cand, cand_lines
                    break
        lh = int(f_h.size) + (12 if len(lines) >= 3 else 14)
        total_txt_h = len(lines) * lh - (12 if len(lines) >= 3 else 14)
        ty = max(44, (ay - total_txt_h) // 2)
        assert ty + total_txt_h <= ay - 10, f"Manchete invadiu a arte no slide {s['n']}: '{s['texto']}'"
        for line in lines:
            lw = d.textlength(line, font=f_h)
            d.text(((W - lw) / 2, ty), line, font=f_h, fill=NOITE)
            ty += lh

        art = harmonizar_fundo(Image.open(artes_dir / s["arte"])).resize((920, 920), Image.Resampling.LANCZOS)
        ax = (W - 920) // 2
        im.paste(art, (ax, ay))

        if s.get("sub"):
            f_sub = get_font(27, 600, display=False)
            sw = d.textlength(s["sub"], font=f_sub)
            d.text(((W - sw) / 2, ay + 920 + 36), s["sub"], font=f_sub, fill=COBALTO)

        f_sig = get_font(22, 600, display=False)
        d.text((76, H - 64), "@aitrus.br", font=f_sig, fill=SIG_COL)
        pg = f"{s['n']}/{total}"
        d.text((W - 76 - d.textlength(pg, font=f_sig), H - 64), pg, font=f_sig, fill=SIG_COL)

        p = dest / f"{s['n']:02d}.png"
        im.save(p, format="PNG")
        out_paths.append(p)

    if spec.get("legenda"):
        (dest / "legenda.txt").write_text(spec["legenda"], encoding="utf-8")

    if previa is not None:
        cw, ch, gap, hdr, lbl_h = 540, 675, 28, 136, 44
        mw = total * cw + (total + 1) * gap
        mh = hdr + lbl_h + ch + 2 * gap
        sheet = Image.new("RGB", (mw, mh), (10, 18, 30))
        sd = ImageDraw.Draw(sheet)
        sd.text((gap, 30), spec.get("titulo_previa", spec["slug"]), font=get_font(38, 800, display=True), fill=BRANCO)
        sd.text((gap, 82), "Estilo A · 1080×1350 (4:5) prontos para @aitrus.br", font=get_font(23, 500), fill=COBALTO_CLARO)
        for i, p in enumerate(out_paths):
            x = gap + i * (cw + gap)
            y = hdr + gap
            sd.text((x, y - 34), f"SLIDE {i + 1}", font=get_font(20, 700), fill=COBALTO_CLARO if i < total - 1 else BRANCO)
            sheet.paste(Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS), (x, y))
            sd.rectangle([x, y, x + cw, y + ch], outline=(48, 72, 104), width=2)
        previa.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(previa, format="JPEG", quality=94)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True, type=Path)
    ap.add_argument("--artes-dir", required=True, type=Path)
    ap.add_argument("--saida-dir", required=True, type=Path)
    ap.add_argument("--previa", type=Path, default=None)
    args = ap.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    compor(spec, args.artes_dir, args.saida_dir, args.previa)
    print(f"OK carrossel {spec['slug']} em {args.saida_dir / spec['slug']}")


if __name__ == "__main__":
    main()
