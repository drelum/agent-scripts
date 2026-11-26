---
name: aura-video-demo
description: "Vídeos de demonstração e lançamento do Aura nas marcas Aitrus e Otimiza (--marca) e telas para apresentação: abrir o Aura local logado na loja certa (token, sem pedir senha), navegar, tirar screenshot mascarado e gravar tomadas reais com o agent-browser (cursor nativo, escala 2×, máscara de farmácias/CNPJ e guarda contra escrita); ilustrações estilizadas para lançamentos; roteiro sempre pelo Neon; locução Betina (ElevenLabs) e F08 (avatar HeyGen) cacheados por trecho para reaproveitamento entre marcas; montagem com câmera e legendas; conferência por transcrição, loudness e folha de contato. Usar quando Andre pedir vídeo, demo, lançamento, novidade em vídeo (Aitrus ou Otimiza), screenshot ou gravação de tela do Aura."
---

# Aura · vídeo de demonstração

Um comando, `<skill-dir>/scripts/demo`, e uma pasta por vídeo com `demo.yaml` (aplicação, tomadas,
câmera) e `neon/` (briefs e roteiros). `<skill-dir>` é a pasta deste arquivo. Formato do vídeo:
MP4 1440×900 a 30 fps, vinheta → F08 com cartela → telas com locução → F08 → … → fecho, alvo de
45 s ± 5 s, legendas pt-BR, −16 LUFS.

Ler antes de começar: `referencias/projeto.md` (campos do `demo.yaml`, verbos das tomadas, câmera),
`referencias/aprendizados.md` (armadilhas já pagas) e `referencias/ilustracoes-estilizadas.md`
(quando usar mocks/motion graphics estilizados na marca em vez de gravação da tela real). Exemplo
completo com tela real: `~/Projects/oss/hypit/.hypit/teste-local/aitrus-institucional/demos-aura/radar-ifood-lancamento-v3/`.
Exemplo estilizado: `~/Projects/context/output/radar-concorrencia-avatar/gerar_v1_estilizado_v2.py`.

## Regras

- **Tela real × ilustração estilizada (regra geral para qualquer funcionalidade):**
  - Usar **tela real** (`demo capturar`) em vídeos de **como usar, operação passo a passo ou regras de uso/acesso** dentro do produto — quem assiste precisa reconhecer exatamente onde clicar e o que aparece na interface.
  - Usar **ilustrações estilizadas** (`referencias/ilustracoes-estilizadas.md`) em vídeos de **lançamento, benefício ou apresentação conceitual**, quando a interface real é densa demais para comunicar o valor em poucos segundos (especialmente no celular).
- **Modo rascunho econômico (`--modo rascunho`, US$ 0 em HeyGen):**
  - Para validar **roteiro, narração e visual/motion** antes de gastar HeyGen, renderizar primeiro em **baixa resolução (`960×600`, `24 fps`)** usando a **foto fixa da F08** (`assets/f08.jpg`) + narração real Betina (`demo voz`).
  - **Regra obrigatória:** mesmo em rascunho, usar **100% o padrão visual oficial da marca** (`tokens.json`, `Archivo 800` + `DM Sans`, estética editorial limpa com mockups estilizados do produto — **nunca** improvisar slides descartáveis com cores genéricas). Assim, ao aprovar o rascunho, virar a versão final é só trocar para `--modo final` (`1440×900`, `30 fps` + F08 animada), sem retrabalho.
- **1 sessão + 1 perfil isolado por loja:** o `demo abrir` já isola o perfil por sessão; nunca reutilizar
  a mesma sessão/perfil entre lojas diferentes nem disputar a janela de outro agente.

- **O roteiro é sempre do Neon** (`demo neon`). Nunca editar a fala à mão: todo ajuste (duração,
  escuta, dado que mudou) volta ao Neon como novo brief com o motivo medido. Escolher uma versão
  anterior do Neon vale (`cp neon/roteiro-vN.json neon/roteiro.json`); reescrever não.
- **O vídeo nunca diz Aura:** na marca padrão (`aitrus`) é sempre **aitrus**; na variação `--marca otimiza` é sempre **Otimiza** no masculino (*no Otimiza*, *do Otimiza*, *pelo Otimiza*). Aura é só o nome interno do código. O `demo conferir` reprova se vazar Aura (ou Aitrus na versão Otimiza).
- **Variação de marca (`--marca aitrus | otimiza`):**
  - Padrão: `aitrus` (vinheta noite 2 s, logo Aitrus na cartela e nas ilustrações, fecho noite 3 s, logo sonoro + trilha).
  - `--marca otimiza`: mesma personagem (F08) e mesma voz (Betina); **sem vinheta de abertura**, **sem fecho**, **sem logo sonoro** e **sem logo da Aitrus** na cartela/ilustrações; menções a `Aitrus` viram `Otimiza` no masculino (via placeholders `{{marca}}`, `{{na_marca}}`, `{{da_marca}}`, `{{pela_marca}}` ou conversão automática).
  - **Reaproveitamento parcial (~90–95%):** `demo voz` e `demo f08` cacheiam **por trecho individual** pelo hash da fala resolvida. Trechos neutros (sem menção à marca) são 100% reaproveitados a US$ 0,00; trechos `tela` com marca regeram só ElevenLabs (US$ 0 no HeyGen); só trechos `f08` curtos que falam o nome da marca regeram HeyGen (`US$ 0,05/s`). Concentre menções à marca em trechos `tela` ou no CTA curto para maximizar o reaproveitamento.
- **Arco do roteiro** (`referencias/diretrizes-roteiro.txt`, que o `demo neon` insere em todo brief):
  começo de negócio (o problema e o ganho para a farmácia, sem tela), depois a operação passo a
  passo na tela até esse ganho, e fecho que retoma o ganho com o convite. No brief, preencher o
  `BENEFÍCIO DE NEGÓCIO` com fatos; mudar a diretriz é mudar o arquivo, não o brief.
- **Nunca escrever no banco.** A API local fala com a base de produção. A guarda (init-script)
  recusa todo POST/PUT/PATCH/DELETE que não seja leitura declarada; o gesto de salvar não entra em
  tomada. Se a guarda bloquear algo, conferir no controller antes de declarar como leitura.
- **Máscara**: farmácias (concorrentes → Farmácia A, B…; loja → Farmácia Modelo), CNPJ, pessoas e
  telefones. Laboratórios, marcas e distribuidores ficam visíveis. `restos` precisa ser `[]`; o
  `demo` recusa gravar ou capturar com nome real na tela.
- **Login sem senha**: token do usuário de teste pelo `beta-api-token.sh` + `/login?token&cnpj`,
  que já seleciona a loja. Nunca imprimir o token nem a URL expandida. Vault do agent-browser
  (`agent-browser auth list`) só para produção (`aura-prod-andre`).
- **Gravar só no Chrome do WSL visível com escala real 2×** (o `demo abrir` cuida). Não usar o
  Chrome do Windows (janela oculta não repinta: o vídeo congela) nem `set viewport … 2` (troca o
  screencast por screenshots e quebra cliques do Radix).
- F08 custa `US$ 0,05/s` em 1080p (gerada e cacheada por trecho individual): gerar só com o roteiro aprovado; cada trecho F08 é reaproveitado entre edições e entre marcas enquanto sua fala não muda.

## Pré-voo

1. Alvo no ar: `portless list` (pares `ui.<slug>.aura` / `api.<slug>.aura`); API respondendo sem
   5xx. API 500/401 → proxy do Cloud SQL caído ou sessão do gcloud vencida: pedir
   `! gcloud auth login --update-adc` e reiniciar o `cloud-sql-proxy` (tmux da API).
2. `agent-browser --version` igual no WSL e no Windows (`npm view agent-browser version`).
3. Neon logado (`agy`); `infisical` logado (chave do OpenRouter, lida pelo `demo`).

## Fluxo

```bash
demo=~/Projects/agent-scripts/skills/aura-video-demo/scripts/demo
$demo novo <pasta>          # demo.yaml + neon/brief.txt dos modelos
$demo abrir <pasta>         # Chrome do WSL, login na loja, máscara, guarda, guias fechados
```

0. **Com gravação de referência do Andre** (tela + fala dele; caminho preferido): `demo referencia
   <pasta> <vídeo>` gera `referencia/fala.txt` (frases com tempos) e `referencia/quadros.jpg` (trocas
   de tela). Ler os dois, conferir na sessão os fatos e o caminho, e devolver ao Andre as críticas
   (arco de negócio, clareza, fato que a tela não sustenta, duração). Escrever
   `referencia/texto-base.txt`: o texto dele limpo, sem nomes reais. O `demo neon` leva esse texto
   como base: o Neon só adapta a F08/telas, duração e escuta. A voz e o rosto do Andre nunca entram
   no vídeo; as telas são regravadas com máscara (não editar o vídeo dele: borrar nomes quadro a
   quadro vaza). Os passos 1 e 2 seguem o caminho da referência.
1. **Ler a tela antes do roteiro.** Com a sessão aberta, navegar (`agent-browser --session
   <sessão> snapshot -i`, `click`, `screenshot`) e escolher um caso real que sustente a fala.
   Anotar rótulos, números e ações exatamente como aparecem: viram as tomadas T1, T2… do brief.
2. **Roteiro.** Preencher `neon/brief.txt` (fatos da tela, benefício de negócio, limites, objetivo) e rodar
   `demo neon <pasta>`. Ajustes: escrever o pedido num arquivo e rodar
   `demo neon <pasta> neon/ajuste-vN.txt` (o brief novo leva a versão anterior e a medição real).
3. **Voz e auditoria determinística.** `demo voz <pasta>`: Betina por trecho (só refaz o que mudou), durações, transcrição cacheada pelo hash SHA-256 do WAV, % de acerto por trecho e **auditoria determinística automática** (`demo checar-audio`: LUFS por trecho com desvio ≤ 2,5 LU, pico < −1 dBTP, margens de silêncio início/fim, formato uniforme, cache íntegro, zero Aura/loja e F08 100% neutro). Fora da faixa ou erro acústico → corrigir antes de seguir.
4. **Tomadas.** Escrever `tomadas` no `demo.yaml` (o nome é o id do trecho de tela; em tabelas largas 1440×900, manter `zoom: 1.00`) e rodar `demo capturar <pasta> [tomada…]`. Cada tomada sincroniza máscara/guarda/widgets, valida verbos e imprime a velocidade prevista (`captura ÷ fala`) + alerta se `corte` cortar o final. Para pular skeletons de API sem editar o MP4 bruto, rodar `demo tiras <pasta> [tomada…]` e declarar `cortes: [[a, b], [c, d]]` no `demo.yaml`.
5. **Rascunho + Diretor Multimodal (obrigatório antes do HeyGen).** Montar o rascunho econômico (`demo montar <pasta> --rascunho`, inclusive para episódios estilizados com `gerador:` no `demo.yaml`) e rodar **`demo avaliar <pasta> --rascunho`** (padrão: `agy --model gemini-4-argon-medium`, configurável via `DEMO_AVALIADOR`). Ele combina a auditoria determinística dos WAVs com um diretor multimodal cético que **assiste e ouve o MP4 inteiro**, validando pronúncia real de `"Aitrus"`, saltos de volume, cortes nas bordas e se cada ação falada na voz realmente aconteceu na tela. Só aprovar para F08 depois que os itens P0/P1 forem resolvidos.
6. **F08.** `demo f08 <pasta>` (com o roteiro e o rascunho aprovados; rodar 1 episódio por vez para não disputar reserva em voo no OpenRouter).
7. **Montagem final.** `demo montar <pasta>`. Aviso de velocidade longe de 1× → ajustar `corte`/`cortes` ou os
   `wait` da tomada; a câmera usa o relógio da gravação e não precisa ser refeita.
8. **Conferência.** `demo conferir <pasta>`: auditoria determinística de áudio + transcrição do MP4 × roteiro (≥ 90 %), −16 ± 1,5 LUFS, duração na faixa, `saidas/folha.jpg`. Depois **olhar** a folha e 2–3 quadros em resolução cheia (ou rodar `demo avaliar <pasta>` no final). Só então entregar, com os 2 caminhos do arquivo.
9. **Séries (opcional).** Para compilar vários episódios em um MP4 único (HD + Web) com capítulos `ffmetadata`, timestamps YouTube e player HTML5 interativo, criar `serie.yaml` na pasta da série e rodar `demo compilar <pasta-serie> --marca todas`.

`demo shot <pasta> <nome> [/rota]` tira uma tela mascarada (espera carregar e fecha guias) para
apresentações sem vídeo. `demo envelopar <in.mp4> [out.mp4]` anexa a vinheta noite (2 s), fecho
noite (3 s), logo sonoro e trilha suave em qualquer MP4 pronto (ex.: vídeos estilizados ou só
avatar). `demo vinhetas` regera `assets/vinheta-abertura.mp4` e `assets/fecho.mp4` direto do manual
de marca (`aitrus/marca/gerar_logo.py`). `demo fechar <pasta>` encerra a sessão.

## Ativos e dependências

`assets/` (tudo autocontido dentro da skill):
- `f08.jpg`: referência pronta para o HeyGen Avatar 6 Turbo (F08, blusa azul 700 `#1f4677` desde 23/11/2026; trocar a imagem gera outra F08).
- `personagens/f08/`: pacote completo da personagem — `referencia.png`, `folha-rosto.png` (8 ângulos), `folha-corpo.png` (8 poses), `angulos/` (16 PNGs em alta resolução, incluindo corpo inteiro, perfis, apontando, explicando, falando e sentada), `conferencia-angulos.jpg`, `prompts/` e `README.md` com as regras de consistência (trança sobre o ombro esquerdo, `#1f4677`).
- `vinheta-abertura.mp4`: abertura oficial em noite (`2,0 s`, `#0e1a2b`, logo `aitrus-noite` `675 px`, órbita oficial).
- `fecho.mp4` + `fecho.png`: encerramento oficial em noite (`3,0 s`, chegada suave `0,4 s`, 2 linhas `Compra no ponto.` + `aitrus.com.br` em `DM Sans` 600/700).
- `som/`: `logo.wav`, `trilha.mp3` e `LICENCA.md` (não depende mais do worktree externo `context-novidades-marca`).

Marca e fontes em `~/Projects/context/aitrus/marca`. Voz Betina (ElevenLabs `RqO9a86p7KIlAA8RMw0I`, Eleven v4, escolhida em 23/11/2026; chave
`ELEVENLABS_API_KEY`) e avatar `heygen/heygen-avatar-6-turbo` pelo OpenRouter (com retry automático para
`in_flight_budget_exhausted`); Whisper `small` local (`uv run --with faster-whisper`). Variáveis opcionais:
`DEMO_MARCA`, `DEMO_SOM`, `DEMO_TOKEN_SH`, `DEMO_INFISICAL_DIR`, `DEMO_WHISPER_PY`, `DEMO_NEON`, `DEMO_AVALIADOR`.
