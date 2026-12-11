[English](README.md) | Português

# voice-gate

Confere se uma voz gerada por IA (TTS) falou **o que o roteiro manda**, antes de o áudio chegar a quem vai ouvir.

Nasceu de um erro real: um modelo de voz leu a instrução do prompt junto com o roteiro, e o áudio saiu com 61 segundos, muito acima das outras versões. A regra virou um portão obrigatório: nenhum áudio é aprovado sem a transcrição conferida contra o roteiro.

## O que ele faz

1. mede a duração do áudio e compara com o esperado para o tamanho do roteiro;
2. transcreve o áudio de volta em texto (Whisper, rodando no seu computador);
3. compara a transcrição com o roteiro, palavra por palavra;
4. aponta palavras que faltaram e palavras a mais (sinal clássico de a voz ter lido uma instrução);
5. opcional: compara o tom com uma voz de referência que você já aprovou;
6. aprova ou reprova (código de saída 0 ou 1), dizendo o motivo.

Ele **não toca som**: só lê o arquivo.

## Instalar e usar

Precisa de Python 3.9+ e do `ffmpeg` instalado.

```
git clone https://github.com/lucianatimnordeste-gif/voice-gate
cd voice-gate
pip install -r requirements.txt
python conferir_voz.py audio.mp3 exemplos/roteiro.txt
```

Na primeira vez o Whisper baixa o modelo (uns 500 MB para o `small`). Depois de baixado o modelo, a conferência roda sem internet.

Com dicionário de pronúncia (formas faladas que você aceita para um termo escrito) e voz de referência:

```
pip install librosa
python conferir_voz.py audio.mp3 roteiro.txt --dic exemplos/pronuncia.json --ref referencia.mp3
```

## Usar com o Claude (sem terminal)

A skill vem pronta em um arquivo: `voice-gate-skill.zip`, na página do repositório no GitHub (clique no arquivo e depois em Download).

- **Claude no navegador ou no aplicativo de computador:** abra Customize > Skills, clique em + Add e envie o ZIP. Precisa de "Code execution and file creation" ligado em Settings > Capabilities.
- **Claude Code:** descompacte o ZIP e coloque a pasta `voice-gate` dentro de `~/.claude/skills/`.

Depois é só pedir, ao produzir voz: "confira cada áudio com o voice-gate antes de aprovar". A skill é o portão do ciclo: gerou o áudio, confere; reprovou, gera de novo (para depois de 3 reprovações e mostra o motivo). Quem gera o áudio é a ferramenta de voz que você já usa; a skill só confere.

Aviso: na primeira conferência o Whisper baixa um modelo da internet. Onde o Claude roda sem acesso a esse download (alguns ambientes de chat), use o Claude Code ou o aplicativo no seu computador.

## Testar a lógica

```
pip install pytest
python -m pytest tests
```

Os testes da lógica rodam sem Whisper e sem áudio real.

Teste com áudio de verdade (voz e transcrição geradas no seu computador, sem som e sem conta): `tests/e2e_audio_real.py`, com o preparo explicado no começo do arquivo. Ele confere três casos: áudio fiel (aprova), áudio que leu a instrução junto (reprova) e áudio com partes faltando (reprova).

## Limites (leia antes de confiar)

- Conferir por transcrição acha texto errado, palavra lida a mais e duração estranha. **Não** julga se a voz soa natural nem emoção.
- O Whisper também erra. Palavras raras e termos em inglês podem aparecer trocados na transcrição mesmo com a voz certa: use o dicionário de pronúncia.
- Os limites (85% de cobertura, bloco de 3 ou mais palavras acrescentadas, duração entre metade e uma vez e meia o esperado) são pontos de partida. Calibre o ritmo da sua voz com `--palavras-por-segundo`.
- Um modelo pequeno do Whisper pode ouvir "Scratch" como "skate". Isso é erro da transcrição, não da voz: acrescente a forma ouvida ao dicionário de pronúncia.
- A técnica de transcrever de volta e comparar é conhecida na área. Aqui ela está pronta para usar e embalada com uma skill para o Claude.

## Como foi feito

Luciana Silva identificou a falha, definiu o critério de aceitação (transcrição fiel ao roteiro, duração e tom dentro da tolerância) e projetou a conferência como portão obrigatório do pipeline de voz do Migo. Ela dirige o sistema multiagente que implementa e testa cada etapa, e é esse portão que decide o que vai para produção.

## Baixar a skill

A skill para o Claude está pronta no arquivo `voice-gate-skill.zip`, na raiz deste repositório, e o código dela está na pasta `skill/voice-gate`. Siga a seção "Usar com o Claude" acima.

## Licença

MIT.
