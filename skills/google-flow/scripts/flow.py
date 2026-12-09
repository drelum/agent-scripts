#!/usr/bin/env python3
"""Opera o Google Flow (flow.google.com) no Chrome do Windows, perfil aitrus, conta pessoal /u/1/.

Cada ação roda inteira dentro da página (um eval por ação); o Python só espera e move arquivos.
Uso: flow.py --help
"""
from __future__ import annotations

import argparse
import base64
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

WRAPPER = Path.home() / ".claude/skills/windows-chrome-browser/scripts/windows-chrome-browser"
PERFIL = "aitrus"
SESSAO = os.environ.get("FLOW_SESSION", "flow")
BASE = "https://flow.google.com/u/1/"
DOWN = Path("/mnt/c/Users/drelu/Downloads")
ENVIO = DOWN / "flow-envio"
CACHE = Path.home() / ".cache/google-flow"
ESTADO = CACHE / f"projeto-{SESSAO}.txt"
MODELOS_VIDEO = {"omni": "Omni 1.2 Flash", "veo-lp": "Veo 3.1 - Lite [Lower Priority]", "veo": "Veo 3.1 - Lite"}
MODELOS_IMAGEM = {"nb3": "🍌 Nano Banana 3", "nb2.1": "🍌 Nano Banana 2.1"}

LIB = r"""
const sleep=ms=>new Promise(r=>{if(document.visibilityState==='visible')return setTimeout(r,ms);const t0=performance.now(),ch=new MessageChannel();ch.port1.onmessage=()=>{if(performance.now()-t0>=ms){ch.port1.close();r()}else ch.port2.postMessage(0)};ch.port2.postMessage(0)});// aba oculta: o Chrome leva setTimeout a ≥1 s e as esperas estouram; MessageChannel não é segurado (09/12/2026)

const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
const lines=e=>[e.getAttribute('aria-label')||'',...(e.innerText||'').split('\n')].map(l=>l.replace(/\s+/g,' ').trim()).filter(Boolean);
const find=(sel,n,exact,root=document)=>[...root.querySelectorAll(sel)].filter(vis).find(e=>lines(e).some(l=>exact?l===n:l.startsWith(n)));
const waitFor=async(f,t=8000)=>{const t0=Date.now();while(Date.now()-t0<t){const v=f();if(v)return v;await sleep(100)}return null};
const click=async(sel,n,exact,t)=>{const e=await waitFor(()=>find(sel,n,exact),t);if(!e)throw new Error('não achei '+sel+' "'+n+'"');e.click();await sleep(250);return e};
const radio=(n,exact=true)=>click('[role=radio]',n,exact);
const creditos=()=>([...document.querySelectorAll('a')].map(a=>a.innerText.trim()).find(t=>/^\d[\d,.]* credits?$/.test(t))||'?');
const tiles=()=>[...document.querySelectorAll('flow-grid-tile-container[aria-label],[role=group][aria-label].mat-context-menu-trigger')];
const tileInfo=g=>{const t=g.innerText||'';const p=t.match(/(\d+)%/);return {titulo:g.getAttribute('aria-label'),id:g.dataset.flowId||'',video:!!g.querySelector('video')||/play_circle/.test(t),imagem:!!g.querySelector('img')&&!(g.querySelector('video')||/play_circle/.test(t)),pct:p?+p[1]:null,falhou:/fail|error|couldn.t|unable|went wrong/i.test(t),pronto:!p&&[...g.querySelectorAll('button')].some(b=>b.getAttribute('aria-label')==='More options'),texto:t.replace(/\n/g,' | ').slice(0,160)}};
const fecharMenus=async()=>{document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));const b=document.querySelector('.cdk-overlay-backdrop');if(b)b.click();await sleep(200)};
const abrirPainel=async()=>{if(!find('[role=radio]','Video',true)){await click('button','Settings trigger');await waitFor(()=>find('[role=radio]','Video',true));}};
const familia=async(nome)=>{const f=await waitFor(()=>find('button','Select model family'));if(!lines(f).some(l=>l===nome)){f.click();await sleep(300);await click('[role=menuitem]',nome,true);await sleep(300)}};
const agenteOff=async()=>{if(find('[role=textbox]','Describe your goal')||!find('[role=textbox]','What do you want to create?')){const b=find('button','Flow Agent',true);if(b){b.click();await sleep(800)}}};
const marcar=()=>{let i=+(document.body.dataset.flowSeq||0);for(const g of tiles()){if(!g.dataset.flowId){g.dataset.flowId='t'+(++i)}}document.body.dataset.flowSeq=i};
const menuTile=async(titulo,item,sub)=>{marcar();const g=/^#\d+$/.test(titulo)?tiles()[+titulo.slice(1)]:tiles().find(x=>x.getAttribute('aria-label')===titulo);if(!g)throw new Error('quadro não encontrado: '+titulo);g.scrollIntoView({block:'center'});g.dispatchEvent(new MouseEvent('mouseover',{bubbles:true}));await sleep(150);const b=[...g.querySelectorAll('button')].find(x=>x.getAttribute('aria-label')==='More options');if(!b)throw new Error('sem menu no quadro');b.click();await sleep(300);await click('[role=menuitem]',item,true);if(sub){await sleep(300);await click('[role=menuitem]',sub,false)}return true};
"""

ACOES = {
    "estado": r"""async()=>{marcar();return {url:location.href,creditos:null,agente:!!find('[role=textbox]','Describe your goal'),quadros:tiles().map(tileInfo)}}""",
    "config_imagem": r"""async(a)=>{await fecharMenus();await agenteOff();await abrirPainel();await radio('Image');
        const ar=await waitFor(()=>find('button','Aspect ratio'));if(!lines(ar).some(l=>l.endsWith(a.formato))){ar.click();await sleep(300);await click('[role=menuitemradio]',a.formato,false);await sleep(200)}
        await familia(a.modelo);await radio(a.res);await radio('x'+a.n);await sleep(300);const c=creditos();await fecharMenus();return {creditos:c}}""",
    "config_video": r"""async(a)=>{await fecharMenus();await agenteOff();await abrirPainel();await radio('Video');await radio(a.entrada);await radio(a.formato);await familia(a.modelo);
        if(a.modelo.startsWith('Omni')){await radio(a.res,false);const s=await waitFor(()=>document.querySelector('input[type=range]'));const set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;set.call(s,String(a.segundos-3));s.dispatchEvent(new Event('input',{bubbles:true}));s.dispatchEvent(new Event('change',{bubbles:true}))}
        else{await radio(a.segundos+'s')}
        await radio('x'+a.n);await sleep(400);const c=creditos();await fecharMenus();return {creditos:c}}""",
    "menu": r"""async(a)=>{await fecharMenus();await menuTile(a.titulo,a.item,a.sub);return true}""",
    "abrir_envio": r"""async()=>{if(!window.__abPatched){const o=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){document.querySelectorAll('[data-ab-upload]').forEach(x=>x.removeAttribute('data-ab-upload'));this.setAttribute('data-ab-upload','1');this.style.display='none';if(!this.isConnected)document.body.appendChild(this);return}return o.call(this)};window.__abPatched=1}
        await fecharMenus();await click('button','Add media menu');await click('[role=menuitem]','Upload',true);return !!document.querySelector('[data-ab-upload]')}""",
    "direitos": r"""async(a)=>{const d=await waitFor(()=>find('button','I agree',true),a.t||6000);if(!d)return 'sem diálogo';if(!a.ok){await click('button','Cancel',true);return 'cancelado'}d.click();await sleep(500);return 'aceito'}""",
    "creditos": r"""async()=>{await fecharMenus();const b=find('button','Account details')||document.querySelector('[aria-label^="Google Account"]');b.click();const t=await waitFor(()=>{const m=document.body.innerText.match(/([\d,.]+) Google Flow credits\s*\n?\s*(Resets[^\n]*)?/);return m&&m});await fecharMenus();return t?{creditos:t[1],renova:t[2]||''}:null}""",
    "novo_projeto": r"""async()=>{const b=await waitFor(()=>find('button','New project',true));if(!b)throw new Error('sem botão New project');b.click();const ok=await waitFor(()=>/\/project\//.test(location.href),15000);if(!ok){b.click();await waitFor(()=>/\/project\//.test(location.href),15000)}const g=find('button','Get started',true);if(g)g.click();return location.href}""",
}


def run(*args: str, check: bool = True, timeout: int = 90) -> str:
    cmd = [str(WRAPPER), "run", "--profile", PERFIL, "--session", SESSAO, "--", *args]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    out = (p.stdout + p.stderr).strip()
    if check and (p.returncode != 0 or out.startswith("✗")):
        raise SystemExit(f"falhou: {' '.join(args[:2])}: {out[-400:]}")
    return out


def acao(nome: str, **arg) -> object:
    corpo = ACOES[nome]
    js = f"(async()=>{{{LIB}\nreturn JSON.stringify(await ({corpo})({json.dumps(arg, ensure_ascii=False)}));}})()"
    b64 = base64.b64encode(js.encode()).decode()
    out = run("eval", "-b", b64, check=False)
    if "timed out" in out:  # travamento esporádico do agent-browser do Windows: uma nova tentativa
        time.sleep(2)
        out = run("eval", "-b", b64, check=False)
    ultima = [l for l in out.splitlines() if l.strip()][-1]
    if ultima.startswith("✗"):
        raise SystemExit(f"{nome}: {out[-500:]}")
    try:
        v = json.loads(ultima)
    except json.JSONDecodeError:
        raise SystemExit(f"{nome}: resposta inesperada do navegador: {out[-300:]}")
    return json.loads(v) if isinstance(v, str) else v


def url() -> str:
    return [l for l in run("get", "url").splitlines() if l.strip()][-1].strip()


def garantir_projeto() -> None:
    alvo = ESTADO.read_text().strip() if ESTADO.exists() else ""
    if not alvo:
        raise SystemExit("sem projeto: rode `flow.py projeto novo` ou `flow.py projeto <url>`")
    if not url().split("?")[0].startswith(alvo):
        run("open", alvo)
        time.sleep(4)
    acao("estado")


def prompt_de(a) -> str:
    texto = Path(a.prompt_arquivo).read_text().strip() if a.prompt_arquivo else (a.prompt or "")
    if not texto:
        raise SystemExit("prompt vazio")
    return texto


def preencher(texto: str) -> None:
    run("fill", '[aria-label="What do you want to create?"]', texto)


def esperar(antes: int, n: int, timeout: int) -> list[dict]:
    """Os quadros novos entram no topo da grade: espera o total crescer n e os n primeiros ficarem prontos."""
    t0, ult = time.time(), ""
    while time.time() - t0 < timeout:
        q = acao("estado")["quadros"]
        novos = q[:n] if len(q) >= antes + n else []
        linha = " ".join("falhou" if s["falhou"] else "pronto" if s["pronto"] else f"{s['pct'] or 0}%" for s in novos) or "na fila"
        if linha != ult:
            print(f"  {int(time.time() - t0):>3}s {linha}", flush=True)
            ult = linha
        if novos and all(s["pronto"] or s["falhou"] for s in novos):
            ruins = [s["titulo"] for s in novos if s["falhou"]]
            if ruins:
                print(f"  falhou (crédito volta em até 1 h): {ruins}", flush=True)
            return [dict(s, pos=f"#{k}") for k, s in enumerate(novos) if not s["falhou"]]
        time.sleep(4)
    raise SystemExit(f"tempo esgotado ({timeout}s)")


def baixar(titulo: str, opcao: str, saida: Path, nome: str | None, rotulo: str) -> Path:
    saida.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    with open(CACHE / "download.lock", "w") as trava:  # outro agente pode baixar ao mesmo tempo na mesma pasta
        fcntl.flock(trava, fcntl.LOCK_EX)
        frente()
        return _baixar(titulo, opcao, saida, nome, rotulo)


def frente() -> None:
    """O Chrome só entrega o download se a aba da sessão estiver na frente (testado em 09/12/2026)."""
    m = re.search(r"→ \[(t\d+)\]", run("tab", "list"))
    if not m:
        raise SystemExit("aba da sessão não encontrada em `tab list`")
    run("tab", m.group(1))


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", t.lower())


def _baixar(titulo: str, opcao: str, saida: Path, nome: str | None, rotulo: str) -> Path:
    """O Flow salva como `<título>_<hash>.<ext>`: só aceita arquivo novo com o começo do título do quadro."""
    chave = _norm(rotulo.rstrip("…"))[:10]
    antes = {p.name for p in DOWN.iterdir()}
    t0 = time.time()
    acao("menu", titulo=titulo, item="Download", sub=opcao)
    while time.time() - t0 < 120:
        novos = [p for p in DOWN.iterdir() if p.name not in antes and p.is_file() and not p.name.endswith((".crdownload", ".tmp")) and _norm(p.name).startswith(chave)]
        if novos:
            f = max(novos, key=lambda p: p.stat().st_mtime)
            s1 = f.stat().st_size
            time.sleep(1)
            if f.stat().st_size == s1 and s1 > 0:
                destino = saida / ((nome or re.sub(r"[^\w.-]+", "_", f.stem)) + f.suffix)
                shutil.move(str(f), destino)
                return destino
        time.sleep(1)
    raise SystemExit("download não apareceu em 120 s")


def enviar(arquivo: Path, direitos_ok: bool) -> str:
    pasta = ENVIO / SESSAO
    pasta.mkdir(parents=True, exist_ok=True)
    shutil.copy2(arquivo, pasta / arquivo.name)
    acao("abrir_envio")
    run("upload", "[data-ab-upload]", f"C:\\Users\\drelu\\Downloads\\flow-envio\\{SESSAO}\\{arquivo.name}")
    r = acao("direitos", ok=direitos_ok)
    if r == "cancelado":
        raise SystemExit("envio cancelado: confirme o direito de uso com --direitos-ok (só para imagem nossa)")
    for _ in range(180):  # espera o quadro aparecer e terminar de subir (sem "NN%"); com a janela oculta leva ~1 min
        q = next((q for q in acao("estado")["quadros"] if q["titulo"] == arquivo.name), None)
        if q and q["pronto"]:
            return arquivo.name
        time.sleep(1)
    raise SystemExit("o arquivo enviado não terminou de subir em 180 s")


def custo(c: str) -> int:
    """Créditos mostrados no Flow; sem leitura, encerra antes de gerar (nunca libera por falta de dado)."""
    m = re.match(r"([\d,.]+)", c or "")
    if not m:
        raise SystemExit(f"custo do Flow ilegível ({c!r}): nada foi gerado")
    return int(m.group(1).replace(",", "").replace(".", ""))


def cmd_projeto(a):
    if a.alvo == "novo":
        run("open", BASE)
        time.sleep(4)
        u = acao("novo_projeto")
    else:
        run("open", a.alvo)
        time.sleep(4)
        u = url()
    u = u.split("?")[0].split("/edit/")[0]
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(u)
    print(u)


def cmd_fechar(a):
    m = re.search(r"→ \[(t\d+)\]", run("tab", "list"))
    if m:
        run("tab", "close", m.group(1))
    ESTADO.unlink(missing_ok=True)
    print("aba da sessão fechada" if m else "sessão sem aba")


def cmd_creditos(a):
    if "flow.google.com" not in url():
        run("open", BASE)
        time.sleep(4)
    print(json.dumps(acao("creditos"), ensure_ascii=False))


def cmd_lista(a):
    garantir_projeto()
    for k, q in enumerate(acao("estado")["quadros"]):
        tipo = "vídeo" if q["video"] else "imagem" if q["imagem"] else "?"
        est = "falhou" if q["falhou"] else "" if q["pronto"] else f"{q['pct'] or 0}%"
        print(f"#{k:<3} {tipo:6} {est:6} {q['titulo']}")  # título inteiro: serve para --inicio/--ref


def cmd_enviar(a):
    garantir_projeto()
    for f in a.arquivos:
        print(enviar(Path(f), a.direitos_ok))


def cmd_baixar(a):
    garantir_projeto()
    qs = acao("estado")["quadros"]
    k = int(a.titulo[1:]) if re.fullmatch(r"#\d+", a.titulo) else next((i for i, x in enumerate(qs) if x["titulo"] == a.titulo), None)
    if k is None or k >= len(qs):
        raise SystemExit("quadro não encontrado")
    op = a.opcao or ("720p" if qs[k]["video"] else "Original size")
    print(baixar(f"#{k}", op, Path(a.saida), a.nome, qs[k]["titulo"]))


def gerar_e_baixar(a, opcao: str, timeout: int):
    preencher(prompt_de(a))
    antes = len(acao("estado")["quadros"])
    for k in range(20):  # o painel de configurações aberto desliga o botão; ele também demora um instante a habilitar
        if "false" in run("eval", "document.querySelector('[aria-label=\"Start generation\"]')?.disabled"):
            break
        if k == 0:
            run("press", "Escape")
        time.sleep(1)
    run("click", '[aria-label="Start generation"]')
    t0 = time.time()
    prontos = esperar(antes, a.n, timeout)
    print(f"pronto em {int(time.time() - t0)} s", flush=True)
    for i, q in enumerate(prontos):
        nome = f"{a.nome}-{i + 1}" if a.nome and len(prontos) > 1 else a.nome
        print(baixar(q["pos"], opcao, Path(a.saida), nome, q["titulo"]))
    if len(prontos) < a.n:
        raise SystemExit(f"{a.n - len(prontos)} de {a.n} gerações falharam")


def cmd_imagem(a):
    garantir_projeto()
    for r in a.ref or []:
        acao("menu", titulo=r, item="Add to prompt")
    c = acao("config_imagem", formato=a.formato, modelo=MODELOS_IMAGEM[a.modelo], res=a.res, n=a.n)["creditos"]
    print(f"custo: {c}", flush=True)
    if custo(c) > a.max_creditos:
        raise SystemExit(f"custo {c} acima de --max-creditos {a.max_creditos}")
    gerar_e_baixar(a, "Original size", 300)


def cmd_video(a):
    garantir_projeto()
    inicio = a.inicio
    if a.inicio_arquivo:
        inicio = enviar(Path(a.inicio_arquivo), a.direitos_ok)
    if inicio:
        acao("menu", titulo=inicio, item="Animate")
    c = acao("config_video", entrada="Frames" if inicio else a.entrada, formato=a.formato, modelo=MODELOS_VIDEO[a.modelo],
             res=a.res, segundos=a.segundos, n=a.n)["creditos"]
    print(f"custo: {c} ({a.modelo}, {a.segundos} s, {a.res}, x{a.n})", flush=True)
    if custo(c) > a.max_creditos:
        raise SystemExit(f"custo {c} acima de --max-creditos {a.max_creditos}: peça OK ao André")
    gerar_e_baixar(a, "720p", 900)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("projeto", help="novo | <url do projeto>")
    x.add_argument("alvo")
    x.set_defaults(f=cmd_projeto)
    s.add_parser("creditos").set_defaults(f=cmd_creditos)
    s.add_parser("fechar", help="fecha a aba da sessão (ao terminar uma sessão própria)").set_defaults(f=cmd_fechar)
    s.add_parser("lista").set_defaults(f=cmd_lista)
    x = s.add_parser("enviar")
    x.add_argument("arquivos", nargs="+")
    x.add_argument("--direitos-ok", action="store_true", help="confirma 'Rights to use this image' (só imagem nossa)")
    x.set_defaults(f=cmd_enviar)
    x = s.add_parser("baixar")
    x.add_argument("titulo", help="título do quadro ou posição (#0 = mais novo) de `lista`")
    x.add_argument("--saida", required=True)
    x.add_argument("--nome")
    x.add_argument("--opcao", help="ex.: '720p Original', 'Original size', '270p'")
    x.set_defaults(f=cmd_baixar)
    for nome, f in (("imagem", cmd_imagem), ("video", cmd_video)):
        x = s.add_parser(nome)
        g = x.add_mutually_exclusive_group(required=True)
        g.add_argument("-p", "--prompt")
        g.add_argument("--prompt-arquivo")
        x.add_argument("--saida", required=True)
        x.add_argument("--nome", help="nome base do arquivo baixado")
        x.add_argument("-n", type=int, default=1, choices=[1, 2, 3, 4])
        x.add_argument("--max-creditos", type=int, default=0, help="aborta se o custo mostrado passar disso (padrão 0)")
        x.add_argument("--direitos-ok", action="store_true")
        x.set_defaults(f=f)
        if nome == "imagem":
            x.add_argument("--formato", default="4:5")
            x.add_argument("--res", default="2k", choices=["1k", "2k"])
            x.add_argument("--modelo", default="nb3", choices=list(MODELOS_IMAGEM))
            x.add_argument("--ref", action="append", help="título de quadro do projeto usado como referência")
        else:
            x.add_argument("--formato", default="9:16", choices=["9:16", "16:9"])
            x.add_argument("--segundos", type=int, default=8)
            x.add_argument("--res", default="720p", choices=["720p", "360p"])
            x.add_argument("--modelo", default="omni", choices=list(MODELOS_VIDEO))
            x.add_argument("--entrada", default="Frames", choices=["Frames", "Ingredients"])
            x.add_argument("--inicio", help="título do quadro do projeto usado como quadro inicial")
            x.add_argument("--inicio-arquivo", help="imagem do disco usada como quadro inicial (envia antes)")
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
