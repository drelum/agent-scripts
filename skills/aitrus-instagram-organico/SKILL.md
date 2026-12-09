---
name: aitrus-instagram-organico
description: "Planejar, roteirizar, crivar e produzir conteúdo orgânico da @aitrus.br no Instagram (e reaproveitamento no LinkedIn): 3 linhas editoriais, radar semanal em 4 fontes, crivo frio com Gemini 4 Neon em contexto zerado, imagens (Nano Banana 3) e vídeos (Omni 1.2 Flash, 720p) no Google Flow, carrosséis Estilo A, Trial Reels curtos e memória anti-repetição."
---

# aitrus · Instagram Orgânico (`@aitrus.br`)

Skill leve para operar a máquina editorial orgânica da **aitrus** (`@aitrus.br`), voltada a donos, farmacêuticos e compradores de **farmácias independentes** e **pequenos grupos econômicos (2 a 10 farmácias)** no Brasil.

**Antes de criar qualquer novo lote**, ler:
1. `referencias/historico-temas.md` (memória anti-repetição + aprendizados de desempenho e crivo).
2. `~/Projects/context/aitrus/negocios/instagram/matriz-editorial.md` e `modelo-direcional-roteiro-humor.md`.

## Central de conteúdo e modelos (decisões do André, 06/12/2026)

- **Uma página só:** plano de posts, Reels candidatos e vídeos institucionais ficam na Central de conteúdo (artefato `46da9577-42da-4507-aa6d-ee8ad4bbaf83`, builder `context/output/instagram-organico-2026-11/central/montar_central.py`). Peça nova, versão nova e resposta entram lá. Cada peça mostra de quem é a vez ("Com você" / "Com o agente") e a data e hora do último movimento de cada lado: responder sempre pelo db do artefato (`ajustes` → `feito` com `resposta`/`feitoEm`; `decisoes` → `aplicada` com `aplicadaEm`), nunca só no chat.
- **Geração no Google Flow (decisão do André, 09/12/2026), pela skill `google-flow` (`flow.py`), paga pela assinatura Ultra:**
  - **Imagem:** Nano Banana 3, 2K, 0 crédito (limite 300/dia). Vale para tudo: storyboard, quadro-chave de Reel, arte de carrossel, cartoon, Estilo A e base realista. Formatos: `1:1` (arte de carrossel), `4:5` (feed), `9:16` (Reel/quadro-chave).
  - **Vídeo:** Omni 1.2 Flash, **720p**, 9:16, a partir do quadro-chave (`--inicio`), 3 créditos/s (cota de 25 mil/mês). Clipe de até 10 s (acima disso cada segundo custa o dobro); esquete mais longo = clipes encadeados. Antes de cada lote: mostrar ao André segundos e créditos e esperar o OK; passar o valor em `--max-creditos`.
  - **Referências do Estilo A:** subir `assets/ref-estilo-a-*.png` uma vez por projeto (`flow.py enviar … --direitos-ok`, arte nossa) e usar `--ref` com elas; continuidade entre slides/quadros = `--ref` com o quadro anterior.
  - **Sunburst só com pedido explícito** do André de "alta definição" ou "alta precisão" (vale para arte, quadro de vídeo e carrossel): aí usar `gerar_artes_estilo_a.py --modelo sunburst --qualidade high`. Flare, Nano Banana 2.1, Grok Imagine e a API do Gemini (`produzir_trial_reel_omni.py` sem `--bruto`) só se ele pedir. As menções a esses modelos abaixo ficam como histórico.

## As 3 Linhas Editoriais e Cadência (`@aitrus.br`)

1. **Marca, Instituição e Conscientização (`25–30%`)** — sob demanda + radar quinzenal do setor farma.
2. **Produto, Funcionalidades e Novidades (`35%`)** — sob demanda (releases/casos) + dores quentes.
3. **Humor e Dia a Dia da Farmácia (`35–40%`)** — leque temático totalmente aberto, guiado por **guardrails negativos + liberdade criativa + crivo frio** (sem fórmula engessada de piada).

**Escada de publicação (`≥ 50%` Trial Reels desde o Dia 1):**
- **Dias 1–3:** `2/dia` (`1` Feed + `1` Trial Reel, `6h+` entre posts).
- **Dias 4–8 (5 dias):** `3/dia` (`6` Feed + `9` Trial Reels no bloco, `4h+` entre posts — fecha 3 fileiras `3×3`).
- **Dia 9+ (após checkpoint verde no Status da conta):** `6/dia` (`3` Feed formando 1 fileira `3×3`/dia + `3` Trial Reels intercalados a cada `2h–2h30`, variando `±15–25 min`).
- **Contingência se *Trial Reels* ainda não estiver liberado:** subir a cota Trial como Reel desmarcando *"Também compartilhar no feed"* e segurar o teto em `4/dia` (`2` Feed + `2` só aba Reels) até o recurso liberar.
- **Produção sob demanda contínua:** gerar novas peças semanalmente para acompanhar trends e assuntos do momento (na Fase 3, dividir os 21 Trial Reels/semana entre Humor 2D, Produto curto e Marca/Tese curta).

## O que NÃO fazer (guardrails inegociáveis)

- **Marca (`tokens.json` v2.3.0 / `#nao-afirmar`):** sempre **aitrus** (nunca *Aura*/*Otimiza*); sempre **"a grande rede"** (nunca nomes de redes reais); nunca falar de **precificação**; nunca citar **iFood** (análise de preços online de farmácias concorrentes é permitida); nunca afirmar **"tempo real"** nem compra automática sem aprovação; sempre **farmácia**; **zero anglicismos** (`dashboard`, `SKU`, `EAN`, `brick`, `multi-loja`, `feature`, `status`, `setup`, `onboarding`, `PDV`).
- **Zero texto ou logo por IA:** toda tipografia (`Archivo 800`, `DM Sans`) e assinatura `@aitrus.br` são compostas em código.
- **Logo rápido no fim de todo Reel de humor (decisão do André, 04/12/2026):** logo `aitrus/marca/logo/aitrus-cor.png` com **46 px de altura em 1080×1920**, centralizado, só no **último 1,5 s**, sem tempo extra nem vinheta ("aitrus. Compra no ponto." fica fora: soma 2–3 s depois da piada e derruba a % assistida). Referência: `R02` (`lote-08-cinco-reels/finais-candidatos/r02-marmita-12h15/`). Posição: logo abaixo ou acima da última pílula de fala, ou numa faixa vazia; nunca no cabeçalho do app (topo ~14%) nem na faixa da legenda (abaixo de ~70% da altura). Se cair sobre traços da cena, usar a placa clara (névoa `#f0f5fc`, ~92%, cantos de 14 px). Aplicar em código com `lote-10-humor-trends/producao/logo_final.py` (lista `JOBS`: entrada, saída, y, placa) e conferir o último quadro antes de entregar. `R07` e `R08` foram ao ar sem logo; as versões locais com logo são as `*-com-logo.mp4`.
- **Zero cheiro de publi/sermão na Linha 3:** a piada não vende software nem dá aula de gestão.
- **Não ridicularizar dono ou equipe:** rir *com* quem toca a farmácia, nunca *dele*.
- **Não repetir tema/gatilho recente:** carência de **4–6 semanas** conforme `referencias/historico-temas.md`.
- **Não transformar carrossel em slideshow parado:** carrossel sai como carrossel com áudio sutil no IG; Trial Reel usa vídeo/animação real (sem vinheta de 3,5 s).
- **Publicação exclusivamente pelo app Android (celular):** todos os posts (`@aitrus.br`, Carrosséis com áudio nativo e Trial Reels) devem ser publicados pelo **aplicativo do Instagram no Android** (melhor entrega algorítmica e recursos nativos), **somente após OK explícito do André** — nunca publicar automaticamente nem via web/API, e nunca tocar em outras contas (ex.: `@deufalta`).
- **Delegação rápida de browser (`agent-browser` / Chrome) e Android (ADB) com autoverificação:** sempre que precisar interagir com o Chrome (`windows-chrome-browser`) **ou operar o app do Instagram no Android via ADB**, delegar o **pacote completo** para **`Codex gpt-6.1-terra` (`high`, `fast`) em uma subsessão do Herdr** (`orquestrar-sessoes`, binário `/home/drelu/.local/bin/codex --no-daemon -m gpt-6.1-terra --enable fast_mode --config 'service_tier="fast"' --config 'model_reasoning_effort="high"'`) para ganhar velocidade e evitar turnos lentos tela-a-tela no gerente. Toda `tarefa.md` delegada ao Codex **deve incluir checkpoints explícitos de autoverificação por etapa** para ele validar o próprio trabalho antes de avançar:
  1. **Pré-voo:** confirmar `adb devices -l`, rede ativa (`Active default network != none`) e `@aitrus.br` no topo (nunca `@deufalta`).
  2. **Checkpoint por entrega:** conferir visualmente antes de seguir — em *Post/Carrossel*: contador de posts `+1`, capa no grid, quantidade de slides, acentuação pt-BR da legenda e 📌 se fixado; em *Reel/Trial*: configuração `Trial` ou `Apenas na grade do Reels` confirmada; em *Destaque*: nome exato, capa `00-capa.png` aplicada, quantidade exata de telas e ordem final na barra do perfil.
  3. **Fechamento com evidências e feedback operacional:** pull-to-refresh no perfil `@aitrus.br`, salvar a **série numerada de prints das telas-chave alteradas** em `evidencias/` (`01-...png`, `02-...png`, ..., `perfil-final.png` na pasta da sessão — mantendo `/data/local/tmp/` e `Downloads` limpos) e entregar no `relatorio.md`: (a) checklist `PASS/FAIL` de cada checkpoint e (b) **seção de Feedback Operacional** (atritos de UI, coordenadas/fluxos que mudaram, atalhos que funcionaram e sugestões de ajuste).
  4. **Retroalimentação do gerente:** ao receber o retorno do Codex, inspecionar a série de prints + o feedback operacional e **atualizar as instruções/checkpoints da skill e `referencias/playbook-android-ig.md`** (melhoria contínua) antes de delegar a próxima tarefa.

## Receita da Linha 3 (5 etapas — vale para Carrosséis e Trial Reels)

1. **Radar nas 4 fontes + estatísticas dos nossos posts:**
   - **Varejo geral (Brasil)** adaptável à farmácia (`search_web` / `firecrawl-search`).
   - **Varejo farmacêutico (Brasil)** (`search_web`, `dataforseo-seo`, `search-console`, portais farma).
   - **Trends Brasil adaptáveis** (vida útil ≥ 7–14 dias).
   - **Instagram Brasil + próprio `@aitrus.br`, com números (obrigatório em todo lote, decisão do André em 04/12/2026)** — delegado ao Codex no Herdr (`windows-chrome-browser`, perfil `aitrus`, só leitura, fechando só a aba temporária). Modelo de tarefa: `lote-10-humor-trends/radar-instagram/` (o `relatorio.md` traz o feedback operacional). Três entregas:
     1. **Nossas estatísticas, post a post** desde o último radar: visualizações, alcance, curtidas, comentários, compartilhamentos, salvamentos e retenção. Fonte principal: Meta Business Suite (`business.facebook.com/latest/insights/content`, filtro Instagram); plano B: "Ver insights" em cada post de `instagram.com/aitrus.br/` e o contador da aba Reels. Ler os 3 melhores e os 3 piores e o padrão entre eles (formato, horário, tema, fala ou mudo, duração). Em cada Reel, registrar **duração (s), tempo médio (s) e % assistida** (tempo médio ÷ duração; a Meta arredonda o tempo médio para segundos inteiros). Os números voltam para a tabela do `historico-temas.md`.
     2. **O que viraliza no nicho:** aba Reels (que mostra o contador de visualizações) de 2–3 perfis brasileiros de humor de farmácia ou balcão e de 1–2 perfis de tirinha ou humor de trabalho, com os 8 reels mais vistos entre os recentes de cada um (gancho, formato, duração, visualizações, data). No máximo 5 páginas e 2 reels abertos.
     3. **Padrões que viralizam com evidência numérica** e quais cabem no Estilo A.
   - Os candidatos (etapa 2) e o crivo (etapa 3) só começam depois do radar com números: um candidato que surfa um padrão cita a evidência que o sustenta.
2. **Geração livre em lote (6–7 candidatos):**
   - Cruzar `referencias/historico-temas.md` (`Status`, `Esfera`, `Gatilho`) + grid real de `@aitrus.br`: não repetir a mesma `Esfera` nem o mesmo `Mecanismo` dos últimos 6–8 episódios.
   - Liberdade total de estrutura, ritmo, personagens e tom (perrengue real, humor leve, absurdo ou pequenas vitórias do dia a dia), variando as esferas no lote.
3. **Crivo frio com `Gemini 4 Neon` (contexto zerado + trava anti-repetição):**
   - Rodar `gemini-4-neon-high` via skill `gemini-neon` em diretório temporário vazio, sem ferramentas e sem citar a aitrus (template exato em `modelo-direcional-roteiro-humor.md`).
   - **Incluir no prompt a lista curta dos últimos 10–15 temas já feitos/publicados** com regra de **`MATAR` por repetição** se algum candidato soar parecido em tema, cenário ou piada.
   - **Nota de corte dura (sem cota artificial):** aprovar somente o que tirar **`≥ 8` em WhatsApp** (sócio, grupo de donos ou grupo da farmácia) **E `≥ 8` em Zero Cheiro de Propaganda**, aceitando tanto perrengue quanto humor leve/vitórias. Pode aprovar `0` se o lote estiver fraco.
   - Salvar a resposta **na íntegra** do Neon na pasta do lote (`crivo-neon-YYYY-MM-DD.md`).
4. **Storyboard + roteiro de falas → aprovação do André (portão obrigatório, decisão de 04/12/2026):** nenhum vídeo nem arte final é gerado antes desse OK.
   - Para cada roteiro aprovado no crivo, gerar **um quadro por batida** (3–5 painéis, `9:16` para Reel e `1:1`/`4:5` para carrossel) no Estilo A pelo Flow (`flow.py imagem`, Nano Banana 3 2K, com `--ref` nas referências do Estilo A e no quadro anterior), **sem texto gerado por IA**. Esses quadros já servem como `refs` da etapa 5, então o storyboard aprovado é reaproveitado e não vira custo perdido.
   - Montar em código a **folha do storyboard**: painéis em sequência e, abaixo de cada um, tempo (`00–03 s`), plano/enquadramento, ação, **fala exata com quem fala** (ou "sem fala"), som/SFX e texto de tela. Somar a duração total (régua abaixo) e marcar como **tempo morto** todo trecho de mais de 1,5 s sem ação, fala ou virada: ele vira corte ou trecho mais curto, nunca preenchimento.
   - **Crivo do Neon na folha, antes de mostrar ao André:** rodar o Neon em contexto zerado sobre cada `folha.png` (com `read_file`), avaliando se a piada se entende sem som, as falas, o tempo, a continuidade, o risco para a animação e a imagem da equipe. Para seguir, precisa de 8 ou mais em Clareza no mudo e em Viabilidade, com a decisão `SEGUE PARA VÍDEO`. Em 04/12/2026, os 3 roteiros aprovados no texto voltaram com 5/5 no storyboard (planta da loja invertida, elenco trocando entre quadros, gesto difícil de animar): o crivo do texto não substitui o da imagem. No máximo 2 rodadas de ajuste; se não chegar a 8, mostrar ao André assim mesmo, com as notas e a recomendação de cada um (em 04/12 a v3 subiu para 7/7, 6/7 e 7/5: o resto se corrige no quadro-chave do vídeo). Modelo do prompt: `lote-10-humor-trends/storyboard/` (`crivo-neon-storyboard.md`).
   - Mostrar ao André **todas as folhas juntas** numa página (artefato do lote) e esperar o OK de cada uma. Os ajustes pedidos (fala, elenco, enquadramento, tempo) são aplicados no storyboard e mostrados de novo; só depois a peça vai para a produção.
5. **Produção no Estilo A e Revisão Visual/Áudio:**
   - **Estilo A (referência travada):** ler `referencias/estilo-a.md` para o bloco de prompt exato + referências fixas em `assets/ref-estilo-a-balcao.png` e `assets/ref-estilo-a-close.png`.
   - **Carrosséis `4:5` (`1080×1350`):** gerar as artes limpas (`1:1`, zero texto) no Flow, uma por slide, com o `prompt` do `carrossel.json` e o nome do campo `arte` (`s1`, `s2`…); continuidade de personagem e roupa = `--ref` no quadro do slide 1 (equivale ao antigo `--encadear-s1`). Depois compor com o compositor oficial (ele aceita a arte 2K e redimensiona):
     ```bash
     F=/home/drelu/Projects/agent-scripts/skills/google-flow/scripts/flow.py
     python3 $F imagem --formato 1:1 --ref ref-estilo-a-balcao.png --prompt-arquivo s1.txt --saida ./artes --nome s1
     python3 $F imagem --formato 1:1 --ref ref-estilo-a-balcao.png --ref '#0' --prompt-arquivo s2.txt --saida ./artes --nome s2
     uv run --no-project --with pillow python \
       /home/drelu/Projects/agent-scripts/skills/aitrus-instagram-organico/scripts/compor_carrossel_estilo_a.py \
       --spec carrossel.json --artes-dir ./artes --saida-dir ./prontos --previa ./previa.jpg
     ```
   - **Duração dos Reels (decisão do André, 04/12/2026):** esquete de humor com **8 a 15 s**, terminando 1 a 2 s depois da virada. A duração é a da piada: sem segundos de folga para chegar a 15 s. **Meta: média de 65% ou mais assistida.** Abaixo de 55%, rever a abertura (os 2 primeiros segundos) e os trechos parados. Evidência em 04/12 (7 Reels, 1 a 4 dias no ar): R02 13,7 s com 80% assistidos (4.047 visualizações, 51 compartilhamentos) e TR02 14,7 s com 68% (1.683), contra TR06 com 47% (149) e P04, com 22,5 s, com 22% (50). Entre 11 e 15 s, o que separou os melhores foi a % assistida, não a duração. Não há duração ideal oficial do Instagram: os sinais que o Mosseri confirma para o ranking são tempo assistido, envios por DM e curtidas, cada um em relação ao alcance. A régua sai dos nossos números a cada radar, e não de blog.
   - **Trial Reels `9:16` (até `15 s`):** preferencialmente roteiro próprio nascido para vídeo. Gerar o clipe no Flow a partir do quadro-chave aprovado no storyboard e montar com o script oficial em modo `--bruto` (overlays na zona segura sem sobreposição, `loudnorm -16 LUFS`, folha de **15 quadros (`1 fps`)** e **QA automático de áudio com timestamps por palavra via `faster-whisper`**, sem chamar API):
     ```bash
     F=/home/drelu/Projects/agent-scripts/skills/google-flow/scripts/flow.py
     python3 $F video --inicio-arquivo quadro-chave.jpg --direitos-ok --segundos 10 --max-creditos 30 \
       --prompt-arquivo prompt-omni.txt --saida ./flow --nome clipe
     uv run --no-project --with pillow --with faster-whisper python \
       /home/drelu/Projects/agent-scripts/skills/aitrus-instagram-organico/scripts/produzir_trial_reel_omni.py \
       --spec reel.json --saida-dir ./saida --resolucao 720p --bruto ./flow/clipe.mp4
     ```
     Direto em **720p** (padrão do André; o storyboard aprovado já é a validação barata). Conferir a folha de **15 quadros (`1 fps`)** (`read_file`) e `qa-audio-720p.json` (timestamps por palavra pt-BR, duração e loudness). **Variação obrigatória e regra de humor (`referencias/estilo-a.md`):** manter travados só o **traço e a paleta**, mas **variar elenco (mulher/homem/idade/papel), cenário, ângulo e mecânica cômica** — proibido repetir o mesmo boneco atrás do mesmo balcão ou a mesma fórmula (*"boneco parado + texto explicativo + olhar morto"*) em episódios seguidos. Para novos personagens/cenários no Omni, gerar antes **1 frame-chave no Flow (Nano Banana 3, 9:16)** e usá-lo como quadro inicial (`--inicio`) (em vez de anexar sempre o balcão padrão). **Piada acima da conveniência técnica:** nunca capar falas ou viradas visuais só para manter 1 plano estático; quando a piada pedir close visual ou troca de cenário, montar com **2 clipes curtos / frame-chave + corte seco no FFmpeg**. **Corte só quando o plano muda; cena contínua se encadeia (decisão do André, 04/12/2026):** cada clipe do Omni nasce do próprio quadro-chave e não guarda continuidade, então corte seco entre dois clipes de **mesmo enquadramento** vira "quebra de quadro" (no C3 do lote 10, balconista e farmacêutica trocaram de lugar e de roupa no corte, e nem clarão + zoom + whoosh esconderam). Ação no mesmo plano (alguém entra, se endireita, chega ao balcão) sai em **tomada contínua**: o clipe seguinte usa como imagem de referência o **último quadro limpo** do anterior (nítido, sem gesto no meio, ~0,15 s antes do fim), com o prompt dizendo que a imagem é o primeiro quadro exato, e a montagem corta no mesmo instante do quadro de costura. Até 2–3 elos; depois volta ao quadro-chave original (o desvio de cor/rosto acumula). Gerar o encadeado direto em 720p (`flow.py video --inicio-arquivo ultimo-quadro.jpg`). Evitar no elo gestos finos de mão (abotoar): preferir gesto amplo e pedir que o estado final se mantenha até o fim. Na prancha do storyboard, marcar cada passagem como **corte** (muda o plano) ou **contínua** (encadear). Exemplo: `lote-10-humor-trends/producao/gerar_encadeado_c3.py` (C3 v4). O mesmo vale para os filmes do site (`filmes.py gerar --encadear`). Dentro de cada plano individual, manter física limpa (2 braços reais, objetos apoiados, sem texto IA). Se alguma legenda estiver adiantada/atrasada em relação à fala ou ao corte de cena, ajustar `inicio`/`fim` no `reel.json` e recompor sobre o bruto em cache (3 s, custo zero de API) antes de entregar (vídeo sempre em 720p; nunca 1080p/4K). Nunca silenciar áudio de cena onde a boca do personagem continua se mexendo (nesse caso, regerar). Não colocar selo `@aitrus.br` na zona inferior esquerda do Reel (conflita com a UI do Reels; padrão `mostrar_marca_rodape: false`).
   - **Gate obrigatório de vídeo pronto (`720p`) antes de entregar/publicar:** **nunca abrir MP4 direto via `read_file` na sessão gerente** (infla o contexto multimodal e deixa turnos muito lentos); rodar o **crivo frio do `Gemini 4 Neon` direto no MP4** em contexto descartável/zerado (que assiste ao vídeo completo e devolve relatório enxuto em texto):
     ```bash
     python3 /home/drelu/Projects/agent-scripts/skills/aitrus-instagram-organico/scripts/crivar_reel_neon.py \
       /caminho/do/video-720p.mp4 --saida ./crivo-video-neon.md
     ```
     Só liberar para publicação com veredito **`PUBLICAR COMO ESTÁ`** (notas `≥ 8` e zero bug visual/continuidade/sincronia). Se o veredito for `AJUSTAR SÓ EDIÇÃO/LEGENDAS`, aplicar os cortes/ajustes exatos e revalidar; se for `REGERAR O VÍDEO`, regerar.
   - **Delegação antecipada:** se uma publicação agendada em `tarefa.md` for antecipada pelo André, atualizar o horário/autorização no `tarefa.md` **antes** de lançar o worker no Herdr.
   - **Legendas e fechamento obrigatório:** usar **no máximo 5 hashtags** em toda legenda (limite rígido do Instagram; a 6ª perde o `#` e vira texto solto), inspecionar todas as prévias com `read_file` antes de entregar e registrar os novos episódios em `referencias/historico-temas.md`.
