#!/usr/bin/env python3
"""Crivo frio de vídeo MP4 pronto via Gemini 4 Neon (contexto zerado).

Envia o caminho do MP4 renderizado para uma instância isolada do `agy --model gemini-4-neon-high`
com permissão apenas de leitura (`read_file(*)`) em diretório temporário vazio.

Uso:
  python3 crivar_reel_neon.py /caminho/para/video-720p.mp4 [--saida relatorio.md]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

PROMPT_TEMPLATE = """Você é um diretor de criação sênior e crítico rigoroso de Reels orgânicos no Instagram para donos de farmácia independente no Brasil (público real: dono de farmácia de bairro ou pequeno grupo de 2–10 lojas).

Assista ao vídeo MP4 completo usando read_file em:
{mp4}

Seja brutalmente honesto e cirúrgico. Avalie como quem está rolando o feed do Instagram com som ligado e depois no mudo:
1. **Sincronia vídeo × áudio × lábios × legendas:** existe fala atrasada/adiantada, boca fechada enquanto fala ou mexendo sem som, SFX fora de hora, spoiler de legenda ou texto rápido demais para ler? Cite os segundos exatos.
2. **Ritmo cômico e atuação (0–15 s):** algum trecho morto/arrastado ou rápido demais? A virada bate seco e faz sentido?
3. **Qualidade visual, física e continuidade:** algum objeto flutuando, mão deformada, acessório que some entre quadros, texto/letras gerados por IA na cena, ou marca/legenda invadindo zona da UI do Reels?
4. **Áudio e voz pt-BR:** efeitos sonoros coerentes? Se houver voz, soa natural em pt-BR e sem artefatos/ruídos vocais espúrios?
5. **Veredito objetivo (0–10 em Ritmo, Sincronia, Humor/WhatsApp, Acabamento) + DECISÃO única:**
   - **PUBLICAR COMO ESTÁ** (só se todas as notas forem ≥ 8 e zero bug visual/áudio grave)
   - **AJUSTAR SÓ EDIÇÃO/LEGENDAS** (diga exatamente o que mudar em segundos)
   - **REGERAR O VÍDEO** (diga exatamente o que corrigir no roteiro/prompt)

Responda em português brasileiro, direto ao ponto, sem elogio grátis."""


def crivar(mp4: Path) -> str:
    mp4 = mp4.resolve()
    if not mp4.exists():
        raise FileNotFoundError(f"MP4 não encontrado: {mp4}")

    prompt = PROMPT_TEMPLATE.format(mp4=str(mp4))
    payload = json.dumps({"event": "user", "message": {"content": prompt}}, ensure_ascii=False)
    settings = json.dumps({
        "permissions": {
            "allow": ["read_file(*)"],
            "deny": ["command(*)", "read_url(*)", "mcp(*)", "write_file(*)", "edit_file(*)"],
        }
    })

    with tempfile.TemporaryDirectory(prefix="neon-video-qa-") as tmpd:
        proc = subprocess.run(
            [
                "agy",
                "--model", "gemini-4-neon-high",
                "--input-format", "stream-json",
                "--output-format", "stream-json",
                "--disable-slash-commands",
                "--settings", settings,
            ],
            input=payload,
            cwd=tmpd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=360,
        )

    if proc.returncode != 0:
        raise RuntimeError(f"agy falhou (exit {proc.returncode}):\n{proc.stderr[-800:]}")

    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("event") == "result":
            res = ev.get("result") or {}
            if res.get("status") == "SUCCESS" and res.get("response"):
                return str(res["response"]).strip()
            raise RuntimeError(f"Neon sem resposta utilizável: {res.get('error')}")

    raise RuntimeError(f"Nenhum evento result retornado pelo Neon.\nstderr={proc.stderr[-500:]}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4", type=Path)
    ap.add_argument("--saida", type=Path, default=None)
    args = ap.parse_args()
    resp = crivar(args.mp4)
    if args.saida:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(resp + "\n", encoding="utf-8")
        print(f"SALVO: {args.saida}", file=sys.stderr)
    print(resp)


if __name__ == "__main__":
    main()
