#!/usr/bin/env python3
"""conferir_voz: confere se um áudio de voz (TTS) falou o que o roteiro manda.

Passos: mede a duração, transcreve o áudio de volta (Whisper), compara palavra a palavra
com o roteiro e, se você passar uma voz de referência, compara o tom. Se algo sair da
tolerância, reprova (código de saída 1). Nunca toca som: lê o arquivo.

Uso:
  python conferir_voz.py audio.mp3 roteiro.txt
  python conferir_voz.py audio.mp3 roteiro.txt --dic pronuncia.json --ref referencia.mp3
"""
import argparse, difflib, json, re, subprocess, sys, unicodedata

PALAVRAS_POR_SEGUNDO = 3.0  # ritmo médio de narração em português; ajuste com --palavras-por-segundo


def normaliza(texto):
    t = unicodedata.normalize("NFD", texto.lower())
    t = re.sub(r"[̀-ͯ]", "", t)
    return re.findall(r"[a-z0-9]+", t)


def aplica_dicionario(palavras, dic):
    """dic: {"scratch": ["escratch", "iscratch"]}: formas faladas aceitas viram a palavra escrita."""
    volta = {}
    for escrita, falas in (dic or {}).items():
        for f in falas:
            volta[normaliza(f)[0] if normaliza(f) else f] = normaliza(escrita)[0]
    return [volta.get(p, p) for p in palavras]


def compara(roteiro, transcricao, dic=None):
    esperado = normaliza(roteiro)
    obtido = aplica_dicionario(normaliza(transcricao), dic)
    sm = difflib.SequenceMatcher(a=esperado, b=obtido, autojunk=False)
    iguais = sum(b.size for b in sm.get_matching_blocks())
    faltando, extras, trocas, maior_bloco = [], [], [], 0
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "delete":
            faltando += esperado[a1:a2]
        elif op == "replace":
            faltando += esperado[a1:a2]; trocas.append((" ".join(esperado[a1:a2]), " ".join(obtido[b1:b2])))
        elif op == "insert":
            extras += obtido[b1:b2]; maior_bloco = max(maior_bloco, b2 - b1)
    # palavras ACRESCENTADAS (não trocadas): é a marca de a voz ter lido uma instrução junto
    return dict(
        cobertura=iguais / max(1, len(esperado)),
        extras_proporcao=len(extras) / max(1, len(esperado)),
        maior_bloco_extra=maior_bloco, trocas=trocas,
        faltando=faltando, extras=extras, palavras_roteiro=len(esperado),
    )


def duracao(arquivo):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", arquivo], capture_output=True, text=True)
    return float(r.stdout.strip())


def transcreve(arquivo, modelo="small", idioma="pt"):
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", arquivo, "-f", "s16le",
                          "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    seg, _ = WhisperModel(modelo, device="cpu", compute_type="int8").transcribe(audio, language=idioma)
    return " ".join(s.text for s in seg)


def mede_tom(arquivo):
    import numpy as np, librosa
    y, sr = librosa.load(arquivo, sr=22050, mono=True)
    f0, _, _ = librosa.pyin(y, fmin=70, fmax=500, sr=sr, frame_length=1024)
    f0 = f0[~np.isnan(f0)]
    return dict(tom=float(np.median(f0)), entonacao=float(np.std(12 * np.log2(f0 / np.median(f0)))))


def compara_tom(ref, novo, tol_tom=0.15, tol_entonacao=1.0):
    """Tom: diferença relativa máxima. Entonação: diferença máxima em semitons (fala viva varia ~2 a 4)."""
    falhas = []
    if abs(novo["tom"] - ref["tom"]) / ref["tom"] > tol_tom:
        falhas.append("tom")
    if abs(novo["entonacao"] - ref["entonacao"]) > tol_entonacao:
        falhas.append("entonacao")
    return falhas


def confere(duracao_s, roteiro, transcricao, dic=None, min_cobertura=0.85,
            max_extras=0.15, bloco_extra=3, tol_duracao=0.5, tom_falhas=None,
           palavras_por_segundo=None):
    esperado_s = len(normaliza(roteiro)) / (palavras_por_segundo or PALAVRAS_POR_SEGUNDO)
    razao = duracao_s / max(esperado_s, 0.1)
    c = compara(roteiro, transcricao, dic)
    motivos = []
    if c["cobertura"] < min_cobertura:
        motivos.append(f"cobertura {c['cobertura']:.0%} abaixo de {min_cobertura:.0%} (faltou: {' '.join(c['faltando'][:10])})")
    if c["extras_proporcao"] > max_extras or c["maior_bloco_extra"] >= bloco_extra:
        motivos.append(f"palavras a mais: {' '.join(c['extras'][:10])} (a voz pode ter lido instrução)")
    if abs(razao - 1) > tol_duracao:
        motivos.append(f"duração {duracao_s:.0f}s fora do esperado (~{esperado_s:.0f}s)")
    if tom_falhas:
        motivos.append("tom diferente da referência: " + ", ".join(tom_falhas))
    return dict(aprovado=not motivos, motivos=motivos, cobertura=c["cobertura"], duracao=duracao_s, esperado=esperado_s)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio"); ap.add_argument("roteiro")
    ap.add_argument("--dic", help="JSON com formas faladas aceitas por termo")
    ap.add_argument("--ref", help="áudio de referência aprovado (compara o tom; precisa de librosa)")
    ap.add_argument("--palavras-por-segundo", type=float, help="ritmo da sua voz; calibre com um áudio aprovado")
    ap.add_argument("--modelo", default="small"); ap.add_argument("--idioma", default="pt")
    a = ap.parse_args()
    import os, shutil
    for nome, caminho in (("áudio", a.audio), ("roteiro", a.roteiro)):
        if not os.path.isfile(caminho):
            print(f"ERRO: não achei o arquivo de {nome}: {caminho}"); sys.exit(2)
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("ERRO: o ffmpeg não está instalado. Instale o ffmpeg e rode de novo."); sys.exit(2)
    roteiro = open(a.roteiro, encoding="utf8").read()
    dic = json.load(open(a.dic, encoding="utf8")) if a.dic else None
    trans = transcreve(a.audio, a.modelo, a.idioma)
    tf = compara_tom(mede_tom(a.ref), mede_tom(a.audio)) if a.ref else None
    r = confere(duracao(a.audio), roteiro, trans, dic, tom_falhas=tf, palavras_por_segundo=a.palavras_por_segundo)
    print("APROVADO" if r["aprovado"] else "REPROVADO", f"| cobertura {r['cobertura']:.0%} | {r['duracao']:.0f}s (esperado ~{r['esperado']:.0f}s)")
    for m in r["motivos"]:
        print(" -", m)
    sys.exit(0 if r["aprovado"] else 1)


if __name__ == "__main__":
    main()
