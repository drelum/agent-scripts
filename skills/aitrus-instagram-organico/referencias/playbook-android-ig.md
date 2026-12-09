# Playbook Operacional · Android ADB + Instagram (`@aitrus.br`)

Aprendizados validados em campo (Galaxy A17 `RQGL50AEXXE`, `1080×2340`) para acelerar e blindar toda delegação ao `Codex gpt-6.1-terra high fast`.

## Pré-voo obrigatório
1. Sempre rodar `/mnt/c/Users/drelu/AppData/Local/Android/Sdk/platform-tools/adb.exe` (caminho completo — não está no `PATH` do WSL) a partir de `cd /mnt/c` com `</dev/null` (evita travamento do interop WSL2/daemon).
2. Validar antes de tocar no app:
   - `adb.exe devices -l` → confirmar `RQGL50AEXXE device`.
   - `adb.exe -s RQGL50AEXXE shell "dumpsys connectivity | grep 'Active default network'"` → precisa ser diferente de `none`.
3. Confirmar **`@aitrus.br`** no topo do perfil antes de qualquer publicação. **Nunca tocar em `@deufalta`**.
4. Capturar screenshots preferencialmente direto para o WSL com `adb.exe -s RQGL50AEXXE exec-out screencap -p > arquivo.png` (evita staging em `Downloads` e arquivos temporários no aparelho); se usar arquivo temporário no Android, salvar sempre em **`/data/local/tmp/ig.png`** (nunca em `/sdcard/`) para não aparecer na Galeria do Instagram.

## Truques validados (velocidade + zero erro)
- **Limite rígido de 5 hashtags (validado em 01/12/2026):** o Instagram exibe *"Você só pode adicionar 5 hashtags à sua legenda."* e **remove o `#` da 6ª hashtag**, deixando a palavra solta no texto. Sempre manter **no máximo 5 hashtags** em todas as legendas e conferir visualmente a última linha após colar.
- **Legendas/textos UTF-8 com acentos e emojis:** `adb shell input text` perde acentos pt-BR. Subir um HTTP temporário em `127.0.0.1:18765` com `adb reverse tcp:18765 tcp:18765`, abrir no navegador do celular, tocar no botão `navigator.clipboard.writeText(...)`, retornar ao Instagram **pelo launcher (`am start -n com.instagram.android/...` ou `monkey -p com.instagram.android 1`)** em vez de `keyevent 187` (evita abrir acidentalmente outra tela como Wi-Fi) e colar com `input keyevent 279` (`KEYCODE_PASTE`). Sempre conferir visualmente o texto colado antes de salvar.
- **Mensagens automáticas no Direct (`Seu painel → Ferramentas → Controle de resposta das mensagens`):** há 3 opções exatas: (1) *Defina atalhos de teclado...* (respostas salvas); (2) *Envie uma resposta personalizada a todos os novos clientes* (dispara automaticamente após a 1ª mensagem livre recebida no Direct — não existe "saudação antes de enviar" separada); (3) *Mostre respostas a perguntas comuns no início de uma nova conversa* (FAQs: limite **4 perguntas**, pergunta até **80 caracteres**, respostas ~200 caracteres aceitas; ativar o interruptor **`Perguntas frequentes`**).
- **Contato / WhatsApp no perfil:** `+55 19 95871-5827` já está vinculado em `Editar perfil → Opções de contato` com exibição ativa; aparece dentro do botão **`Contato`** no perfil.
- **Carrosséis (multi-seleção de 4–7 slides):** dar pausa curta (`~0,6 s`) entre cada toque na multi-seleção (toques rápidos demais podem não registrar os últimos slides) e sempre conferir o número de pontos e `01/N` no editor antes de avançar. Abrir *"Compartilhar também no..."* para conferir os switches desligados.
- **Ordem de posts fixados:** o último post fixado vai para a esquerda. Para manter `P01 · P02 · P03` da esquerda para a direita, desafixar e refixar na ordem inversa (`P03` → `P02` → `P01`).
- **Stories em lote:** usar o botão **Selecionar** (multi-seleção) dentro do álbum para subir 3–5 telas em uma tacada só.
- **Destaques (evitar `"Ocorreu um erro desconhecido"`):** ao editar um Destaque, **salvar a seleção de telas e a troca de capa em 2 salvamentos separados** — salvar os dois juntos pode gerar erro desconhecido no app.
- **Ordem dos Destaques:** o último criado aparece à esquerda (criar na ordem inversa da exibição desejada).
- **Trial Reels / Contingência:** enquanto o toggle *Trial* não estiver liberado na conta, abrir `Novo reel → Público → Exibição do perfil`, **aguardar a folha terminar de animar**, tocar em **`Apenas na grade do Reels`** + **`Concluir`** e conferir o texto ao voltar a `Público` (a tela final mostra apenas `Público`, então documentar `02-exibicao.png` e `02-exibicao-confirmada.png` separadamente). Quando houver mais de um vídeo salvo no mesmo dia na Galeria, conferir pelo horário de criação e duração exata (`0:15` vs `0:14`). Na 1ª publicação de Reel o app exibe o modal *"Sobre o Reels"* (exigindo toque extra em `Compartilhar`). Documentar legenda, exibição e switches em prints separados (`02-legenda.png`, `02-exibicao.png`, `02-opcoes-antes-publicar.png`).
- **Duração na galeria do app (04/12/2026):** a galeria arredonda para cima (8,57 s aparece como `0:09`; 10,73 s como `0:11`). Na tarefa, informar a duração exata e a arredondada para cima, junto com a miniatura esperada.
- **Modal "Defina seus reels do Facebook como públicos" (04/12/2026):** pode aparecer logo após `Compartilhar` no 1º Reel do dia, com `Ativar o compartilhamento` / `Agora não`. Tocar em **`Agora não`** (não compartilhamos no Facebook); o Reel publica normalmente. Não reapareceu no Reel seguinte.
- **Modal "Meta Verified" depois do upload (06/12/2026):** upsell "Melhore os resultados do seu próximo reel" com botão `Começar`. Fechar só com Voltar (fechou na 1ª); nunca tocar em `Começar` nem em nada de assinatura ou pagamento.
- **Voltar ao Instagram sem `-c android.intent.category.LAUNCHER` (06/12/2026):** com duas atividades de launcher o `monkey` abre o seletor "Abrir com" e o próximo toque cai nele. Usar `monkey -p com.instagram.android 1` sem categoria e tirar screenshot antes do próximo toque (a folha que estava aberta continua lá).
- **`uiautomator dump` falha no perfil e no feed** quando há animação (anel de story, balões); usar screenshot. Nas telas de composição ele funciona e mostra os 4 switches com `checked`.
- **Grade de Reels após publicar:** atualizar o perfil (pull-to-refresh) antes de conferir o Reel novo no topo. A grade principal tem cache próprio (07/12/2026): o refresh na aba Reels atualiza o contador, mas a grade só mostra o post novo com o refresh feito **na aba da grade**.
- **Depois de todo Voltar, refazer o `uiautomator dump` (07/12/2026):** a tela de composição rola ao voltar de "Mais opções" e um toque por coordenada fixa cai em outro item. Nunca reaproveitar coordenadas de antes do Voltar.
- **Sugestão de hashtag cobre o ✓ da legenda:** depois de colar, tocar no meio do texto, fechar o teclado com Voltar e só então tocar no ✓.
- **"Copiar link":** fica fora da tela, à direita, na fileira de baixo da folha de compartilhamento; rolar essa fileira (swipe 900→150) antes de procurar.
- **App em 07/12/2026:** carrossel com "Legenda única" (manter o padrão); os switches "Compartilhar também no…" ficam direto na composição do Reel; "Exibição do perfil" fica dentro de Público; "Sugestão de áudio" e os chips de música só sugerem (nada entra sem toque). Na 1ª abertura do Chrome pode aparecer a promo de "novo visual": "Não agora".
- **Encerrar o http.server:** o PID de `$!` pode ser o bash pai, e o python filho continua ouvindo. Subir com `exec python3 -m http.server …` ou pegar o PID real em `ss -ltnp`; nunca `pkill -f`.
- **Tela bloqueada em esperas longas:** não manter a tela acesa com tecla injetada (risco de segurança e de atrapalhar o André). Deixar bloquear, refazer o pré-voo antes do post e pedir ao gerente o desbloqueio.
- **Oscilação de cabo USB:** se `adb` retornar `device not found`, aguardar `3 s` e tentar 1 vez antes de reportar bloqueio.
- **Transferência de arquivos:** copiar para pasta temporária em `C:\Users\drelu\Downloads\...`, dar `adb push` para `/sdcard/Pictures/aitrus-ig/<album>/` ou `/sdcard/Movies/aitrus-ig/`, rodar `content call --uri content://media/external --method scan_volume --arg external_primary` e remover o staging.

## Carrossel em 4:5 e agendamento no app (validado em 08/12/2026)
- **Corte padrão do carrossel é 1:1:** com artes 1080×1350, o app corta ~135 px em cima e embaixo (some o rodapé "aitrus NN/NN" e às vezes o título). P06 e P08 saíram assim e foram refeitos. Correção: no álbum, tocar na imagem 01 (vai para a prévia), tocar em **"Alterar corte"** (`croptype_toggle_button`, canto inferior esquerdo da prévia) e só **depois** ligar a seleção múltipla; o formato da 1ª vale para todas. Checkpoint obrigatório: título e rodapé inteiros na prévia de cada imagem.
- **"+" → Post abre em "Recentes":** pode trazer foto pessoal na prévia (comprovante de Pix em 08/12). Nunca avançar dali; trocar antes para o álbum da rodada.
- **Agendar em vez de esperar o horário:** composição → Mais opções → Preferências de compartilhamento → **"Programar esse post/reel"**. O seletor só aceita ≥ agora + ~20 min (fora disso mantém o sugerido sem erro); o modo texto (teclado) fecha sem aplicar, usar o relógio por toques e conferir "Tue, Dec 8, H:MMPM GMT-03:00".
- **Aviso "Seu post foi programado… BRT" some em ~3 s:** capturar com rajada de prints logo após "Programar" e confirmar sempre na lista.
- **Lista "Conteúdo programado":** perfil → ≡ → Painel profissional → Ferramentas → Conteúdo programado (atalho: "+" → Reel → botão "Programado" no topo da galeria). O ⋮ de cada item permite Editar, Reagendar, Compartilhar agora ou Excluir (pede confirmação). Mídia agendada já subiu; ainda assim manter os arquivos no aparelho até o último sair.
- **Refazer um post publicado sem buraco na grade:** montar o novo até a tela final, abrir o antigo por intent (`am start -a VIEW -d https://www.instagram.com/p/<id>/ com.instagram.android`), excluir (≡ → Excluir mídia), voltar (a composição fica intacta) e compartilhar. Só com OK do André; o excluído fica 30 dias em "Sua atividade".
- **Duração na galeria:** em 08/12 apareceu truncada (45,4 s → `0:45`, 14,4 s → `0:14`), não arredondada para cima como em 04/12. Identificar pela miniatura + duração aproximada.
- **Celular é do André:** se outro app vier para a frente sozinho ou a tela navegar sem toque do agente, parar na hora, não tocar em nada e avisar o gerente. Print ou dump antes de **cada** toque, sem encadear toques às cegas.

## Evidências e fechamento obrigatório
- Salvar série numerada de prints das telas alteradas em `evidencias/` + `perfil-final.png` na pasta da sessão.
- Limpar `/data/local/tmp/ig*.png` e prints temporários de `Downloads`.
- Entregar `relatorio.md` com checklist `PASS/FAIL` por etapa + seção **Feedback Operacional** para o gerente retroalimentar este playbook.

## Seguir perfis (validado em 30/11/2026)
- Lista e ondas: `~/Projects/context/aitrus/negocios/instagram/perfis-para-seguir.md`.
- Abrir o perfil direto: `am start -a android.intent.action.VIEW -d https://www.instagram.com/_u/<handle>/ -p com.instagram.android`, esperar 4 s e confirmar o `<handle>` no topo pelo `uiautomator dump`.
- Depois de seguir, o botão vira `Seguindo` ou vem truncado como `Seguin…`: conferir por prefixo `Seguin`. A tela também mostra o carrossel "Sugestão para você" com botões `Seguir`, então "ainda há Seguir na tela" não quer dizer que falhou.
- Intervalo de 20 a 35 s entre um seguir e outro; conferir o contador `seguindo` no perfil ao final.
