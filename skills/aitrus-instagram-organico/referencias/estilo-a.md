# Referência Visual — Estilo A (Traço Minimalista Expressivo · `@aitrus.br`)

Usar este bloco base nos prompts de **Carrossel e quadro-chave (Nano Banana 3 no Flow; antes `GPT Image 2.6 Sunburst` / `Flare`)** e **Trial Reel (`Gemini Omni 1.2 Flash`)** para manter consistência de **traço e paleta** — **NUNCA** para clonar o mesmo personagem no mesmo balcão em todo episódio.

## O que É travado vs. o que DEVE variar

- **TRAVADO (identidade da conta):** traço cartunesco minimalista expressivo em nanquim **Noite `#0e1a2b`**, preenchimentos cirúrgicos em **Cobalto `#316ab8`** e **Gelo `#dce7f5`**, fundo limpo **Papel `#f6f8fa`** (ou cartuns pontuais em Noite `#0e1a2b`), tipografia `Archivo 800` + `DM Sans` composta em código.
- **OBRIGATÓRIO VARIAR ENTRE EPISÓDIOS (nunca repetir 2 vezes seguidas):**
  - **Elenco:** variar gênero, idade e papel — dona de farmácia mulher (ex.: coque ou cabelo curto/médio, óculos ou jaleco), farmacêutica, balconista jovem, dono mais velho de óculos/barba, motoboy de entrega, entregador da distribuidora, representante, contador, clientes reais diversos.
  - **Cenário e ângulo:** estoque/corredor de caixas, salinha/escritório dos fundos, copa com micro-ondas, geladeira de termolábeis, calçada/porta de aço da fachada, interior de carro/moto, mesa de almoço em família, balcão visto de outro ângulo (lateral, 3/4, close de objeto/tela/mão, vista de cima).
  - **Mecânica cômica:** alternar entre diálogo afiado, exagero visual, corte seco entre 2 cenas/planos, close revelador (mostrar o absurdo na tela em vez de explicar por texto no topo), contraste antes/depois, humor físico rápido e humor seco. **Nunca** repetir *"boneco parado atrás do balcão + legenda explicando + olhar morto"* em episódios seguidos.

## Referências visuais de TRAÇO (`assets/`)
- `assets/ref-estilo-a-balcao.png` e `assets/ref-estilo-a-close.png` servem como referência de **estilo de traço e paleta** — **não** como molde de composição ou protagonista único.
- **Regra anti-clonagem para vídeo (`Gemini Omni 1.2 Flash`):** quando a cena usa **outro personagem ou outro cenário**, gerar primeiro **1 frame-chave (`9:16` ou `1:1`) no Flow (Nano Banana 3; antes `GPT Image 2.6 Sunburst`)** com o novo personagem/cenário (usando `assets/` só para copiar o traço) e passar **esse novo frame-chave** como referência principal no `spec.json` (`refs`). Assim o Omni mantém o traço Estilo A sem puxar de volta o rapaz de topete atrás do balcão.

## Bloco de estilo para imagens (Nano Banana 3 no Flow, 2K, `1:1` ou `9:16`)
```text
Charming minimalist indie webcomic illustration in the exact deadpan expressive style of Work Chronicles and Poorly Drawn Lines. Simple rounded cartoon characters with clean dot eyes and super expressive eyebrows, hand-drawn slightly organic dark navy ink linework (#0e1a2b), flat minimal color fills using ONLY cobalt blue (#316ab8) and soft pale ice blue (#dce7f5) on a completely uniform flat off-white paper background (#f6f8fa). Generous clean negative space around the scene, zero corporate brochure polish, instantly legible on a small phone screen. SINGLE UNBROKEN SCENE (no borders, no split panels, no frames). STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO SPEECH BUBBLES, NO LOGOS, NO READABLE SIGNS anywhere.
```

## Exemplos de variação de elenco (alternar sempre)
- **Dona de farmácia (mulher):** `minimalist cartoon female pharmacy owner (messy bun or shoulder-length dark navy hair, expressive eyebrows, dark navy blouse or white pharmacy coat)`
- **Farmacêutico(a) / Balconista:** variar gênero, cabelo, óculos, jaleco aberto ou polo `#0e1a2b`.
- **Dono mais velho:** `minimalist cartoon older pharmacy owner (round glasses, slight beard/mustache, tired expressive eyebrows, dark navy polo)`
- **Motoboy / Entregador / Estoque:** capacete cobalto, prancheta, carrinho de caixas, corredor de prateleiras.
- **Cenas de objeto / close / still-life:** `STRICTLY NO PEOPLE` ou `CLOSE-UP OF HANDS HOLDING ...` — ótimo para cortes cômicos de 2–3 s que mostram a piada visualmente em vez de narrar em texto.

## Regras para vídeos (`Gemini Omni 1.2 Flash`, `9:16`, `8–15s`)
- **Duração = a da piada:** de 8 a 15 s, terminando 1 a 2 s depois da virada, com meta de 65% ou mais assistida (régua e evidência no `SKILL.md`). Trecho de mais de 1,5 s sem ação, fala ou virada vira corte.
- **Piada primeiro, técnica depois:** nunca capar uma fala ou virada cômica só para evitar um corte. Se a piada pede **2 cenas distintas ou um close revelador**, montar com **2 clipes curtos (ex.: 6s + 5s) ou frame-chave + corte seco no FFmpeg** em vez de forçar o tempo num plano travado.
- Pedir explicitamente `STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO SUBTITLES, NO LOGOS anywhere inside the animation` e respiro limpo no topo para eventuais legendas em `Archivo 800` (zona segura `y=210..385`).
- Áudio: efeitos sonoros secos e/ou falas naturais em pt-BR (`authentic Brazilian Portuguese`), sem música de elevador, sem narração explicativa matando a graça visual.
