#!/usr/bin/env python3
"""Gera assets/vinheta-abertura.mp4 (2,0 s, noite) e assets/fecho.mp4 (3,0 s, noite, 2 linhas)
diretamente dos vetores e tokens oficiais em ~/Projects/context/aitrus/marca/ (manual v2.3.0, logo 1.1).
"""
import math
import os
from pathlib import Path
import subprocess
import sys

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
MARCA = Path(os.environ.get("DEMO_MARCA", Path.home() / "Projects/context/aitrus/marca"))
sys.path.insert(0, str(MARCA))

from PIL import Image, ImageDraw, ImageFont
import gerar_logo as gl

W, H, FPS = 1440, 900, 30


def cubic_bezier(p1x, p1y, p2x, p2y, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(24):
        u = 0.5 * (lo + hi)
        m = 1.0 - u
        bx = 3 * m * m * u * p1x + 3 * m * u * u * p2x + u * u * u
        if bx < x:
            lo = u
        else:
            hi = u
    u = 0.5 * (lo + hi)
    m = 1.0 - u
    return 3 * m * m * u * p1y + 3 * m * u * u * p2y + u * u * u


def ease_marca(x):
    return cubic_bezier(0.2, 0.7, 0.2, 1.0, x)


def ease_css(x):
    return cubic_bezier(0.25, 0.1, 0.25, 1.0, x)


def apply_alpha(img, alpha):
    if alpha >= 0.999:
        return img
    if alpha <= 0.001:
        return Image.new("RGBA", img.size, (0, 0, 0, 0))
    out = img.copy()
    out.putalpha(out.getchannel("A").point(lambda v: int(round(v * alpha))))
    return out


def scale_around_center(img, s):
    if s >= 0.999:
        return img
    if s <= 0.01:
        return Image.new("RGBA", img.size, (0, 0, 0, 0))
    nw, nh = max(1, round(img.width * s)), max(1, round(img.height * s))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", img.size, (0, 0, 0, 0))
    canvas.paste(resized, ((img.width - nw) // 2, (img.height - nh) // 2), resized)
    return canvas


def fonte(tam, peso=500):
    f = ImageFont.truetype(str(MARCA / "fontes" / "DMSans-variavel.ttf"), tam)
    vals = []
    for a in f.get_variation_axes():
        nome = a.get("name", b"")
        if b"Weight" in nome:
            vals.append(peso)
        elif b"Optical" in nome:
            vals.append(max(a["minimum"], min(a["maximum"], tam * 0.75)))
        else:
            vals.append(a["default"])
    f.set_variation_by_axes(vals)
    return f


def fundo_noite_com_orbita():
    bg = Image.new("RGBA", (W, H), gl.T["cor"]["noite"])
    orb_size = round(920 / 1920 * W)
    orb_img = gl.png(*gl.so_simbolo("orbita", 64), {"simbolo": gl.TELA["azul-noite"]}, orb_size)
    orb_img = apply_alpha(orb_img, 0.15)
    ox = W - round(orb_size * 0.48)
    oy = -round(orb_size * 0.48)
    bg.alpha_composite(orb_img, (ox, oy))
    return bg


def gerar_abertura(out_mp4):
    dur = 2.0
    logo_w = round(900 / 1920 * W)  # 675 px = 46,9% da largura (video-quadros.html)
    vb, _ = gl.logo_horizontal()
    vb_w, _ = vb
    cx_vb, cy_vb = gl.centro_simbolo_original()
    cores = {"simbolo": gl.TELA["azul-noite"], "nome": gl.TELA["branco"]}

    pecas_prims = gl.partes_simbolo(cx_vb, cy_vb, gl.K_SIMBOLO, "normal", "simbolo")
    pecas_imgs = [gl.png(vb, parte, cores, logo_w) for parte in pecas_prims]
    wm_img = gl.png(vb, [("forma", gl.contornos_nome(), "nome")], cores, logo_w)

    lw, lh = wm_img.size
    scale_vb = lw / vb_w
    cx_px, cy_px = cx_vb * scale_vb, cy_vb * scale_vb
    sym_r = int(math.ceil(max(cx_px, cy_px, lh - cy_px) + 20))
    sym_size = sym_r * 2
    pecas_sym = []
    for pimg in pecas_imgs:
        c = Image.new("RGBA", (sym_size, sym_size), (0, 0, 0, 0))
        c.paste(pimg, (sym_r - round(cx_px), sym_r - round(cy_px)), pimg)
        pecas_sym.append(c)

    bg = fundo_noite_com_orbita()
    logo_x, logo_y = (W - lw) // 2, (H - lh) // 2
    sym_x, sym_y = logo_x + round(cx_px) - sym_r, logo_y + round(cy_px) - sym_r
    wm_dx_max = round(60 * scale_vb)

    part = out_mp4.with_suffix(".part.mp4")
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(part),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    delays = (0.0, 0.18, 0.36)
    for f in range(int(round(dur * FPS))):
        t = f / FPS
        frame = bg.copy()
        rot_p = ease_marca(t / 1.1)
        angle_css = -120.0 * (1.0 - rot_p)
        sym_comp = Image.new("RGBA", (sym_size, sym_size), (0, 0, 0, 0))
        for idx, p_img in enumerate(pecas_sym):
            u = (t - delays[idx]) / 0.5
            if u <= 0.0:
                continue
            p = ease_marca(u)
            sym_comp.alpha_composite(apply_alpha(scale_around_center(p_img, p), p))
        if abs(angle_css) > 0.01:
            sym_comp = sym_comp.rotate(-angle_css, resample=Image.Resampling.BICUBIC, expand=False)
        frame.alpha_composite(sym_comp, (sym_x, sym_y))
        if t > 1.1:
            wp = ease_css((t - 1.1) / 0.5)
            dx = round(-wm_dx_max * (1.0 - wp))
            frame.alpha_composite(apply_alpha(wm_img, wp), (logo_x + dx, logo_y))
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg falhou em abertura")
    part.replace(out_mp4)
    print(f"abertura pronta: {out_mp4} (2,00 s · noite)")


def gerar_fecho(out_mp4, linha1="Compra no ponto.", linha2="aitrus.com.br"):
    dur = 3.0
    bg = fundo_noite_com_orbita()
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cores = {"simbolo": gl.TELA["azul-noite"], "nome": gl.TELA["branco"]}
    logo_img = gl.png(*gl.logo_horizontal(), cores, 420)
    lw, lh = logo_img.size

    f1, f2 = fonte(34, 600), fonte(28, 700)
    d = ImageDraw.Draw(fg)
    b1, b2 = d.textbbox((0, 0), linha1, font=f1), d.textbbox((0, 0), linha2, font=f2)
    h1, w1 = b1[3] - b1[1], b1[2] - b1[0]
    h2, w2 = b2[3] - b2[1], b2[2] - b2[0]
    gap1, gap2 = 42, 16
    top_y = (H - (lh + gap1 + h1 + gap2 + h2)) // 2

    fg.alpha_composite(logo_img, ((W - lw) // 2, top_y))
    d.text(((W - w1) // 2 - b1[0], top_y + lh + gap1 - b1[1]), linha1, font=f1, fill="#eef2f7")
    d.text(((W - w2) // 2 - b2[0], top_y + lh + gap1 + h1 + gap2 - b2[1]), linha2, font=f2, fill=gl.TELA["azul-noite"])

    part = out_mp4.with_suffix(".part.mp4")
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(part),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    steady = None
    for f in range(int(round(dur * FPS))):
        t = f / FPS
        if t < 0.42:
            p = ease_marca(t / 0.40)
            frame = bg.copy()
            frame.alpha_composite(apply_alpha(fg, p), (0, round(14 * (1.0 - p))))
            proc.stdin.write(frame.convert("RGB").tobytes())
        else:
            if steady is None:
                frame = bg.copy()
                frame.alpha_composite(fg, (0, 0))
                steady = frame.convert("RGB").tobytes()
            proc.stdin.write(steady)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg falhou em fecho")
    part.replace(out_mp4)
    # Mantém também fecho.png estático atualizado para qualquer uso de imagem única
    frame_png = bg.copy()
    frame_png.alpha_composite(fg, (0, 0))
    frame_png.convert("RGB").save(out_mp4.with_suffix(".png"))
    print(f"fecho pronto: {out_mp4} (3,00 s · noite · 2 linhas) + {out_mp4.with_suffix('.png')}")


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    gerar_abertura(ASSETS / "vinheta-abertura.mp4")
    gerar_fecho(ASSETS / "fecho.mp4")


if __name__ == "__main__":
    main()
