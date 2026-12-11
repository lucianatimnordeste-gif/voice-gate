Português: [README.pt-BR.md](README.pt-BR.md) | English

# voice-gate

Checks that an AI-generated voice (TTS) said what the script says, before the audio reaches the people who will listen to it.

It came from a real failure: a voice model read the style instruction in the prompt aloud together with the script, and the audio came out at 61 seconds, far longer than the other versions. The rule became a mandatory gate: no audio is approved until its transcription has been checked against the script.

## What it does

- Measures the audio duration and compares it with what the script length predicts.
- Transcribes the audio back to text (Whisper, running on your own computer).
- Compares the transcription with the script, word by word.
- Flags missing words and extra words (the classic sign that the voice read an instruction aloud).
- Optional: compares the tone with a reference voice you have already approved.
- Approves or rejects (exit code 0 or 1) and says why.

It never plays sound: it only reads the file.

## Install and use

You need Python 3.9+ and ffmpeg installed.

```
git clone https://github.com/lucianatimnordeste-gif/voice-gate
cd voice-gate
pip install -r requirements.txt
python conferir_voz.py audio.mp3 exemplos/roteiro.txt
```

The first time, Whisper downloads its model (about 500 MB for `small`). Once the model is downloaded, checking works offline.

With a pronunciation dictionary (spoken forms you accept for a written term) and a reference voice:

```
pip install librosa
python conferir_voz.py audio.mp3 roteiro.txt --dic exemplos/pronuncia.json --ref referencia.mp3
```

## Use it with Claude (no terminal)

The skill is ready in one file: `voice-gate-skill.zip`, at the root of this repository (click the file, then Download).

- **Claude in the browser or the desktop app:** open Customize > Skills, click + Add and upload the ZIP. "Code execution and file creation" must be turned on in Settings > Capabilities.
- **Claude Code:** unzip the file and put the `voice-gate` folder inside `~/.claude/skills/`.

Then, when you produce voice, ask: "check every audio with voice-gate before approving it." The skill is the gate in the loop: generate the audio, check it; if it is rejected, generate it again (it stops after 3 rejections in a row and shows the reason). The voice tool you already use generates the audio; the skill only checks it.

Note: the first time you run a check, Whisper downloads a model from the internet. If your Claude environment cannot reach that download (some chat environments cannot), use Claude Code or the desktop app on your own computer.

## Test it

```
pip install pytest
python -m pytest tests
```

The logic tests run without Whisper and without real audio.

There is also an end-to-end test with real audio (voice and transcription generated on your computer, no sound played and no account needed): `tests/e2e_audio_real.py`, with the setup explained at the top of the file. It checks three cases: a faithful audio (approved), an audio that read the instruction aloud (rejected) and an audio with missing parts (rejected).

## Limits (read before you rely on it)

- Checking by transcription finds wrong text, extra words read aloud and odd durations. It does not judge whether the voice sounds natural, or its emotion.
- Whisper makes mistakes too. Rare words and English terms can show up swapped in the transcription even when the voice is right: use the pronunciation dictionary.
- The thresholds (85% coverage, a block of 3 or more added words, duration between half and one and a half times the expected value) are starting points. Calibrate the speaking rate of your voice with `--palavras-por-segundo`.
- A small Whisper model can hear "Scratch" as "skate". That is a transcription error, not a voice error: add the heard form to the pronunciation dictionary.
- Transcribing back and comparing is a well-known technique. Here it is ready to use, packaged with a skill for Claude.

## How it was built

Luciana Silva identified the failure, defined the acceptance criteria (a transcription faithful to the script, with duration and tone within tolerance) and designed the check as a mandatory gate in the voice pipeline of Migo, a voice tutor for children. She directs the multi-agent system that implements and tests each step, and it is this gate that decides what goes to production.

## License

MIT.
