---
name: google-flow
description: Gerar imagem (Nano Banana 3, 2K, 0 crédito) e vídeo (Omni 1.2 Flash 720p, padrão) no Google Flow da assinatura Ultra do André, com o script flow.py que opera flow.google.com no Chrome do Windows. Padrão da aitrus para quadros-chave, storyboards, imagens de feed e clipes de vídeo, antes do OpenRouter/Gemini API; também confere o saldo de créditos do Flow.
---

# Google Flow (assinatura Ultra 20x)

Flow = imagem e vídeo pagos pela assinatura, sem API. O script `scripts/flow.py` opera a página no perfil `aitrus` do Chrome do Windows (skill `windows-chrome-browser`), conta pessoal `/u/1/`. Cada ação roda inteira dentro da página (um comando por ação, ~1–3 s). Validado em 09/12/2026.

## Padrão (André, 09/12/2026)

- **Imagem:** Nano Banana 3, 2K, x1. Feed 4:5 (1817×2272), Reels/quadro de vídeo 9:16 (1530×2720). 0 crédito.
- **Vídeo:** Omni 1.2 Flash, **720p**, 9:16, x1. 3 créditos/s (8 s = 24). Download sempre o original de 720p (padrão do script); nunca 1080p/4K.
- Veo 3.1 Lite [Lower Priority] (0 crédito, 4/6/8 s) só se o André pedir.
- **Exceção:** pedido explícito de imagem em "alta definição" ou "alta precisão" (ou o Sunburst pelo nome) → GPT Image 2.6 Sunburst pelo OpenRouter, fora desta skill. Sem pedido explícito, sempre Nano Banana 3 aqui.

## Regras

- `--max-creditos` padrão 0: o script aborta se o custo mostrado passar disso ou se não conseguir lê-lo. O custo de uma geração é a linha `custo:` que o script imprime; o saldo é da conta inteira e mistura gastos de agentes em paralelo. Vídeo Omni = mostrar segundos e créditos ao André e esperar OK (regra de lote de vídeo); com o OK, passar o valor exato.
- `--direitos-ok` só para imagem nossa (gerada por nós ou com direito de uso): confirma o diálogo "Rights to use this image".
- Não comprar créditos, não mexer na assinatura, não compartilhar nem publicar no YouTube.
- Marca: sem texto, logo ou interface desenhados pela IA; logo, legenda e trilha entram na pós-produção. O áudio do Omni sai muito baixo e varia (−25 a −47 LUFS nos testes): sempre normalizar na montagem ou descartar.

## Comandos

```bash
F=<pasta deste SKILL.md>/scripts/flow.py          # ~/.claude/skills e ~/.agents/skills apontam para o mesmo; sessão: FLOW_SESSION (padrão "flow")
python3 $F creditos                               # {"creditos": "25,026", "renova": "Resets Dec 25 at 3:00 PM"}
python3 $F projeto novo                           # cria e guarda o projeto da sessão
python3 $F projeto https://flow.google.com/u/1/project/<id>
python3 $F lista                                  # #0 (mais novo)…, tipo, %, título
python3 $F enviar quadro.jpg --direitos-ok        # sobe imagem do disco (vira quadro com o nome do arquivo)
python3 $F imagem -p "<prompt>" --formato 4:5 --saida <dir> --nome <base> [--ref '#0'] [-n 2]
python3 $F video  -p "<prompt>" --inicio '#0' | --inicio-arquivo quadro.jpg --direitos-ok \
                  --segundos 8 --max-creditos 24 --saida <dir> --nome <base>
python3 $F baixar '#0' --saida <dir> --nome <base>  # imagem: original 2K; vídeo: 720p
python3 $F fechar                                 # fecha a aba da sessão (fim de sessão própria)
```

- O script já opera o Chrome pelo wrapper do `windows-chrome-browser`: não é preciso carregar o guia do agent-browser para usá-lo.
- **Sessão e projeto:** o login fica no perfil `aitrus` do Chrome (sempre logado); a sessão só prende uma aba. Sozinho, use a padrão (`flow`). **Com outro agente usando o Flow ao mesmo tempo, defina `FLOW_SESSION=<nome-único>` e crie um projeto próprio (`projeto novo`)**: cada sessão guarda o seu projeto em `~/.cache/google-flow/projeto-<sessão>.txt`, e os downloads passam por uma trava. Ao terminar uma sessão própria, `fechar`.
- `imagem` e `video` configuram, geram, esperam (mostra o %), baixam para `--saida` e renomeiam. Prompt longo: `--prompt-arquivo`.
- Quadro = posição na `lista` (`#0` = o mais novo; recomendado, porque o Flow corta títulos longos com `…`) ou o título exato. `--ref` usa um quadro do projeto como referência (ex.: recompor uma imagem 3:4 em 9:16). `--inicio` usa o quadro como primeiro frame (menu Animate).
- **Passe sempre `--segundos`** (padrão 8 = 24 créditos). Omni aceita 3–15 s, mas acima de 10 s cada segundo custa o dobro: prefira clipes de até 10 s. Veo só 4/6/8.
- Tempos medidos (comando completo, com download): imagem 2K ~35–40 s; Omni 5 s ~65 s; Omni 8 s ~90 s; Veo LP ~60 s.

## Como funciona (para manutenção)

- Elementos achados por nome acessível/texto dentro da página: quadros = `flow-grid-tile-container[aria-label]`, identificados pela posição (os novos entram no topo; o título muda depois de gerar); pronto = tem botão `More options` e não tem `NN%`.
- O botão `Start generation` só aceita clique real (`agent-browser click`); o resto aceita clique por JS.
- Duração do Omni = `input[type=range]` 0–12 (valor = segundos − 3), ajustado por evento `input`.
- Envio: o Flow abre o seletor nativo do Windows; o script intercepta `HTMLInputElement.click` do campo de arquivo e usa `agent-browser upload` com caminho `C:\Users\drelu\Downloads\flow-envio\…`.
- Downloads caem em `/mnt/c/Users/drelu/Downloads` como `<título>_<hash>.<ext>`; o script só aceita o arquivo novo que começa com o título do quadro e o move para `--saida`. Downloads automáticos de vários arquivos estão liberados para `https://flow.google.com` no perfil `aitrus` (aprovado pelo André em 09/12/2026; `chrome://settings/content/automaticDownloads`); se o Chrome voltar a pedir, a aprovação é do André. O Chrome não entrega download de aba em segundo plano: antes de baixar, o script traz a aba da sessão para a frente (dentro da trava). Com a janela oculta, o Chrome leva o `setTimeout` da página a ≥1 s: as esperas do script usam `MessageChannel` nesse caso e o envio de imagem leva ~1 min para chegar a 100%; o `enviar` espera o quadro ficar pronto antes de seguir.
- Comando `imagem`/`video` termina com erro se alguma geração falhar ou se o custo não puder ser lido.
- Prompt: `fill '[aria-label="What do you want to create?"]'` (editor ProseMirror). O agente do Flow fica desligado (botão `Flow Agent`).
- Não navegar para outro asset durante a geração (um vídeo sumiu assim). Ao mudar a interface do Flow, ajustar os nomes em `LIB`/`ACOES` do script.

## Referências

- Créditos e custos: https://support.google.com/labs/answer/16526234
- Modelos: https://support.google.com/flow/answer/16352836 · imagens: https://support.google.com/flow/answer/16729550 · atalhos: https://support.google.com/flow/answer/17069754
- Testes de 09/12/2026: `context/output/instagram-organico-2026-11/testes-flow-2026-12-09/`
