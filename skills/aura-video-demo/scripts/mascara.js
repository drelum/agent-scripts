// Máscara de identificação das telas do Aura em demonstrações (vídeo e screenshot).
// Init-script do `demo abrir` (roda em todo documento, antes da página) e também avulsa:
//   agent-browser eval "$(cat <skill-dir>/scripts/mascara.js)"
// Retorna {trocas, restos}; `restos` precisa ser [] antes de gravar ou capturar.
//
// Substitui texto no DOM por valores fictícios estáveis (sem tarja): a tela continua legível. Cobre:
//   1. cadeias conhecidas (loja, grupo, usuário, representantes) em ALVOS e OUTRAS;
//   2. farmácias concorrentes: mapa automático da tabela do Radar (Farmácia A, B…) e
//      window.__MASCARA_EXTRA.pares para outras telas; nomes de redes que sobrarem viram `restos`;
//   3. qualquer CNPJ, formatado ou só dígitos, e telefones;
//   4. atributos visíveis (title, placeholder, aria-label, value de inputs).
// Laboratórios e marcas de produto ficam visíveis (decisão de 23/11/2026).
(() => {
  // Substituições explícitas: loja/grupo/usuário do ambiente Beta local. Acrescente novos pares
  // quando capturar em outro contexto; a ordem importa (cadeias mais longas primeiro).
  const ALVOS = [
    ['Drogarias Da Vovo', 'Farmácia Modelo'],
    ['DROGARIAS DA VOVO', 'FARMÁCIA MODELO'],
    ['Drogaria da Vovó', 'Farmácia Modelo'],
    ['andre@aitrus.com.br', 'gestor@farmaciamodelo.com.br'],
    ['Andre Monteiro', 'Gestor da Loja'],
    ['Rafael', 'Gestor da Loja'],
    // representantes comerciais cadastrados no ambiente de testes (pessoas): nomes fictícios
    ['André Luís', 'Rep. Silva'],
    ['Cavalcante', 'Rep. Souza'],
    ['Roni Opella', 'Rep. Lima'],
    ['Lincoln', 'Rep. Costa'],
  ];
  // variações da loja de testes que não batem por cadeia exata (singular, maiúsculas, acento)
  const LOJA_REGEX = /drogarias?\s+da\s+vov[oó]/gi;
  const GRUPO_REGEX = /genivaldo\s+oliveira(?:\s*\(sabara\s+mg\))?/gi;
  // Outras redes usadas em demonstrações (Itufarma: caso real de EAN irmão, BETA-158).
  const OUTRAS = [
    [/itufarma\s+drogaria\s+ltda/gi, 'Farmácia Modelo Ltda'],
    [/itufarma/gi, 'Farmácia Modelo'],
    [/grupo\s+sereia/gi, 'Grupo Modelo'],
    [/retail\s+jedi/gi, 'Rede Modelo'],
  ];
  // Máscara extra por gravação (demonstração de rede): window.__MASCARA_EXTRA = { pares: [[de, para]],
  // notas: true }, injetado pelo gravador a partir de `mascara_extra` do roteiro. `pares` vira uma
  // única expressão (listas de milhares de lojas e grupos); `notas` troca número de nota isolado
  // (célula só com 5–9 dígitos) por "000000".
  let EXTRA = window.__MASCARA_EXTRA || { pares: [] };
  const escapar = (t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  let EXTRA_MAPA = new Map();
  let EXTRA_RX = null;
  const montarExtra = () => {
    EXTRA_RX = EXTRA_MAPA.size
      ? new RegExp(
          `(?<![\\p{L}\\d])(?:${[...EXTRA_MAPA.keys()].sort((a, b) => b.length - a.length).map(escapar).join('|')})(?![\\p{L}\\d])`,
          'giu',
        )
      : null;
  };
  const carregarExtra = (cfg) => {
    EXTRA = cfg || { pares: [] };
    EXTRA_MAPA = new Map((EXTRA.pares || []).map(([de, para]) => [String(de).toLowerCase(), para]));
    montarExtra();
  };
  carregarExtra(EXTRA);
  // Radar da Região: uma coluna por concorrente depois de "Você no iFood" e "Sua filial" (outra loja da mesma raiz de CNPJ; antes "Sua rede"). O nome
  // completo ("Nome · 0,2 km") vem do aria-label das células; com a distância, duas lojas da mesma
  // rede ganham letras diferentes. Lido uma vez, quando cabeçalho e células já existem.
  let concorrentesLidos = false;
  const concorrentes = () => {
    if (concorrentesLidos) return;
    const heads = [...document.querySelectorAll('thead th')].map((t) => t.innerText.replace(/\s+/g, ' ').trim());
    // As colunas próprias vêm logo depois da coluna "Você": "Você no iFood" (só com anúncio próprio), "Sua loja física"
    // (comparando pelo iFood) e "Sua filial · …"; o resto são concorrentes. Loja sem iFood não tem "Você no iFood".
    const voce = heads.findIndex((h) => /^você(\s|$)/i.test(h) && !/^você no ifood$/i.test(h));
    if (voce < 0 || !document.querySelector('tbody tr button[aria-label]')) return;
    const full = {};
    document.querySelectorAll('tbody tr').forEach((tr) =>
      [...tr.children].forEach((td, j) => {
        const s = td.querySelector('button[aria-label]')?.getAttribute('aria-label') || '';
        // Com preço ("… · 0,2 km: R$ 9,90") ou bloqueada ("… · 0,2 km: preço bloqueado. …"): o nome vem antes do ":".
        if (/ k?m: /.test(s)) full[j] ??= s.split(': ')[0];
      }));
    const add = (de, para) => de && de.length > 2 && !/^Farmácia [A-Z]\b/.test(de) && !EXTRA_MAPA.has(de.toLowerCase()) && EXTRA_MAPA.set(de.toLowerCase(), para);
    let n = 0;
    for (let j = voce + 1; j < heads.length; j++) {
      if (!heads[j] || heads[j] === 'Você no iFood' || heads[j] === 'Sua loja física') continue;
      if (/^Sua filial\b/.test(heads[j])) { add(heads[j], 'Sua filial'); continue; }
      const tag = 'Farmácia ' + String.fromCharCode(65 + n++);
      const [nome, dist] = (full[j] || '').split(' · ');
      const curto = heads[j].split(/ [-–·] /)[0].trim();
      if (dist) { add(`${curto} · ${dist}`, `${tag} · ${dist}`); add(`${nome} · ${dist}`, `${tag} · ${dist}`); }
      add(nome, tag);
      add(heads[j], tag);
      add(curto, tag);
    }
    concorrentesLidos = true;
    montarExtra();
  };
  // Redes de farmácia que não podem sobrar na tela (detecção; a troca vem do mapa acima ou de pares).
  const REDES = /\b(?:Raia|Drogasil|Pague Menos|Panvel|Pacheco|Ultrafarma|Nissei|Extrafarma|Venancio|Bigfort|Multidrogas|Mercadão|Infarma|Drogal|Atacadão|Carrefour|(?:Drogaria|Drogarias|Farmácia|Farmacia) +(?!Modelo\b|Distância\b|[A-Z]\b)\p{Lu}[\p{L}]+)/gu;
  const NOTA = /^\s*\d{5,9}\s*$/;
  // Iniciais do avatar do usuário de testes ("AM"), que não batem por cadeia dentro de texto maior.
  const INICIAIS = new Map([['AM', 'GL']]);
  const caixa = (original, troca) => (original === original.toUpperCase() ? troca.toUpperCase() : troca);
  const lojaMascara = (m) => (m === m.toUpperCase() ? 'FARMÁCIA MODELO' : 'Farmácia Modelo');
  const grupoMascara = (m) => (m === m.toUpperCase() ? 'GRUPO MODELO' : 'Grupo Modelo');
  const CNPJ_FORMATADO = /\b\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}\b/g;
  const CNPJ_DIGITOS = /\b\d{14}\b/g;
  const CNPJ_MASCARA = '00.000.000/0001-00';
  // telefones de representantes e usuários: (31) 98430-8595, 31 3333-4444
  const TELEFONE = /\(?\b\d{2}\)?\s?9?\d{4}-\d{4}\b/g;
  const TELEFONE_MASCARA = '(00) 00000-0000';

  let trocas = 0;
  const aplicar = (texto) => {
    let novo = texto;
    if (EXTRA_RX) {
      novo = novo.replace(EXTRA_RX, (m) => {
        const rep = EXTRA_MAPA.get(m.toLowerCase());
        return rep !== undefined ? caixa(m, rep) : m;
      });
    }
    if (EXTRA.notas && NOTA.test(novo)) novo = novo.replace(/\d{5,9}/, '000000');
    for (const [de, para] of ALVOS) novo = novo.split(de).join(para);
    novo = novo.replace(LOJA_REGEX, lojaMascara);
    novo = novo.replace(GRUPO_REGEX, grupoMascara);
    for (const [rx, troca] of OUTRAS) novo = novo.replace(rx, (m) => caixa(m, troca));
    if (INICIAIS.has(novo.trim())) novo = INICIAIS.get(novo.trim());
    novo = novo.replace(TELEFONE, (m) => (m === TELEFONE_MASCARA ? m : TELEFONE_MASCARA));
    novo = novo.replace(CNPJ_FORMATADO, CNPJ_MASCARA).replace(CNPJ_DIGITOS, CNPJ_MASCARA.replace(/\D/g, ''));
    if (novo !== texto) trocas += 1;
    return novo;
  };

  // Inputs controlados podem receber `.value = ...` sem mutação observável. Interceptar o setter
  // evita que um valor sensível chegue sequer a um quadro pintado antes do próximo polling.
  if (!window.__mascaraValueSetters) {
    for (const Tipo of [HTMLInputElement, HTMLTextAreaElement]) {
      const descriptor = Object.getOwnPropertyDescriptor(Tipo.prototype, 'value');
      if (!descriptor?.get || !descriptor?.set || !descriptor.configurable) continue;
      Object.defineProperty(Tipo.prototype, 'value', {
        ...descriptor,
        set(valor) {
          descriptor.set.call(this, typeof valor === 'string' ? aplicar(valor) : valor);
        },
      });
    }
    window.__mascaraValueSetters = true;
  }

  // Rótulo "Grupo" seguido do nome mascarado viraria "Grupo Grupo Modelo": o nome vira só "Modelo".
  const GRUPO_MASCARA = /^\s*(grupo modelo)\s*$/i;
  const textoAnterior = (no) => {
    for (let atual = no; atual && atual !== document.body; atual = atual.parentNode) {
      let irmao = atual.previousSibling;
      while (irmao && !irmao.textContent.trim()) irmao = irmao.previousSibling;
      if (irmao) return irmao.textContent;
    }
    return '';
  };
  const ajustarRotuloGrupo = (no) => {
    if (!GRUPO_MASCARA.test(no.nodeValue || '')) return;
    if (!/\bgrupo\s*:?\s*$/i.test(textoAnterior(no))) return;
    no.nodeValue = no.nodeValue.replace(/grupo modelo/i, (m) => (m === m.toUpperCase() ? 'MODELO' : 'Modelo'));
  };

  // 1. Nós de texto (inclui shadow roots abertos).
  const raizes = [document];
  const percorrer = (raiz) => {
    const walker = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT);
    const nos = [];
    while (walker.nextNode()) nos.push(walker.currentNode);
    for (const no of nos) {
      if (no.parentElement && ['SCRIPT', 'STYLE'].includes(no.parentElement.tagName)) continue;
      no.nodeValue = aplicar(no.nodeValue);
      ajustarRotuloGrupo(no);
    }
    for (const el of raiz.querySelectorAll('*')) if (el.shadowRoot) raizes.push(el.shadowRoot);
  };
  concorrentes();
  while (raizes.length) percorrer(raizes.shift());

  const mascararElemento = (el) => {
    if (!(el instanceof Element)) return;
    for (const attr of ['title', 'placeholder', 'aria-label']) {
      const v = el.getAttribute(attr);
      const novo = v ? aplicar(v) : v;
      if (v && novo !== v) el.setAttribute(attr, novo);
    }
    if ('value' in el && typeof el.value === 'string' && el.value) {
      const novo = aplicar(el.value);
      if (novo !== el.value) el.value = novo;
      const atributo = el.getAttribute('value');
      const novoAtributo = atributo ? aplicar(atributo) : atributo;
      if (atributo && novoAtributo !== atributo) el.setAttribute('value', novoAtributo);
    }
  };

  const mascararElementos = (raiz) => {
    if (raiz instanceof Element) mascararElemento(raiz);
    for (const el of raiz.querySelectorAll('[title],[placeholder],[aria-label],input,textarea')) {
      mascararElemento(el);
    }
  };

  // 2. Atributos visíveis e valores de inputs.
  mascararElementos(document);

  // 2b. Observador: conteúdo renderizado depois (painéis, menus, rotas SPA) também é mascarado.
  //     Ligado uma vez por página; idempotente porque a substituição não altera texto já mascarado.
  if (!window.__mascaraObservador) {
    const mascararNo = (no) => {
      if (no.nodeType === Node.TEXT_NODE) {
        if (!no.parentElement || ['SCRIPT', 'STYLE'].includes(no.parentElement.tagName)) return;
        const novo = aplicar(no.nodeValue);
        if (novo !== no.nodeValue) no.nodeValue = novo;
        ajustarRotuloGrupo(no);
        return;
      }
      if (no.nodeType !== Node.ELEMENT_NODE) return;
      mascararElemento(no);
      const w = document.createTreeWalker(no, NodeFilter.SHOW_TEXT);
      const nos = [];
      while (w.nextNode()) nos.push(w.currentNode);
      nos.forEach(mascararNo);
      mascararElementos(no);
    };
    window.__mascaraObservador = new MutationObserver((mutacoes) => {
      if (!concorrentesLidos) {
        concorrentes();
        if (concorrentesLidos) window.__mascaraAplicar();
      }
      for (const m of mutacoes) {
        if (m.type === 'characterData') mascararNo(m.target);
        if (m.type === 'attributes') mascararElemento(m.target);
        for (const n of m.addedNodes) mascararNo(n);
      }
    });
    window.__mascaraObservador.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true,
      attributes: true,
      attributeFilter: ['title', 'placeholder', 'aria-label', 'value'],
    });
    // React e outros frameworks podem trocar a propriedade `value` sem mutar o atributo.
    window.__mascaraIntervalo = window.setInterval(() => mascararElementos(document), 100);
  }

  const verificar = () => {
    const partes = [document.body.innerText];
    const nosTexto = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const no = walker.currentNode;
      if (no.parentElement && ['SCRIPT', 'STYLE'].includes(no.parentElement.tagName)) continue;
      if (no.nodeValue) nosTexto.push(no.nodeValue);
    }
    for (const el of document.querySelectorAll('[title],[placeholder],[aria-label],input,textarea')) {
      for (const attr of ['title', 'placeholder', 'aria-label', 'value']) {
        const v = el.getAttribute(attr);
        if (v) {
          partes.push(v);
          nosTexto.push(v);
        }
      }
      if ('value' in el && typeof el.value === 'string' && el.value) {
        partes.push(el.value);
        nosTexto.push(el.value);
      }
    }
    const texto = partes.join('\n');
    const textoNos = nosTexto.join('\n');
    const restos = [];
    for (const [de] of ALVOS) if (texto.includes(de)) restos.push(de);
    if (EXTRA_RX) {
      EXTRA_RX.lastIndex = 0;
      const sobras = [...textoNos.matchAll(EXTRA_RX)].map((m) => m[0]);
      if (sobras.length) restos.push(`máscara extra: ${[...new Set(sobras)].slice(0, 5).join(', ')}`);
      EXTRA_RX.lastIndex = 0;
    }
    const redes = [...texto.matchAll(REDES)].map((m) => m[0]);
    if (redes.length) restos.push(`farmácia: ${[...new Set(redes)].slice(0, 5).join(', ')}`);
    if (LOJA_REGEX.test(texto)) restos.push('loja (variação)');
    LOJA_REGEX.lastIndex = 0;
    if (GRUPO_REGEX.test(texto)) restos.push('grupo (variação)');
    GRUPO_REGEX.lastIndex = 0;
    for (const [rx] of OUTRAS) {
      if (rx.test(texto)) restos.push('outra rede (variação)');
      rx.lastIndex = 0;
    }
    const cnpjs = [...texto.matchAll(CNPJ_FORMATADO), ...texto.matchAll(CNPJ_DIGITOS)]
      .map((m) => m[0])
      .filter((c) => c !== CNPJ_MASCARA && c !== CNPJ_MASCARA.replace(/\D/g, ''));
    const telefones = [...texto.matchAll(TELEFONE)].map((m) => m[0]).filter((t) => t !== TELEFONE_MASCARA);
    if (telefones.length) restos.push('telefone');
    if (cnpjs.length) restos.push(`CNPJ: ${[...new Set(cnpjs)].join(', ')}`);
    return JSON.stringify({ trocas, restos });
  };
  window.__mascaraAplicar = () => {
    concorrentes();
    raizes.push(document);
    while (raizes.length) percorrer(raizes.shift());
    mascararElementos(document);
  };
  window.__mascaraConfigurar = (cfg) => {
    window.__MASCARA_EXTRA = cfg || { pares: [] };
    concorrentesLidos = false;
    carregarExtra(window.__MASCARA_EXTRA);
    window.__mascaraAplicar();
  };
  window.__mascaraVerificar = verificar;
  return verificar();
})();
