---
name: voice-gate
description: Portão de qualidade para voz de IA (TTS): depois de gerar cada áudio, confere se ele fala o que o roteiro manda. Reprovou, gera de novo. Use ao produzir narração ou aula em voz sintética.
---

# Voice gate: conferir a voz durante a produção

Esta skill é o portão da produção de voz. Ela não gera o áudio: quem gera é a ferramenta de voz que o usuário já usa. A skill confere cada áudio gerado, contra o roteiro, antes de ele ser aprovado.

## Quando usar
Sempre que for gerar uma narração ou aula em voz sintética, a cada áudio gerado, antes de aprovar ou publicar.

## O ciclo
1. Guarde o roteiro exato em um arquivo `.txt`.
2. Gere o áudio com a ferramenta de voz do usuário.
3. Confira: `python scripts/conferir_voz.py audio.mp3 roteiro.txt` (acrescente `--dic exemplos/pronuncia.json` se houver termos com pronúncia combinada, e `--ref referencia.mp3` para comparar o tom).
4. Leia o resultado:
   - `APROVADO`: o áudio pode seguir.
   - `REPROVADO`: gere o áudio de novo e confira de novo. Depois de 3 reprovações seguidas, pare e mostre ao usuário os motivos (palavras que faltaram, palavras a mais, duração, tom). Nunca aprove um áudio reprovado.
5. Se uma palavra for reprovada só por causa da pronúncia combinada (por exemplo "escratch"), proponha acrescentá-la ao dicionário, com o aval do usuário.

## Primeira vez
Precisa de Python 3.9+ e `ffmpeg`. Rode `pip install -r requirements.txt` uma vez. Na primeira conferência o Whisper baixa o modelo de transcrição; é preciso acesso à internet nessa hora.

## Regras
- Nunca toque o áudio; a ferramenta só lê o arquivo.
- A ferramenta não julga se a voz soa natural: diga isso se o usuário perguntar.
- Não envie áudio, roteiro nem dados de crianças para fora do computador do usuário.
