// Ajudantes de gravação (init-script do `demo abrir`, em todo documento):
//   __demo.marcar(id, tipo, arg)  põe data-demo=<id> no alvo visível e devolve {id, t, caixa};
//                                tipo: botao (início do nome acessível ou do texto), texto (texto
//                                exato ou /regex/), css (primeiro visível);
//   __demo.t0()                  zera o relógio da tomada (chamado logo depois de `record start`);
//   __demo.caixas()              caixas de todos os alvos marcados visíveis, para a câmera.
// Caixas em px CSS da viewport (1440×900); `t` em segundos desde o t0.
// Também esconde toasts (Sonner), que cobrem a tela na gravação.
(() => {
  if (window.__demo) return;
  const CSS = 'section[aria-label^="Notifications"],[data-sonner-toaster]{display:none!important}';
  const estilo = () => {
    const s = document.createElement('style');
    s.textContent = CSS;
    document.head.appendChild(s);
  };
  if (document.head) estilo();
  else document.addEventListener('DOMContentLoaded', estilo, { once: true });

  let t0 = performance.now();
  const agora = () => +((performance.now() - t0) / 1000).toFixed(2);
  const visivel = (el) => {
    if (!el) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden';
  };
  const CLICAVEIS =
    'button,a,[role=button],[role=menuitem],[role=menuitemcheckbox],[role=menuitemradio],[role=option],[role=tab],[role=checkbox],[role=combobox]';
  const achar = (tipo, arg) => {
    if (tipo === 'css') return [...document.querySelectorAll(arg)].find(visivel);
    if (tipo === 'botao')
      return [...document.querySelectorAll(CLICAVEIS)].find(
        (b) => visivel(b) && (b.getAttribute('aria-label') || b.innerText || '').trim().startsWith(arg),
      );
    if (tipo === 'texto') {
      const rx = arg.startsWith('/') ? new RegExp(arg.slice(1, arg.lastIndexOf('/')), arg.slice(arg.lastIndexOf('/') + 1)) : null;
      const it = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = it.nextNode(); n; n = it.nextNode()) {
        const v = n.nodeValue.trim();
        if ((rx ? rx.test(v) : v === arg) && visivel(n.parentElement)) return n.parentElement;
      }
      return undefined;
    }
    throw new Error(`tipo de alvo desconhecido: ${tipo} (use botao, texto ou css)`);
  };
  const caixa = (el) => {
    const r = el.getBoundingClientRect();
    return [r.x, r.y, r.width, r.height].map(Math.round);
  };
  window.__demo = {
    t0: () => {
      t0 = performance.now();
      return 0;
    },
    marcar: (id, tipo, arg) => {
      document.querySelectorAll(`[data-demo="${id}"]`).forEach((e) => e.removeAttribute('data-demo'));
      const el = achar(tipo, arg);
      if (!el) throw new Error(`alvo não encontrado: ${id} (${tipo} ${arg})`);
      el.setAttribute('data-demo', id);
      return { id, t: agora(), caixa: caixa(el) };
    },
    existe: (id) => visivel(document.querySelector(`[data-demo="${id}"]`)),
    caixas: () =>
      [...document.querySelectorAll('[data-demo]')].filter(visivel).map((el) => ({ id: el.dataset.demo, t: agora(), caixa: caixa(el) })),
  };
})();
