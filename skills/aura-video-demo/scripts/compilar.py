#!/usr/bin/env python3
"""Compila uma série de episódios (definida em <pasta>/serie.yaml) em:
- MP4 contínuo HD 1440×900 com capítulos nativos (ffmetadata);
- MP4 contínuo Web 960×600 (24 fps) com capítulos nativos;
- Timestamps para YouTube / Notion;
- Player HTML5 interativo com tabela de conteúdo clicável (padrão tokens.json).

Uso (também acionado por `demo compilar <pasta> [--marca aitrus|otimiza|todas]`):
  python3 compilar.py <pasta-da-serie> [--marca aitrus|otimiza|todas]
"""
import argparse
import html
import json
import os
import subprocess
from pathlib import Path

import yaml

MARCA_DIR = Path(os.environ.get("DEMO_MARCA", Path.home() / "Projects/context/aitrus/marca"))


def duracao(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out)


def fmt_mmss(seg: float) -> str:
    s = int(round(seg))
    return f"{s // 60:02d}:{s % 60:02d}"


def compilar_marca(base: Path, cfg: dict, marca: str) -> None:
    finais = base / cfg.get("pasta_finais", "finais")
    compilado = base / cfg.get("pasta_saida", "compilado")
    compilado.mkdir(parents=True, exist_ok=True)

    titulo_serie = cfg.get("titulo") or base.name
    slug_serie = cfg.get("slug") or base.name
    episodios = cfg.get("episodios") or []
    if not episodios:
        raise SystemExit(f"{base / 'serie.yaml'} sem `episodios`")

    sufixo = "" if marca == "aitrus" else f"-{marca}"
    tem_vinheta = marca == "aitrus"
    vinheta_s = float(cfg.get("vinheta_s", 2.0))
    fecho_s = float(cfg.get("fecho_s", 3.0))

    partes = []
    capitulos = []
    cursor = 0.0
    tmp_dir = compilado / f"_tmp_{marca}"
    tmp_dir.mkdir(exist_ok=True)

    for idx, ep in enumerate(episodios):
        stem = ep.get("slug_file", ep["slug"])
        src = finais / f"{stem}{sufixo}.mp4"
        if not src.exists():
            # Fallback: busca em <base>/<pasta>/saidas/<stem><sufixo>.mp4
            pasta_ep = ep.get("pasta")
            alt = (base / pasta_ep / "saidas" / f"{stem}{sufixo}.mp4") if pasta_ep else None
            if alt and alt.exists():
                src = alt
            else:
                raise SystemExit(f"Arquivo ausente: {src}")
        dur = duracao(src)

        if tem_vinheta:
            t_ini = 0.0 if idx == 0 else vinheta_s
            t_fim = dur if idx == len(episodios) - 1 else max(t_ini + 1.0, dur - fecho_s)
        else:
            t_ini, t_fim = 0.0, dur

        seg_path = tmp_dir / f"cap-{idx + 1:02d}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-ss", f"{t_ini:.3f}", "-to", f"{t_fim:.3f}", "-i", str(src),
                "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-r", "30",
                "-vf", "scale=1440:900:flags=lanczos,setsar=1", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                str(seg_path),
            ],
            check=True,
        )
        d_seg = duracao(seg_path)
        partes.append(seg_path)
        num = ep.get("num", idx + 1)
        capitulos.append({
            "num": num,
            "titulo": ep["titulo"],
            "curto": ep.get("curto", ep["titulo"]),
            "resumo": ep.get("resumo", ""),
            "inicio": round(cursor, 3),
            "fim": round(cursor + d_seg, 3),
            "duracao": round(d_seg, 2),
            "mmss": fmt_mmss(cursor),
        })
        cursor += d_seg

    nome_marca = "aitrus" if marca == "aitrus" else "Otimiza"
    meta_path = tmp_dir / "chapters.ffmetadata"
    meta_lines = [
        ";FFMETADATA1",
        f"title={titulo_serie} — Série Completa ({nome_marca})",
        f"artist={nome_marca}",
        "",
    ]
    for cap in capitulos:
        meta_lines += [
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={int(round(cap['inicio'] * 1000))}",
            f"END={int(round(cap['fim'] * 1000))}",
            f"title={cap['num']:02d}. {cap['titulo']}",
            "",
        ]
    meta_path.write_text("\n".join(meta_lines), encoding="utf-8")

    concat_list = tmp_dir / "concat.txt"
    concat_list.write_text("\n".join(f"file '{p.resolve()}'" for p in partes) + "\n", encoding="utf-8")

    out_hd = compilado / f"{slug_serie}-completo-{marca}.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-i", str(meta_path), "-map_metadata", "1", "-map_chapters", "1",
            "-c", "copy", "-movflags", "+faststart",
            str(out_hd),
        ],
        check=True,
    )

    out_web = compilado / f"{slug_serie}-completo-{marca}-web.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(out_hd), "-i", str(meta_path),
            "-map", "0:v", "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1",
            "-vf", "scale=960:600:flags=lanczos", "-r", "24",
            "-c:v", "libx264", "-crf", "24", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
            str(out_web),
        ],
        check=True,
    )

    yt_path = compilado / f"capitulos-youtube-{marca}.txt"
    yt_lines = [
        f"{titulo_serie} — Guia Completo ({nome_marca})",
        f"Duração total: {fmt_mmss(cursor)}",
        "",
        "Capítulos:",
    ] + [f"{c['mmss']} {c['num']:02d}. {c['titulo']}" for c in capitulos]
    yt_path.write_text("\n".join(yt_lines) + "\n", encoding="utf-8")

    tokens = json.loads((MARCA_DIR / "tokens.json").read_text(encoding="utf-8"))
    cor = tokens["cor"]
    if marca == "aitrus":
        svg_raw = (MARCA_DIR / "logo/aitrus-noite.svg").read_text(encoding="utf-8")
        if svg_raw.startswith("<?xml"):
            svg_raw = svg_raw.split("?>", 1)[1].strip()
        logo_svg = f'<div class="brand-logo" aria-label="aitrus">{svg_raw}</div>'
    else:
        logo_svg = '<div class="brand-wordmark">Otimiza</div>'

    titulo_pagina = f"{titulo_serie} — Guia Completo · {nome_marca}"
    chapters_json = json.dumps(capitulos, ensure_ascii=False)
    n_caps = len(capitulos)
    html_out = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(titulo_pagina)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --noite: {cor['noite']}; --noite-2: {cor['noite-2']}; --azul: {cor['azul']};
      --azul-noite: {cor['azul-noite']}; --produto: {cor['produto']};
      --texto: #eef2f7; --texto-2: #b8c3d1; --borda: rgba(139, 176, 224, 0.16);
      --ativo-bg: rgba(49, 106, 184, 0.22);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; min-height: 100vh; color: var(--texto); display: flex; flex-direction: column;
      background: radial-gradient(1200px 600px at 15% -10%, rgba(49, 106, 184, 0.22), transparent 60%), var(--noite);
      font-family: "DM Sans", system-ui, -apple-system, sans-serif;
    }}
    header {{
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
      padding: 18px 28px; border-bottom: 1px solid var(--borda);
      background: rgba(14, 26, 43, 0.85); backdrop-filter: blur(10px);
    }}
    .brand-left {{ display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }}
    .brand-logo svg {{ height: 26px; width: auto; display: block; }}
    .brand-wordmark {{ font-family: "Archivo", system-ui, sans-serif; font-weight: 800; font-size: 20px; letter-spacing: -0.02em; color: #fff; }}
    .divider {{ width: 1px; height: 22px; background: var(--borda); }}
    .series-title {{ font-family: "Archivo", system-ui, sans-serif; font-weight: 800; font-size: 17px; letter-spacing: -0.02em; color: #fff; }}
    .series-meta {{ font-size: 13px; color: var(--texto-2); }}
    .controls-top {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .pill {{
      background: var(--noite-2); border: 1px solid var(--borda); color: var(--texto); border-radius: 10px;
      padding: 7px 12px; font: 500 13px/1 "DM Sans", system-ui, sans-serif; cursor: pointer; transition: background 180ms, border-color 180ms;
    }}
    .pill:hover {{ border-color: var(--azul-noite); }}
    .pill.active {{ background: var(--azul); border-color: var(--azul); color: #fff; font-weight: 700; }}
    main {{
      width: 100%; max-width: 1420px; margin: 0 auto; padding: 24px 28px 36px; flex: 1;
      display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(320px, 0.85fr); gap: 24px; align-items: start;
    }}
    @media (max-width: 1020px) {{ main {{ grid-template-columns: 1fr; padding: 16px; }} header {{ padding: 14px 16px; }} }}
    .stage {{ display: flex; flex-direction: column; gap: 14px; }}
    .video-shell {{
      position: relative; background: #060b13; border-radius: 16px; overflow: hidden;
      border: 1px solid var(--borda); box-shadow: 0 30px 60px -34px rgba(0,0,0,.75); aspect-ratio: 16 / 10;
    }}
    video {{ width: 100%; height: 100%; display: block; background: #060b13; }}
    .now-playing {{
      background: var(--noite-2); border: 1px solid var(--borda); border-radius: 14px; padding: 16px 20px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
    }}
    .now-badge {{ display: inline-block; font-size: 12px; font-weight: 700; color: var(--azul-noite); text-transform: uppercase; letter-spacing: .04em; margin-bottom: 4px; }}
    .now-title {{ font-family: "Archivo", system-ui, sans-serif; font-weight: 800; font-size: 20px; letter-spacing: -0.02em; margin: 0 0 4px; color: #fff; }}
    .now-desc {{ margin: 0; font-size: 14px; color: var(--texto-2); line-height: 1.45; }}
    .nav-btns {{ display: flex; gap: 8px; flex-shrink: 0; }}
    .toc {{ background: var(--noite-2); border: 1px solid var(--borda); border-radius: 16px; padding: 18px; display: flex; flex-direction: column; gap: 10px; }}
    .toc-head {{ display: flex; align-items: baseline; justify-content: space-between; padding: 2px 4px 8px; border-bottom: 1px solid var(--borda); }}
    .toc-head h2 {{ margin: 0; font-family: "Archivo", system-ui, sans-serif; font-weight: 800; font-size: 16px; letter-spacing: -0.015em; }}
    .toc-head span {{ font-size: 12px; color: var(--texto-2); }}
    .chapter-btn {{
      position: relative; width: 100%; text-align: left; background: rgba(14, 26, 43, 0.55); border: 1px solid transparent;
      border-radius: 12px; padding: 12px 14px; color: var(--texto); cursor: pointer; display: grid;
      grid-template-columns: 32px 1fr auto; gap: 12px; align-items: start; overflow: hidden; transition: background 180ms, border-color 180ms;
    }}
    .chapter-btn:hover {{ background: rgba(49, 106, 184, 0.14); border-color: rgba(139, 176, 224, 0.35); }}
    .chapter-btn.active {{ background: var(--ativo-bg); border-color: var(--azul-noite); }}
    .chapter-num {{
      width: 32px; height: 32px; border-radius: 9px; background: rgba(139, 176, 224, 0.12); color: var(--azul-noite);
      font-family: "Archivo", system-ui, sans-serif; font-weight: 800; font-size: 14px; display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    }}
    .chapter-btn.active .chapter-num {{ background: var(--azul); color: #fff; }}
    .chapter-body {{ min-width: 0; }}
    .chapter-title {{ font-family: "Archivo", system-ui, sans-serif; font-weight: 700; font-size: 14px; line-height: 1.25; margin-bottom: 3px; color: #fff; }}
    .chapter-sub {{ font-size: 12px; line-height: 1.38; color: var(--texto-2); }}
    .chapter-time {{ font-variant-numeric: tabular-nums; font-size: 12px; font-weight: 700; color: var(--azul-noite); padding-top: 2px; }}
    .chapter-bar {{ position: absolute; left: 0; bottom: 0; height: 3px; width: 0%; background: linear-gradient(90deg, var(--azul), var(--azul-noite)); transition: width 150ms linear; }}
    .shortcuts {{ padding: 6px 4px 0; font-size: 12px; color: var(--texto-2); display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
    kbd {{ background: rgba(255,255,255,.08); border: 1px solid var(--borda); border-radius: 5px; padding: 1px 5px; font: 700 11px/1.3 "DM Sans", monospace; color: var(--texto); }}
  </style>
</head>
<body>
  <header>
    <div class="brand-left">
      {logo_svg}
      <div class="divider"></div>
      <div>
        <div class="series-title">{html.escape(titulo_serie)} — Guia Completo</div>
        <div class="series-meta">{n_caps} temas · {fmt_mmss(cursor)} no total · clique em qualquer capítulo para saltar direto</div>
      </div>
    </div>
    <div class="controls-top">
      <button class="pill active" data-src="{out_hd.name}" id="btn-hd">HD 1440×900</button>
      <button class="pill" data-src="{out_web.name}" id="btn-web">Leve 960×600</button>
      <button class="pill" id="btn-speed" title="Alterar velocidade">1×</button>
    </div>
  </header>
  <main>
    <section class="stage">
      <div class="video-shell"><video id="player" controls preload="metadata" playsinline src="{out_hd.name}"></video></div>
      <div class="now-playing">
        <div>
          <div class="now-badge" id="now-badge">Tema 01 de {n_caps:02d}</div>
          <h1 class="now-title" id="now-title"></h1>
          <p class="now-desc" id="now-desc"></p>
        </div>
        <div class="nav-btns">
          <button class="pill" id="btn-prev">← Anterior</button>
          <button class="pill active" id="btn-next">Próximo tema →</button>
        </div>
      </div>
    </section>
    <aside class="toc" aria-label="Tabela de conteúdo">
      <div class="toc-head"><h2>Escolha o tema</h2><span>{n_caps} capítulos</span></div>
      <div id="toc-list"></div>
      <div class="shortcuts">
        <span>Atalhos: <kbd>1</kbd>–<kbd>{n_caps}</kbd> saltar tema</span>
        <span><kbd>Espaço</kbd> play/pausa</span>
      </div>
    </aside>
  </main>
  <script>
    const CHAPTERS = {chapters_json};
    const video = document.getElementById('player');
    const tocList = document.getElementById('toc-list');
    const nowBadge = document.getElementById('now-badge');
    const nowTitle = document.getElementById('now-title');
    const nowDesc = document.getElementById('now-desc');
    const btnPrev = document.getElementById('btn-prev');
    const btnNext = document.getElementById('btn-next');
    const btnSpeed = document.getElementById('btn-speed');
    const btnHd = document.getElementById('btn-hd');
    const btnWeb = document.getElementById('btn-web');
    const SPEEDS = [1, 1.25, 1.5, 2];
    let speedIdx = 0, activeIdx = 0, pendingSeek = null;
    const buttons = CHAPTERS.map((ch, idx) => {{
      const btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'chapter-btn';
      btn.innerHTML = `<div class="chapter-num">${{String(ch.num).padStart(2,'0')}}</div><div class="chapter-body"><div class="chapter-title">${{ch.titulo}}</div><div class="chapter-sub">${{ch.resumo}}</div></div><div class="chapter-time">${{ch.mmss}}</div><div class="chapter-bar"></div>`;
      btn.addEventListener('click', () => jumpTo(idx, true));
      tocList.appendChild(btn); return btn;
    }});
    function setActive(idx, progress = 0) {{
      activeIdx = idx; const ch = CHAPTERS[idx];
      nowBadge.textContent = `Tema ${{String(ch.num).padStart(2,'0')}} de ${{String(CHAPTERS.length).padStart(2,'0')}} · ${{ch.mmss}}`;
      nowTitle.textContent = ch.titulo; nowDesc.textContent = ch.resumo;
      buttons.forEach((b, i) => {{
        b.classList.toggle('active', i === idx);
        const bar = b.querySelector('.chapter-bar');
        bar.style.width = i < idx ? '100%' : i > idx ? '0%' : `${{Math.max(0, Math.min(100, progress * 100)).toFixed(1)}}%`;
      }});
      btnPrev.disabled = idx === 0; btnNext.disabled = idx === CHAPTERS.length - 1;
      btnPrev.style.opacity = idx === 0 ? '0.45' : '1'; btnNext.style.opacity = idx === CHAPTERS.length - 1 ? '0.45' : '1';
    }}
    function jumpTo(idx, autoPlay = true) {{
      const target = Math.max(0, Math.min(CHAPTERS.length - 1, idx)); const ch = CHAPTERS[target];
      pendingSeek = ch.inicio + 0.05;
      const seek = () => {{ video.currentTime = ch.inicio + 0.05; if (autoPlay) video.play().catch(() => {{}}); }};
      if (video.readyState >= 1) seek(); else video.addEventListener('loadedmetadata', seek, {{ once: true }});
      history.replaceState(null, '', `#tema=${{ch.num}}`); setActive(target, 0);
    }}
    function syncFromTime() {{
      const t = video.currentTime;
      if (pendingSeek !== null) {{ if (Math.abs(t - pendingSeek) < 1.5) pendingSeek = null; else return; }}
      let idx = 0; for (let i = 0; i < CHAPTERS.length; i++) if (t >= CHAPTERS[i].inicio - 0.1) idx = i;
      const ch = CHAPTERS[idx]; setActive(idx, ch.duracao > 0 ? (t - ch.inicio) / ch.duracao : 0);
    }}
    video.addEventListener('timeupdate', syncFromTime); video.addEventListener('seeked', syncFromTime);
    btnPrev.addEventListener('click', () => jumpTo(activeIdx - 1, true));
    btnNext.addEventListener('click', () => jumpTo(activeIdx + 1, true));
    btnSpeed.addEventListener('click', () => {{ speedIdx = (speedIdx + 1) % SPEEDS.length; video.playbackRate = SPEEDS[speedIdx]; btnSpeed.textContent = `${{SPEEDS[speedIdx]}}×`; }});
    function switchSource(btn) {{
      const wasPlaying = !video.paused, t = video.currentTime, rate = video.playbackRate;
      [btnHd, btnWeb].forEach(b => b.classList.toggle('active', b === btn));
      video.src = btn.dataset.src;
      video.addEventListener('loadedmetadata', () => {{ video.currentTime = t; video.playbackRate = rate; if (wasPlaying) video.play().catch(() => {{}}); }}, {{ once: true }});
    }}
    btnHd.addEventListener('click', () => switchSource(btnHd)); btnWeb.addEventListener('click', () => switchSource(btnWeb));
    document.addEventListener('keydown', (e) => {{
      if (e.target && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
      if (e.key >= '1' && e.key <= String(CHAPTERS.length)) {{ e.preventDefault(); jumpTo(Number(e.key) - 1, true); }}
      else if (e.key === ' ' && document.activeElement !== video) {{ e.preventDefault(); if (video.paused) video.play().catch(() => {{}}); else video.pause(); }}
      else if (e.key.toLowerCase() === 'n') jumpTo(activeIdx + 1, true);
      else if (e.key.toLowerCase() === 'p') jumpTo(activeIdx - 1, true);
    }});
    const m = location.hash.match(/tema=(\\d+)/);
    if (m) {{ const n = Number(m[1]) - 1; if (n >= 0 && n < CHAPTERS.length) jumpTo(n, false); else setActive(0, 0); }}
    else setActive(0, 0);
  </script>
</body>
</html>
"""
    html_path = compilado / ("index.html" if marca == "aitrus" else f"player-{marca}.html")
    html_path.write_text(html_out, encoding="utf-8")

    for f in tmp_dir.iterdir():
        f.unlink()
    tmp_dir.rmdir()

    print(f"=== COMPILADO [{marca}] ({fmt_mmss(cursor)}) ===")
    print(f"  HD  : {out_hd} ({out_hd.stat().st_size / 1e6:.1f} MB)")
    print(f"  Web : {out_web} ({out_web.stat().st_size / 1e6:.1f} MB)")
    print(f"  YT  : {yt_path}")
    print(f"  HTML: {html_path}")
    for c in capitulos:
        print(f"    {c['mmss']}  {c['num']:02d}. {c['titulo']} ({c['duracao']:.1f}s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta", help="Pasta da série contendo serie.yaml")
    ap.add_argument("--marca", choices=["aitrus", "otimiza", "todas"], default="aitrus")
    args = ap.parse_args()
    base = Path(args.pasta).resolve()
    arq = base / "serie.yaml"
    if not arq.exists():
        raise SystemExit(f"{arq} não existe (crie serie.yaml com titulo, slug e episodios)")
    cfg = yaml.safe_load(arq.read_text(encoding="utf-8")) or {}
    marcas = ["aitrus", "otimiza"] if args.marca == "todas" else [args.marca]
    for m in marcas:
        compilar_marca(base, cfg, m)


if __name__ == "__main__":
    main()
