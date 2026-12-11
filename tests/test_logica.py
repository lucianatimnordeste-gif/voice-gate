import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import conferir_voz as c

ROT = "Hoje vamos aprender a usar o Scratch para criar um jogo simples com o gato."

def test_aprova_fala_certa():
    r = c.confere(5.5, ROT, "hoje vamos aprender a usar o scratch para criar um jogo simples com o gato")
    assert r["aprovado"], r

def test_ignora_acento_e_pontuacao():
    assert c.normaliza("Olá, Mundo!") == ["ola", "mundo"]

def test_reprova_instrucao_lida_em_voz_alta():
    lido = "fale em tom animado e alegre hoje vamos aprender a usar o scratch para criar um jogo simples com o gato"
    r = c.confere(5.0, ROT, lido)
    assert not r["aprovado"] and any("a mais" in m for m in r["motivos"]), r

def test_reprova_duracao_anomala():
    r = c.confere(61, ROT, "hoje vamos aprender a usar o scratch para criar um jogo simples com o gato")
    assert not r["aprovado"] and any("duração" in m for m in r["motivos"]), r

def test_reprova_palavra_faltando():
    r = c.confere(3.0, ROT, "hoje vamos usar para jogo gato")
    assert not r["aprovado"]

def test_dicionario_aceita_pronuncia_combinada():
    r = c.confere(5.5, ROT, "hoje vamos aprender a usar o escratch para criar um jogo simples com o gato",
                  dic={"Scratch": ["escratch"]})
    assert r["aprovado"], r

def test_sem_dicionario_pronuncia_diferente_reduz_cobertura():
    c1 = c.compara(ROT, "hoje vamos aprender a usar o escratch para criar um jogo simples com o gato")
    assert c1["faltando"] == ["scratch"] and c1["trocas"] == [("scratch", "escratch")] and c1["extras"] == []

def test_tom():
    assert c.compara_tom(dict(tom=200, entonacao=3), dict(tom=205, entonacao=3.1)) == []
    assert c.compara_tom(dict(tom=200, entonacao=3), dict(tom=140, entonacao=3)) == ["tom"]

def test_cli_com_audio_gerado(tmp_path, monkeypatch):
    import subprocess
    wav = str(tmp_path / "a.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=200:duration=5.2", wav], check=True)
    rot = tmp_path / "r.txt"; rot.write_text(ROT, encoding="utf8")
    monkeypatch.setattr(c, "transcreve", lambda *a, **k: "hoje vamos aprender a usar o scratch para criar um jogo simples com o gato")
    monkeypatch.setattr(sys, "argv", ["x", wav, str(rot)])
    try:
        c.main()
    except SystemExit as e:
        assert e.code == 0
    monkeypatch.setattr(c, "transcreve", lambda *a, **k: "ola")
    try:
        c.main()
    except SystemExit as e:
        assert e.code == 1

def test_copia_da_skill_igual_ao_original():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    a = open(os.path.join(base, "conferir_voz.py"), "rb").read()
    b = open(os.path.join(base, "skill", "voice-gate", "scripts", "conferir_voz.py"), "rb").read()
    assert a == b, "a cópia da skill ficou diferente do original: copie conferir_voz.py para skill/voice-gate/scripts/"
