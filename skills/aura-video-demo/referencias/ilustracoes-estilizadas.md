# Ilustrações estilizadas de produto (vídeos de lançamento e benefício)

*read_when: criar vídeo de lançamento, anúncio, WhatsApp ou explicação conceitual em que a tela real do sistema é densa demais para ler em poucos segundos.*

## Quando usar tela real vs. ilustração estilizada

- **Tela real (`demo capturar`):** vídeos de **como usar, passo a passo, operação ou regras de acesso/uso** na interface real — nunca estilizar quando o objetivo é mostrar a tela real funcionando.
- **Ilustrações estilizadas:** vídeos de **lançamento, benefício, anúncio, WhatsApp ou explicação conceitual**, onde a interface real tem informação densa demais para leitura rápida em tela pequena.

## Padrão visual obrigatório (manual de marca `aitrus/marca`)

1. **Paleta 100% de `tokens.json` — nunca inventar hexadecimais ou cores genéricas (Tailwind):**
   - **Base:** fundo `papel` (`#f5f7fa`), cartões `branco` (`#ffffff`), borda `linha` (`#e2e6ec`, `1 px`, raio `14 px`), controles raio `10 px`.
   - **Marca e destaque:** `azul` (`#316ab8`), `azul-hover` (`#285893`), `azul-claro` (`#dce8f7`), `nevoa` (`#f0f5fc`), `noite` (`#0e1a2b`, ótimo para destacar o cartão da própria loja), `grafite` (`#22313f`), `grafite-2` (`#4a5766`), `grafite-3` (`#66717e`).
   - **Semânticas em pares suaves WCAG (evitar blocos sólidos saturados):**
     - `positivo`: texto `#0e7a52` em fundo `positivo-claro` `#e3f3ec`
     - `alerta`: texto `#b42318` em fundo `alerta-claro` `#fbe9e7`
     - `atencao`: texto `#9a5b00` em fundo `atencao-claro` `#fbf0dc`
2. **Tamanhos mínimos de vídeo (`modelos/video-quadros.html`, escala `×0,75` em `1440×900`):**
   - Título (`Archivo 800`): **≥ 48 px** (`64 px` em 1080p)
   - Texto principal (`DM Sans`): **≥ 30 px** (`40 px` em 1080p)
   - Rótulos e fontes de dado (`DM Sans`): **≥ 21 px** (`28 px` em 1080p)
   - Legenda falada (`DM Sans 700`): **33 px** (`44 px` em 1080p)
3. **Eixos da fonte variável `DMSans-variavel.ttf` (CRÍTICO):**
   - O 1º eixo da `DM Sans` é **Optical Size (`opsz`)**, não **Weight (`wght`)**. Passar `[peso, ...]` por posição renderiza tudo em peso 400!
   - Sempre selecionar cada eixo **pelo nome** (`b"Weight"` e `b"Optical"`):
     ```python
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
     ```
4. **Estética editorial (`modelos/apresentacao.html`):**
   - Tabelas dentro de um único cartão branco limpo, cabeçalho com borda inferior `2 px` em `grafite` (`#22313f`) e linhas separadas por `1 px` em `linha` (`#e2e6ec`).
   - Divisórias numeradas `01`, `02`, `03` em `Archivo 800` `azul` (`#316ab8`).
   - Logo `aitrus-pequeno-cor` discreto no canto superior direito (em `--marca otimiza`, **remover o logo da Aitrus** — deixar o canto limpo — e trocar o rodapé `"… · aitrus"` por `"… · Otimiza"`).
   - **Órbita uma vez por peça:** o arco decorativo já está na abertura e no fecho em noite — não repetir nas cenas intermediárias.
   - Nota discreta **`Dados ilustrativos`** no rodapé (fora da faixa da legenda).
   - **Parametrização `aitrus` × `otimiza`:** scripts de vídeo estilizado devem aceitar `--marca otimiza`, omitindo vinheta, fecho, logo sonoro e o logo da Aitrus no canto superior direito, além de remover qualquer menção escrita ou falada à Aitrus (trocando para `Otimiza` no masculino).
5. **Coerência didática e modo rascunho econômico (`--rascunho`):**
   - Cenas conectadas (ex.: radar de distância → tabela de comparação) devem usar **exatamente os mesmos preços, lojas e cores** pela mesma regra do produto, mostrando o preço da própria loja já no centro.
   - Evitar jargão interno em vídeos de lançamento ou visão geral (ex.: evitar "brick" ou "CMV" solto; usar "na sua microrregião" / "abaixo do custo médio histórico").
   - **Rascunho econômico sem atalho visual:** todo script de vídeo estilizado deve suportar `--modo rascunho` (`960×600`, `24 fps`, foto fixa da F08, **US$ 0 em HeyGen**) e `--modo final` (`1440×900`, `30 fps`, F08 animada), usando **exatamente o mesmo motor visual editorial** (`tokens.json`, `Archivo 800` + `DM Sans`, mockups reais do produto, sincronia por timestamps do Whisper). Nunca criar slides provisórios fora da marca só porque é rascunho.
   - **Direção de motion via Claude:** quando o vídeo exigir ilustrações/motion editoriais refinados (lançamentos, visão geral, home, materiais exclusivos), delegar o gerador Python/Pillow ao Claude sob direção rigorosa deste guia + `tokens.json` + timestamps do Whisper, validando `--quadros` em resolução cheia antes de renderizar o MP4.
6. **Legenda no padrão do manual (`video-quadros.html`):**
   - `DM Sans 700`, `33 px` (em `1440×900`), caixa preta a `75%` de opacidade, cantos `8 px`, até **42 caracteres por linha**, posicionada a **12% da base** (bem acima do rodapé).
   - Alinhar o texto limpo do roteiro com os timestamps do Whisper usando `difflib.SequenceMatcher` para preservar grafia correta (`aitrus`, `iFood`) e timing exato.
7. **Animação e renderização em Python/Pillow:**
   - Curva oficial do manual: `cubic-bezier(0.2, 0.7, 0.2, 1.0)`.
   - **Armadilha do Pillow:** manter o canvas base em modo **`RGB`** e desenhar com **`ImageDraw.Draw(im, "RGBA")`** para transparência e sombras reais. Em canvas `RGBA`, `ImageDraw` substitui o canal alfa em vez de fazer blending.
   - Pipe direto em `rawvideo` para `ffmpeg` (`1440×900`, `30 fps`, `crf 16`) e modo `--quadros` para inspecionar os quadros parados antes de renderizar o MP4 inteiro.

## Exemplo de referência validado

`~/Projects/context/output/radar-concorrencia-avatar/gerar_v1_estilizado_v2.py` (`01-lancamento-estilizado-v2.mp4`).
Para anexar abertura noite + logo sonoro + fecho noite em 2 linhas + trilha em qualquer MP4 pronto, usar `demo envelopar <entrada.mp4> <saida.mp4>`.
