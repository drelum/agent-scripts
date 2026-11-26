# demo.yaml — referência

Ler ao escrever ou depurar as tomadas de um vídeo. Modelo: `modelo-demo.yaml`.

## Campos

| Campo | Para quê |
|---|---|
| `titulo`, `selo` | Cartela sobre a F08 na abertura (`titulo`: lista de 1–2 linhas). |
| `saida` | Nome do MP4 em `saidas/` (padrão: nome da pasta; em `--marca otimiza`, gera `<saida>-otimiza.mp4`). |
| `marca` | Marca padrão do projeto (`aitrus` ou `otimiza`; sobrescrita por `--marca`). |
| `duracao`, `tolerancia` | Alvo do MP4 e faixa aceita (padrão 45 ± 5 s; descontados vinheta+fecho em `otimiza`). `voz` avisa e `conferir` reprova fora dela. |
| `sessao` | Nome da sessão do agent-browser (padrão `demo-<pasta>`). |
| `app.ui`, `app.api` | Pares do `portless list`. Em `--marca otimiza`, usa `app.ui_otimiza` ou troca `ui.` por `otimiza.`. |
| `app.rota`, `app.loja` | Rota inicial e CNPJ (só dígitos) do login por token (opcional `app.loja_otimiza` para gravar na rede GHS). |
| `app.pronto` | Seletor que só existe com a tela carregada (o `abrir` espera até 120 s). |
| `app.leituras` | Regex de POSTs que só leem, além dos padrões (`/query$`, cotação, saúde). Conferir no controller. |
| `app.simulacoes` | Respostas fictícias para uma escrita demonstrada: `{metodo, url, status, corpo, eco}`. |
| `app.ocultar_widgets` | Padrão `true`: oculta o botão flutuante de chat e atalhos de teste durante captura/shot. |
| `mascara.pares` | `[[real, fictício]]` (case-insensitive, preserva caixa) para o que a máscara não cobre sozinha. |
| `gerador` | Opcional: script Python local (ex.: `gerar_visao_geral.py`) delegado por `demo montar` para episódios estilizados. |
| `preparar` | Passos depois do login, fora do vídeo. |
| `f08_imagem` | Outra referência de rosto para a F08 (padrão `assets/f08.jpg`). |
| `tomadas.<id>` | Uma por trecho de tela do roteiro (mesmo id). |

## Tomada

```yaml
filtro:
  antes: [...]     # fora do vídeo: estado inicial e alvos
  gravar: [...]    # dentro do vídeo (um batch): comandos do agent-browser + `marcar`
  depois: [...]    # fora do vídeo, ao fim
  corte: [0.3, 6.5]                  # trecho único (s) — ou `cortes: [[0.3, 2.5], [5.0, 9.0]]` para pular skeletons
  camera:
    - {t: 0.3, zoom: 1.00, cx: 720, cy: 450}
    - {alvo: caro}                   # centro e zoom pela caixa; t = instante em que foi marcado
```

Antes de cada tomada o `demo` fecha guias/tours, sincroniza máscara/guarda na sessão e confere a máscara; depois confere máscara, guarda e alerta se `corte` decepar o fim da gravação. Use `demo tiras <dir> [tomada]` para inspecionar timestamps e definir `cortes:`.

### Verbos

| Verbo | Onde | Efeito |
|---|---|---|
| `marcar <id> <tipo> <arg>` | todos | Põe `data-demo=<id>` no alvo visível e guarda a caixa. Tipos: `botao` (início do nome acessível ou texto), `texto` (exato ou `/regex/`), `css`. Falha se não achar. |
| `@<id>` | todos | Atalho para `[data-demo="<id>"]` em qualquer comando (`hover @ver`, `click @ver`). Refs `@e12` do snapshot continuam valendo. |
| `esperar_alvo <id> <tipo> <arg> [s]` | fora | Repete `marcar` até achar (padrão 20 s). |
| `esperar_texto "<texto>"` | fora | Espera o texto na página. |
| `clicar_se <tipo> <arg>` | fora | Clica só se existir (ex.: `clicar_se botao "Mostrar todos"` para limpar um filtro). |
| `fechar_guias` | fora | Fecha tours driver.js e guias ("Mais tarde", "Fechar guia", "Entendi"). |
| qualquer comando | todos | `wait 600`, `hover`, `click`, `press Escape`, `mouse move x y`, `scroll down 300`… |

Elemento que só existe depois de um clique (item de menu, painel): `marcar` dentro de `gravar`,
logo antes de usá-lo.

## Câmera

Quadros-chave `{t?, zoom?, cx?, cy?, alvo?}` interpolados com suavização. `t` é o relógio da
**gravação** (segundos desde o `record start`, o mesmo de `capturas/<tomada>.json`), então mudar a
fala ou o `corte` não exige refazer a câmera. `cx`/`cy` em px CSS da viewport 1440×900. Com
`alvo`, o centro é a caixa do elemento e o zoom vem do tamanho dela (1–2×); `zoom` explícito
prevalece. Sem quadros, a tomada fica inteira a 1×. Foco largo (tabela inteira) anula o zoom: mirar
a região que a fala cita.
