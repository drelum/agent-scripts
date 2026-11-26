# Licenças dos sons dos vídeos de novidade

Todo arquivo em `som/` precisa de uma linha aqui antes de entrar num vídeo publicado. O script
`aura-novidades-video` recusa trilha sem este arquivo. Registrar origem, licença ou plano vigente na
data da geração, e o que ainda falta para o uso comercial em `novidades.aitrus.com.br`.

| Arquivo | Uso | Origem | Licença / plano | Data | Situação |
|---|---|---|---|---|---|
| `logo.wav` | logo sonoro (abertura e encerramento) | ElevenLabs Sound Effects, `eleven_text_to_sound_v2`, candidato `candidatos/logo-04.mp3`, normalizado (alvo -16 LUFS; medido -17 LUFS, -1,5 dBTP) | gerado no plano **Starter** da conta Aitrus: licença comercial para fala e música | 02/09/2026 | escolhido o 04 pelo Andre em 02/09/2026; `candidatos/logo-01.mp3` preserva o escolhido anterior, gerado no plano Free e não publicável comercialmente |
| `trilha.mp3` | trilha da demonstração (loop) | ElevenLabs Music `music_v2`, `candidatos/trilha-03.mp3` (violão, Rhodes, vassourinhas, 96 BPM; prompt em `candidatos/PROMPTS.md`), silêncio das pontas cortado e normalizado a -16 LUFS | plano **Starter** da conta Aitrus: licença comercial para música | 02/09/2026 | escolhida pelo Andre em 02/09/2026; coberta pelo plano Starter |

Regras:

- Uma trilha da marca para todos os vídeos, em loop, com licença registrada; nunca uma trilha por vídeo.
- Faixas de biblioteca: guardar o link da faixa, o nome da licença (por exemplo, Pixabay Content License, CC0) e a data do download.
- Ao trocar de plano ou de faixa, atualizar a linha correspondente; não apagar o histórico.
