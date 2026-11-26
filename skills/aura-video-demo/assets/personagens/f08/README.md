# F08 · pacote da personagem

Personagem recorrente dos vídeos da aitrus: compradora de farmácia (~30 anos), trança lateral sobre o
**ombro esquerdo**, argolas douradas, blusa **azul 700 `#1f4677`** (escala da marca), calça
azul-marinho e sapatilha preta. Sem logo na roupa: ela fala como cliente, de igual para igual.
Escolhida no casting `../mosaico-mulheres.png` (célula F08); cor da blusa aprovada pelo Andre em
23/11/2026 (opção A; histórico em `historico/variacoes-cor/`).

| Arquivo | Para quê |
|---|---|
| `referencia.png` | **Fonte da identidade.** Foto no balcão (16:9). É a imagem do Avatar 6 da HeyGen (cópia em `aura-video-demo/assets/f08.jpg`). |
| `folha-rosto.png`, `folha-corpo.png` | Visão geral (8 ângulos de rosto; 8 de corpo e pose). Para conferir consistência e como 2ª referência. |
| `angulos/*.png` | Cada ângulo/pose sozinho, ~1232×1536 (rosto/meio corpo) ou 1024×1536 (corpo inteiro). Referências para modelos de vídeo e imagem. |
| `conferencia-angulos.jpg` | Os 16 lado a lado. |
| `prompts/*.txt` | Pedido de cada imagem (modelo `openai/gpt-image-2.6-sunburst`, qualidade alta). |
| `historico/` | Versões descartadas (blusa verde, primeiro modelo, perfis invertidos). Não usar. |

## Qual usar

- **Avatar falando (HeyGen Avatar 6):** uma imagem só, `referencia.png` (`demo f08`).
- **Cena nova com ela** (outra pose, outro lugar da farmácia): gerar a imagem com
  `gpt-image-2.6-sunburst` passando `referencia.png` + a folha ou os ângulos mais próximos da pose em
  `input_references` (aceita até 16), e animar com `frame_images` (quadro inicial) num modelo de vídeo
  (Veo 3.1, Kling, Seedance, Wan 3.0).
- **Vídeo por referência** (`input_references` no `/api/v1/videos`): `referencia.png` +
  `frente.png` + `tres-quartos-*.png` + o corpo inteiro que a cena pede.

## Regras ao gerar

- Sempre `referencia.png` como primeira referência; descrever a mesma roupa e a cor `#1f4677`.
- Trança fisicamente coerente: virada para a esquerda de quem assiste → lado esquerdo dela para a
  câmera → trança visível na frente do ombro; virada para a direita → trança escondida atrás; de
  costas, a trança sai da nuca e passa pelo ombro esquerdo (esquerda da imagem), nunca no meio das
  costas. (O primeiro lote saiu com os perfis espelhados por esse motivo.)
- Fundo neutro nas referências; o cenário entra na cena, não na referência.
- Custos de 23/11/2026: folha ~US$ 0,055; ângulo solto ~US$ 0,07.
