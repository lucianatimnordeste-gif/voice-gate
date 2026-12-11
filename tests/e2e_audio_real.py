"""Teste de ponta a ponta com ÁUDIO DE VERDADE, sem tocar som e sem conta em nenhum serviço.
Gera voz em português (Piper) e transcreve de volta (Whisper base), os dois via sherpa-onnx, e confere 3 casos:
áudio fiel ao roteiro (deve APROVAR), áudio que leu a instrução junto (deve REPROVAR) e áudio com partes faltando (deve REPROVAR).
Preparo (uma vez, na pasta onde vai rodar):
  pip install "sherpa-onnx==1.12.40" soundfile numpy
  baixar e descompactar, de https://github.com/k2-fsa/sherpa-onnx/releases :
    asr-models/sherpa-onnx-whisper-base.tar.bz2  e  tts-models/vits-piper-pt_BR-faber-medium.tar.bz2
Rodar:  python tests/e2e_audio_real.py
"""
import sys, wave, numpy as np, sherpa_onnx, soundfile as sf
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import conferir_voz as c
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model="vits-piper-pt_BR-faber-medium/pt_BR-faber-medium.onnx",
    tokens="vits-piper-pt_BR-faber-medium/tokens.txt", data_dir="vits-piper-pt_BR-faber-medium/espeak-ng-data"), num_threads=2)))
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder="sherpa-onnx-whisper-base/base-encoder.int8.onnx",
    decoder="sherpa-onnx-whisper-base/base-decoder.int8.onnx", tokens="sherpa-onnx-whisper-base/base-tokens.txt", language="pt", num_threads=2)
def fala(texto, arq):
    a = tts.generate(texto, sid=0, speed=1.0); sf.write(arq, np.array(a.samples, dtype="float32"), int(a.sample_rate)); return arq
def ouve(arq):
    x, sr = sf.read(arq, dtype="float32"); s = rec.create_stream(); s.accept_waveform(sr, x); rec.decode_stream(s); return s.result.text
ROT = "Hoje vamos aprender a usar o Scratch para criar um jogo simples com o gato."
casos = {
  "certo": ROT,
  "instrucao_lida": "Fale em tom animado e alegre. " + ROT,   # o áudio "leu a instrução"
  "faltando": "Hoje vamos aprender a criar um jogo.",          # roteiro diferente do áudio abaixo
}
a1 = fala(ROT, "certo.wav"); a2 = fala(casos["instrucao_lida"], "instrucao.wav"); a3 = fala("Hoje vamos aprender a criar um jogo.", "curto.wav")
for nome, arq in (("áudio fiel ao roteiro", a1), ("áudio que leu a instrução junto", a2), ("áudio com partes faltando", a3)):
    t = ouve(arq); r = c.confere(c.duracao(arq), ROT, t, dic={"Scratch": ["escratch", "iscratch", "scat", "skate"]})
    print(("APROVADO " if r["aprovado"] else "REPROVADO"), nome, "| transcreveu:", t.strip()[:90]); [print("   -", m) for m in r["motivos"]]
