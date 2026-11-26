# Aprendizados de gravação

Ler antes de gravar e quando algo falhar. Acrescentar o que custar tempo.

## Navegador
- Chrome do Windows oculto não repinta (`visibilityState hidden`): o vídeo congela ou perde o pipe.
  Gravar só no Chrome do WSL (WSLg) visível.
- `set viewport 1440 900 2` emula a escala: o `record` cai para screenshots e cliques do Radix
  erram. A escala real vem de `--force-device-scale-factor=2`; janela 1440×1043 → viewport 900
  (o `abrir` corrige a altura sozinho se o WSLg mudar a barra).
- Tours driver.js (`body.driver-active`) aparecem com atraso, um por tela, e cobrem a página com um
  `<path>`: o clique falha com "covered by <path>". O Escape fecha; `fechar_guias` cuida disso. Em
  perfis novos, telas como *Mix de Produtos* disparam **tours encadeados** (`1 de 9` e depois `1 de 6`):
  pré-visitar a rota e dispensar até 3–4 ciclos quietos evita que o segundo tour abra na gravação.
- Inspecionar `innerText` + `aria-label` antes de gravar: botões da toolbar podem mostrar só o valor
  atual (`Medicamentos`), mas mantêm prefixo estável no `aria-label` (`Corredor: Medicamentos`, `Preço: todos`).
- Em ambientes de teste (`radar-ifood`), o atalho de dev no rodapé da sidebar (`Lançamento do Radar (test...)`)
  aparece em planos abertos (`zoom 1.0`). Observar no enquadramento antes de publicar.
- Um perfil do Chrome por sessão (`~/.agent-browser/profiles/aura-demo-<sessão>`), copiado na 1ª vez do
  perfil base `aura-demo` (que lembra os guias já fechados). O Chrome trava o perfil por processo: com um
  perfil só, uma sessão aberta em outro vídeo impedia a próxima de abrir ("Chrome exited early", 23/11/2026).
- Mensagem de erro nunca leva o token: o `demo` troca `token=…` antes de imprimir (a URL do login vazou num
  erro do `abrir` em 23/11/2026).
- Screenshot logo depois de `open` pega o esqueleto da tabela: esperar rede parada e esqueletos
  sumirem (o `shot` faz isso).
- Sessão com nome truncado vira outra sessão (outro Chrome): usar sempre o nome que o `abrir`
  imprime.
- Uma gravação por vez e nada pesado rodando (outro navegador, ffmpeg, build): o codificador atrasa
  e a tomada perde quadros.

- O Chrome do WSLg sobe sem GPU e sem WebGL: o mapa do Radar (maplibre) mostrava "Não foi possível abrir o
  mapa". O `abrir` passa `--use-angle=swiftshader --enable-unsafe-swiftshader` (WebGL por software, 23/11/2026).
- Telas com guia de primeiro acesso (Mix: "Boas-vindas à Aitrus!") e spotlight de item novo do menu: fechar
  com `clicar_se botao "Agora não"` e `clicar_se botao "Entendi"` antes de gravar.

## Dados e máscara
- Dados reais mudam de um dia para o outro (o filtro do Radar foi de 90 para 89 produtos). Conferir
  cada número falado na folha de contato antes de entregar; mudança volta ao Neon.
- A máscara troca todo CNPJ pelo mesmo zerado: lojas diferentes ficam iguais na tela.
- No Radar, o mapa de concorrentes sai do cabeçalho da tabela + aria-label das células (nome com
  distância): duas lojas da mesma rede ganham letras diferentes. Outras telas com nomes de farmácia:
  a máscara acusa em `restos` e o nome entra em `mascara.pares`.
- Preços vêm com espaço não separável: esperar pelo número, não por "R$ 0,58".
- Telas repetem controles ocultos; `marcar` escolhe o visível.
- A interface muda de texto sem aviso: marcar por trecho estável (`botao "Preço:"`).

## Roteiro e voz
- Valores em reais falados ficam longos; frações soltas ("7 de 12") soam como dinheiro. Pedir ao
  Neon a unidade logo depois ("7 de 12 farmácias") e relações em vez de valores.
- Números por extenso mudam a duração ("oitenta e nove" custa 1 s a mais que "noventa").
- Whisper troca "cinco quilômetros" por "5 km" e "Olha" por "Olhe": diferença de escuta, não de
  fala. Ouvir o trecho isolado antes de levar ao Neon.
- **Pronúncia de "aitrus" na ElevenLabs v4:** `aitrus` tudo minúsculo faz a Betina ler como "Êtrus", e hífen (`ái-trus`) joga a tônica para o final ("ai-TRÚS"). O que funciona 100% (igual ao Radar e à Home) é **`Aitrus` com A maiúsculo, sem acento e sem hífen** em `texto_tts()` (só no envio ao TTS, mantendo `aitrus` minúsculo no roteiro e nas legendas). **Sempre ouvir o WAV gerado via `read_file`** em vez de confiar só na grafia do Whisper.

## F08 e montagem
- A ElevenLabs entrega a voz ~9 LU abaixo da Harper: ganho fixo reprovou a loudness (−24 LUFS). O
  `montar` mede a faixa de voz e a leva a −15,5 LUFS.
- Trocar de voz refaz todas as falas e a F08 (a voz entra no cache e na assinatura).
- O `heygen/heygen-avatar-6-turbo` deriva a duração do áudio (não mandar `duration`), cobra preço estritamente linear (`US$ 0,05/s` em 1080p, sem taxa fixa por chamada) e não suporta `first_frame`/`last_frame` nem `seed`. Por isso, **não** dá para remendar 1 palavra no meio de um plano contínuo da F08 sem pulo visual; em compensação, gerar e cachear **cada trecho `f08` separadamente** (`f08-{id}-{hash}.mp4`) custa o mesmo na 1ª marca, evita pulos (pois há corte de tela/ilustração entre eles) e permite reaproveitar 85–95% do vídeo ao gerar `--marca otimiza`.
- **Variação Aitrus × Otimiza:** em `--marca otimiza`, a versão sai sem vinheta de abertura, sem fecho, sem logo sonoro e sem logo da Aitrus (em cartela e ilustrações), mantendo exatamente a mesma F08 e voz Betina, com **Otimiza no masculino** (*no Otimiza*, *do Otimiza*, *pelo Otimiza*). Concentrar menções à marca em trechos `tela` (off-camera) ou no CTA curto reduz drasticamente o custo de HeyGen na adaptação.
- zoompan: em x/y usar a curva de zoom explícita, não a variável `zoom`.
- **Fonte variável `DMSans-variavel.ttf`:** o 1º eixo é *Optical Size* (`opsz`), não *Weight* (`wght`).
  Passar `[peso, ...]` por posição renderiza tudo em peso 400. Selecionar sempre os eixos pelo nome
  (`b"Weight"` / `b"Optical"`).
- **Conferir sempre o frame 0 (`0.00 s`):** folhas de contato em 1–4 fps pulam o frame 0 (33 ms), mas
  o player do Windows usa exatamente o frame 0 como capa. O `demo conferir` já inclui `0.0` na folha.
- **OpenRouter `in_flight_budget_exhausted` (HTTP 402):** disparar vários vídeos longos de HeyGen ao
  mesmo tempo esgota o orçamento em voo. O `demo f08` já faz retry com espera de 30 s.
- **Pillow e transparência (ilustrações estilizadas):** `ImageDraw.Draw(im, "RGBA")` só faz alpha
  blending real quando `im` está em modo `RGB`; em `RGBA` ele substitui o canal alfa (deixando sombras
  e anéis opacos). Ver `referencias/ilustracoes-estilizadas.md`.

## Enquadramento, ação em tela e QA (`demo avaliar`)
- **Tabelas largas (`1440×900`, menu recolhido):** manter `zoom` entre `1.00` e `1.08` com `cx` próximo de `720`. Zoom `1.24–1.32` corta a coluna `Produto` (e checkboxes) à esquerda e `Total` ou borda de menus à direita. Reservar `zoom: 1.12–1.18` apenas para modais centralizados.
- **Toda ação narrada precisa acontecer na gravação:** nunca deixar o cursor só pairando sobre um botão ou começar a tomada com o modal já preenchido/aberto quando a voz descreve a abertura, colagem ou troca. Usar `app.simulacoes` para simular respostas `POST`/`PATCH` com segurança (ex.: `Adicionar ao carrinho`) sem gravar nada em produção.
- **Radix Popover/Dropdown e cliques em tabela:** `element.click()` em JS muitas vezes não abre Radix `DropdownMenu`/`Popover` — usar `click @marcador` (mouse real) e sempre conferir o índice da coluna (`td[0]`=Produto, `td[1]`=Preço distribuidor, etc.) no DOM vivo antes de gravar.
- **Gate obrigatório antes de gerar F08:** rodar `demo checar-audio` (`ÁUDIOS OK`, garantindo loudness uniforme por trecho `±2.5 LU`, margens de silêncio e `.words.json` sincronizado por SHA-256) e `demo avaliar --rascunho` (`gemini-4-argon-medium`, assistindo ao MP4 completo com áudio e vídeo em busca de P0/P1). Só chamar `demo f08` com **APROVADO**.
