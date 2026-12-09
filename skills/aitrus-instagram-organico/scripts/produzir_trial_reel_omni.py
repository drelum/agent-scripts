#!/usr/bin/env python3
"""Produz um Trial Reel 2D animado (9:16, 15s) no Estilo A da @aitrus.br via Gemini Omni 1.2 Flash,
com composição de títulos na zona segura, normalização -16 LUFS e QA automático embutido
(transcrição de áudio via faster-whisper + medição de duração/loudness + folha de 6 quadros).

Uso (requer AI_STUDIO_API_KEY via Infisical `--env=prod --path=/ads`):
  cd /home/drelu/Projects/painel && infisical run --silent --env=prod --path=/ads -- \
    uv run --no-project --with google-genai --with pillow --with faster-whisper python \
      /home/drelu/Projects/agent-scripts/skills/aitrus-instagram-organico/scripts/produzir_trial_reel_omni.py \
      --spec reel.json --saida-dir ./saida [--resolucao 360p|720p|1080p] [--seed 42]

Clipe gerado no Google Flow (padrão desde 09/12/2026, skill `google-flow`): passar o MP4 baixado com
`--bruto clipe.mp4 --resolucao 720p`; a API não é chamada e o resto (overlays, -16 LUFS, folha, QA) roda igual:
  uv run --no-project --with pillow --with faster-whisper python produzir_trial_reel_omni.py \
    --spec reel.json --saida-dir ./saida --resolucao 720p --bruto ./flow/clipe.mp4

Modo QA avulso (somente auditar um MP4 já existente sem chamar a API):
  uv run --no-project --with faster-whisper python produzir_trial_reel_omni.py --qa-only ./video.mp4

Formato de reel.json:
{
  "slug": "trial-reel-03-exemplo",
  "titulo_previa": "Trial Reel #03 · Título",
  "prompt_omni": "Create a crisp 15-second vertical 9:16 2D minimalist indie webcomic animation...",
  "refs": [],
  "overlays": [
    {"inicio": 0.0, "fim": 3.5, "texto": "Frase curta de gancho."},
    {"inicio": 3.5, "fim": 7.5, "texto": "Segunda batida."},
    {"inicio": 7.5, "fim": 11.5, "texto": "Terceira batida."},
    {"inicio": 11.5, "fim": 15.8, "texto": "Virada seca."}
  ],
  "legenda": "Texto da legenda do Reel..."
}
(Se `refs` for omitido ou vazio, usa automaticamente assets/ref-estilo-a-balcao.png e assets/ref-estilo-a-close.png.)
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_REFS = [
    SKILL_DIR / "assets" / "ref-estilo-a-balcao.png",
    SKILL_DIR / "assets" / "ref-estilo-a-close.png",
]
MARCA = Path("/home/drelu/Projects/context/aitrus/marca")
W, H = 1080, 1920
NOITE = (14, 26, 43)
COBALTO = (49, 106, 184)
COBALTO_CLARO = (139, 176, 224)
BRANCO = (255, 255, 255)


def get_font(tam: int, peso: int = 500, display: bool = False) -> ImageFont.FreeTypeFont:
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
    return f


def run(cmd: list[str]) -> tuple[str, str]:
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Erro cmd: {' '.join(cmd[:8])}\n{p.stderr[-1000:]}")
    return p.stdout, p.stderr


def ffprobe_dur(path: Path) -> float:
    out, _ = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out.strip())


def medir_loudness(path: Path) -> dict:
    _, err = run([
        "ffmpeg", "-v", "info", "-i", str(path),
        "-af", "ebur128=framelog=quiet", "-f", "null", "-",
    ])
    m_i = re.search(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", err)
    m_tp = re.search(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", err)
    return {
        "integrated_lufs": float(m_i.group(1)) if m_i else None,
        "true_peak_dbfs": float(m_tp.group(1)) if m_tp else None,
    }


def rodar_qa_audio(mp4: Path, out_json: Path | None = None) -> dict:
    """Roda QA automático leve: duração, loudness e transcrição pt-BR com timestamps por palavra."""
    from faster_whisper import WhisperModel

    dur = round(ffprobe_dur(mp4), 2)
    loud = medir_loudness(mp4)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs_iter, info = model.transcribe(str(mp4), language="pt", word_timestamps=True, vad_filter=True)
    segs = []
    for s in segs_iter:
        txt = s.text.strip()
        if txt:
            palavras = [
                {"inicio": round(w.start, 2), "fim": round(w.end, 2), "palavra": w.word.strip()}
                for w in (s.words or [])
                if w.word.strip()
            ]
            segs.append({"inicio": round(s.start, 2), "fim": round(s.end, 2), "texto": txt, "palavras": palavras})

    relatorio = {
        "arquivo": mp4.name,
        "duracao_s": dur,
        "loudness": loud,
        "idioma_detectado": info.language,
        "prob_idioma": round(info.language_probability, 3),
        "transcricao_completa": " ".join(s["texto"] for s in segs),
        "segmentos": segs,
    }
    if out_json is not None:
        out_json.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")
    resumo_segs = " | ".join(f"[{s['inicio']:.2f}-{s['fim']:.2f}s] {s['texto']}" for s in segs)
    print(f"QA AUDIO ({mp4.name}): dur={dur}s | LUFS={loud['integrated_lufs']} | {resumo_segs or '(sem fala)'}", flush=True)
    return relatorio


def wrap_lines(d: ImageDraw.ImageDraw, text: str, max_w: int, font: ImageFont.FreeTypeFont) -> list[str]:
    words = text.split()
    lines, cur = [], ""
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


def jpeg_b64(path: Path) -> str:
    im = Image.open(path).convert("RGB")
    im.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    b = io.BytesIO()
    im.save(b, format="JPEG", quality=90)
    return base64.b64encode(b.getvalue()).decode("ascii")


def gerar_omni(prompt: str, refs: list[Path], raw_mp4: Path, resolucao: str, seed: int) -> None:
    if raw_mp4.exists() and raw_mp4.stat().st_size > 30_000:
        print(f"CACHE {raw_mp4.name}", flush=True)
        return
    chave = os.environ.get("AI_STUDIO_API_KEY")
    if not chave:
        raise RuntimeError("AI_STUDIO_API_KEY ausente (usar Infisical --env=prod --path=/ads).")
    from google import genai

    cliente = genai.Client(api_key=chave)
    entrada = [{"type": "image", "data": jpeg_b64(r), "mime_type": "image/jpeg"} for r in refs]
    entrada.append({"type": "text", "text": prompt})
    t0 = time.monotonic()
    print(f"Gerando {raw_mp4.name} no Gemini Omni 1.2 Flash ({resolucao}, 15s, {len(refs)} refs, seed={seed})...", flush=True)
    inter = cliente.interactions.create(
        model="models/gemini-omni-1.2-flash",
        input=entrada,
        generation_config={"max_output_tokens": 65536, "seed": seed},
        response_modalities=["video"],
        response_format={"type": "video", "duration": "15s", "aspect_ratio": "9:16", "resolution": resolucao, "delivery": "uri"},
        timeout=600,
        api_version="v1beta",
    )
    salvo = False
    for passo in inter.steps or []:
        if passo.type == "model_output" and passo.content:
            for parte in passo.content:
                if parte.type == "video" and not salvo:
                    if getattr(parte, "data", None):
                        raw_mp4.write_bytes(base64.b64decode(parte.data))
                    else:
                        nome = parte.uri.split("/")[-1].split(":")[0]
                        for _ in range(90):
                            st = cliente.files.get(name=f"files/{nome}").state.name
                            if st == "ACTIVE":
                                break
                            if st == "FAILED":
                                raise RuntimeError("Arquivo Omni falhou no Google.")
                            time.sleep(4)
                        cliente.files.download(file=parte.uri, destination=str(raw_mp4))
                    salvo = True
    if not salvo:
        raise RuntimeError("Omni não retornou vídeo.")
    print(f"OK bruto: {raw_mp4.name} ({time.monotonic() - t0:.1f}s)", flush=True)


def montar_final(raw_mp4: Path, out_mp4: Path, spec: dict, resolucao: str, tmp_dir: Path) -> Path:
    ov_pngs = []
    for idx, ov_spec in enumerate(spec["overlays"]):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        f_h = get_font(54, 800, display=True)
        lines = wrap_lines(od, ov_spec["texto"], W - 176, f_h)
        if len(lines) > 2:
            f_h = get_font(46, 800, display=True)
            lines = wrap_lines(od, ov_spec["texto"], W - 176, f_h)
        od.rounded_rectangle([64, 245, W - 64, 420], radius=24, fill=(246, 248, 250, 236))
        ty = 269 if len(lines) == 2 else 299
        lh = int(f_h.size) + 12
        for ln in lines:
            lw = od.textlength(ln, font=f_h)
            od.text(((W - lw) / 2, ty), ln, font=f_h, fill=(14, 26, 43, 255))
            ty += lh
        if spec.get("mostrar_marca_rodape", False):
            od.rounded_rectangle([72, 1502, 240, 1546], radius=12, fill=(246, 248, 250, 224))
            od.text((90, 1510), "@aitrus.br", font=get_font(24, 700), fill=(49, 106, 184, 255))
        p = tmp_dir / f"ov-{idx}.png"
        ov.save(p)
        ov_pngs.append((float(ov_spec["inicio"]), float(ov_spec["fim"]), p))

    inputs = ["-i", str(raw_mp4)]
    for _, _, p in ov_pngs:
        inputs += ["-i", str(p)]
    fc = [f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,format=rgba[v0]"]
    prev = "v0"
    for i, (st, en, _) in enumerate(ov_pngs):
        nxt = f"v{i + 1}"
        # Intervalo semiaberto [st, en) evita sobreposição de 1 frame na troca de legendas
        fc.append(f"[{prev}][{i + 1}:v]overlay=0:0:enable='gte(t,{st:.2f})*lt(t,{en:.2f})'[{nxt}]")
        prev = nxt
    fc.append(f"[{prev}]format=yuv420p[vout]")

    af_parts = []
    for janela in spec.get("silenciar_audio", []) or []:
        st_m, en_m = float(janela[0]), float(janela[1])
        r = 0.04
        af_parts.append(
            f"volume='if(between(t,{st_m - r:.2f},{st_m:.2f}),1-(t-{st_m - r:.2f})/{r:.2f},"
            f"if(between(t,{st_m:.2f},{en_m:.2f}),0,"
            f"if(between(t,{en_m:.2f},{en_m + r:.2f}),(t-{en_m:.2f})/{r:.2f},1)))':eval=frame"
        )
    af_parts.append("loudnorm=I=-16:TP=-1.5:LRA=11")

    run([
        "ffmpeg", "-y", "-v", "error",
        *inputs,
        "-filter_complex", ";".join(fc),
        "-map", "[vout]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-af", ",".join(af_parts),
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(out_mp4),
    ])

    dur = ffprobe_dur(out_mp4)
    # Folha de 15 quadros (1 fps: 0.5s..14.5s) para conferência fiel de sincronia cena/fala/legenda
    n_frames = max(6, min(15, int(round(dur))))
    ts = [min(dur - 0.15, i + 0.5) for i in range(n_frames)]
    cols = 5
    rows = (n_frames + cols - 1) // cols
    cw, ch, gap, hdr = 216, 384, 10, 58
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * gap, hdr + rows * ch + (rows + 1) * gap), (10, 18, 30))
    sd = ImageDraw.Draw(sheet)
    titulo = spec.get("titulo_previa", spec["slug"])
    sd.text((gap, 14), f"{titulo} ({resolucao} · {dur:.1f}s · 1 fps · 9:16)", font=get_font(22, 800, display=True), fill=BRANCO)
    for i, t in enumerate(ts):
        fpng = tmp_dir / f"frame-{i:02d}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(out_mp4), "-frames:v", "1", str(fpng)])
        fim = Image.open(fpng).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        x = gap + (i % cols) * (cw + gap)
        y = hdr + gap + (i // cols) * (ch + gap)
        sheet.paste(fim, (x, y))
        sd.rounded_rectangle([x + 6, y + 6, x + 72, y + 30], radius=6, fill=NOITE)
        sd.text((x + 13, y + 10), f"{t:.1f}s", font=get_font(14, 700), fill=COBALTO_CLARO)
    prev_path = out_mp4.parent / f"previa-{spec['slug']}-{resolucao}.jpg"
    sheet.save(prev_path, format="JPEG", quality=92)
    return prev_path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", type=Path)
    ap.add_argument("--saida-dir", type=Path)
    ap.add_argument("--resolucao", default="360p", choices=["360p", "720p", "1080p"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--qa-only", type=Path, default=None)
    ap.add_argument("--bruto", type=Path, default=None, help="clipe já gerado (Google Flow): pula a API")
    args = ap.parse_args()

    if args.qa_only:
        rodar_qa_audio(args.qa_only, args.qa_only.with_suffix(".qa.json"))
        return

    if not args.spec or not args.saida_dir:
        raise SystemExit("Informe --spec e --saida-dir (ou --qa-only <video.mp4>).")

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    out_dir = args.saida_dir / spec["slug"]
    tmp_dir = out_dir / ".tmp"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    refs = [Path(r) for r in spec.get("refs", [])] or DEFAULT_REFS
    for r in ([] if args.bruto else refs):
        if not r.exists():
            raise SystemExit(f"Referência visual ausente: {r}")

    raw_mp4 = tmp_dir / f"omni-bruto-{args.resolucao}.mp4"
    out_mp4 = out_dir / f"{spec['slug']}-{args.resolucao}.mp4"
    if args.bruto:
        if not args.bruto.is_file():
            raise SystemExit(f"Clipe bruto ausente: {args.bruto}")
        shutil.copy2(args.bruto, raw_mp4)
    else:
        gerar_omni(spec["prompt_omni"], refs, raw_mp4, args.resolucao, args.seed)
    prev = montar_final(raw_mp4, out_mp4, spec, args.resolucao, tmp_dir)
    if spec.get("legenda"):
        (out_dir / "legenda.txt").write_text(spec["legenda"], encoding="utf-8")
    rodar_qa_audio(out_mp4, out_dir / f"qa-audio-{args.resolucao}.json")
    print(f"OK Trial Reel: {out_mp4} | Prévia: {prev}", flush=True)


if __name__ == "__main__":
    main()
