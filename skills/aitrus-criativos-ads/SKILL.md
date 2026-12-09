---
name: aitrus-criativos-ads
description: "Criar e evoluir criativos de mídia paga da aitrus (Meta Ads / Facebook / Instagram): imagens 4:5 e vídeos curtos 9:16 (realismo, ilustração editorial e motion em Remotion delegado ao Claude), com padrão visual oficial, auditoria crítica no papel do comprador e retroalimentação contínua pelo que converte mais."
---

# aitrus · Criativos de Mídia Paga (Meta Ads)

Skill leve para produzir anúncios de performance (imagens e vídeos curtos) sem engessar direção criativa. Foco em **farmácias independentes** e **grupos econômicos pequenos** (marca somente **aitrus**).

Ler `referencias/aprendizados-conversao.md` **antes de propor a grade** de qualquer nova bateria: ali ficam os formatos, ganchos e estilos que mais converteram nas rodadas anteriores.

## Direção mínima (o que não negociar)

- **Marca e voz:** seguir `~/Projects/context/aitrus/marca/tokens.json` (v2.3.0: `noite #0e1a2b`, `azul #316ab8`, `azul-noite #8bb0e0`, `papel #f5f7fa`, `grafite #22313f`, `positivo #0e7a52`, `alerta #b42318`), fontes `Archivo` (800) e `DM Sans`, e `#nao-afirmar` em `aitrus/marca/index.html`.
- **Restrições duras de copy/visual:**
  - Sempre **aitrus** (minúsculo no visual; `Aitrus` no texto enviado ao TTS para pronúncia correta). Nunca *Aura*, nunca *Otimiza*.
  - Sempre **"a grande rede"** (nunca citar nomes de redes concorrentes).
  - Nunca falar de **precificação** como funcionalidade; **análise de preços das farmácias concorrentes online** é permitida, mas **sem mencionar iFood**.
  - Nunca afirmar **"tempo real"**, **"compra sozinha sem aprovação"** ou números sem fonte; telas simuladas trazem nota discreta **`Dados ilustrativos`**.
  - Vocabulário de balcão: sempre **farmácia**; evitar estrangeirismos (`dashboard`, `SKU`, `EAN`, `brick`, `multi-loja`, `feature`, `status`, `setup`, `PDV`).
  - Sem botão falso na arte (o CTA é nativo do Meta Ads).
- **Logo oficial v1.1 sempre em pós-produção** (`aitrus/marca/logo/aitrus-noite.png|svg`, `aitrus-cor.png|svg`): nunca pedir para IA desenhar texto, UI ou logo.

## Pipeline técnico validado

1. **Segredos (OpenRouter + ElevenLabs):**
   ```bash
   infisical run --silent --recursive --project-config-dir /home/drelu/Projects/painel -- <comando>
   ```
2. **Imagens (padrão Feed `4:5` `1080×1350`; adaptar vencedoras para `9:16` quando fizer sentido):**
   - IA gera apenas a fotografia realista ou ilustração editorial **sem texto e sem logo**, com área limpa para tipografia.
   - **Padrão (André, 09/12/2026):** Nano Banana 3 no Google Flow, 2K, 0 crédito (skill `google-flow`: `flow.py imagem --formato 4:5` ou `9:16`).
   - **Sunburst só com pedido explícito** do André de "alta definição" ou "alta precisão" (ou o Sunburst pelo nome): `openai/gpt-image-2.6-sunburst` (`quality=high`) pelo OpenRouter. Flare só se ele pedir.
   - Composição em Pillow (`tokens.json`, `Archivo 800`, `DM Sans` selecionando eixos `b"Weight"` e `b"Optical"` pelo nome, logo oficial v1.1, gradiente smoothstep garantindo contraste AAA atrás do texto, cartões UI desenhados em código quando houver tela).
3. **Áudio e legendas dos vídeos (`9:16`, `1080×1920`, `30 fps`, alvo `18–25 s`):**
   - Locução ElevenLabs `eleven_v4`: **Victor** (`YNOujSUmHtgN6anjqXPf`, dor/grande rede) e **Betina** (`RqO9a86p7KIlAA8RMw0I`, funcionalidades/clareza).
   - Mix com trilha suave (`sidechaincompress`) + `logo.wav` no fecho, normalizado a **`−16 ± 1,5 LUFS`**.
   - Legenda queimada obrigatória para feed mudo: `DM Sans 700`, caixa `rgba(14,26,43,0.84)` arredondada, até 2 linhas curtas na zona segura inferior (`~21%` acima da base), nunca no fecho; validar que **zero palavras foram truncadas**.
4. **Vídeos Motion (`9:16`, Remotion):**
   - Delegar ao **Claude via Herdr** (`orquestrar-sessoes`), entregando `src/timelines.json`, áudios master, tokens, fontes e logos prontos (reaproveitando `node_modules` de um estúdio Remotion existente para zero tempo de instalação).
   - Exigir: Frame 0 preenchido, safe zones Reels (topo `≥150 px`, direita `≥130 px`, base UI `≥420 px`), folha de contato `5×4` inspecionada visualmente com `Read` antes da entrega.
5. **Vídeos Realistas / Ilustrados (`9:16`, Flow: Nano Banana 3 + Omni 1.2 Flash):**
   - Quadro-chave `9:16` sem texto no Nano Banana 3 (Flow, 2K; Sunburst só com pedido explícito de alta definição/precisão) → animação no Omni 1.2 Flash do Flow, **720p** (`flow.py video --inicio-arquivo quadro.jpg --direitos-ok --segundos N --max-creditos 3×N`), clipes de até 10 s. Nunca 1080p/4K.
   - Antes do lote: mostrar ao André segundos e créditos e esperar o OK. O áudio do Omni sai baixo e varia: normalizar na mixagem.
   - Renderizar legendas e overlay topo em **Pillow** (evitar `libass` padrão que desalinha em `9:16`) + fecho oficial vertical em `noite` (`#0e1a2b`, logo v1.1, *"Compra no ponto."*, `aitrus.com.br`).

## Revisão crítica e ciclo de conversão

- **Neon: uma rodada só de revisão por peça** (decisão do André, 09/12/2026). Aplicar o que fizer sentido, descartar o que contrarie regra do André (ex.: logo no canto superior direito) e entregar; a versão ajustada não volta ao Neon. Daí em diante, quem revisa é o André.

- **Antes de finalizar:** abrir todas as folhas de contato (`Read`) e julgar no papel de um dono de farmácia rolando o feed no celular às 21h (o gancho para o scroll em 2 s? a dor é real? dá para ler sem esforço? alguma expressão/cena contradiz a headline?). Corrigir antes de promover para Sunburst/1080p.
- **Entrega:** reunir tudo pronto para upload numa pasta `prontas-para-meta/` (`imagens-4x5/`, `videos-9x16/`, `copys-anuncios-meta.md`, `galeria.html`).
- **Retroalimentação:** após cada rodada paga (Meta Ads + CRM), atualizar `referencias/aprendizados-conversao.md` com o que converteu, o que morreu e os novos testes priorizados. Referência da 1ª bateria completa: `~/Projects/context/output/campanhas-pagas-meta-2026-11/`.
