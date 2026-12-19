#!/usr/bin/env python3
"""Voix de Sélio : ajoute aux paquets audio les phrases qui n'y sont pas encore.
Usage : python3 tools/voice.py [--model DOSSIER] [--pack common] "Phrase 1." "Phrase 2 !" ...
Chaque phrase est découpée comme dans l'application (une entrée par phrase), identifiée par la même
empreinte (FNV-1a, base 36) puis synthétisée avec Piper ≥ 1.5 et le modèle fr_FR-siwis-medium,
réglage « petit et doux » validé le 14/11/2026. Les clips sont ajoutés à la fin de docs/audio/<pack>.mp3
et référencés dans docs/audio/<pack>.idx.json. Modèle non versionné (63 Mo) : voir README."""
import argparse, json, os, re, subprocess, tempfile, wave
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(R, 'docs', 'audio')
def nk(t): return re.sub(r'\s+', ' ', str(t).replace('’', "'")).strip()
def split(t): return [s for s in re.sub(r'([.!?…])\s+', r'\1|', nk(t)).split('|') if s]
def fnv(s):
    h = 2166136261
    for ch in s.encode('utf-16-le').decode('utf-16-le'):
        for unit in ([ord(ch)] if ord(ch) < 0x10000 else [0xD800 + ((ord(ch) - 0x10000) >> 10), 0xDC00 + ((ord(ch) - 0x10000) & 0x3FF)]):
            h ^= unit; h = (h * 16777619) & 0xFFFFFFFF
    return h
def b36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; s = ''
    while True:
        n, r = divmod(n, 36); s = d[r] + s
        if not n: return s
def vid(t): return 'v' + b36(fnv(nk(t)))
def known():
    ids = set()
    for f in os.listdir(A):
        if f.endswith('.idx.json'): ids |= set(json.load(open(os.path.join(A, f))))
    return ids
SAY_FIX = [(r'\bpuzzle(s?)\b', r'peuzle\1'), (r'\bdos\b', 'deau'), (r'\bkiwi(s?)\b', r'ki wi\1'), (r'\b6 hérissons\b', 'six-hérissons')]
def for_speech(t):
    for a, b in SAY_FIX: t = re.sub(a, b, t, flags=re.I if 'puzzle' in a or 'kiwi' in a else 0)
    return t
FILTER = ('silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
          'rubberband=pitch=1.2:formant=shifted,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=22050')
def synth(voice, cfg, text, out):
    from piper import SynthesisConfig
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, 'a.wav')
        with wave.open(w, 'wb') as wf:
            first = True
            for ch in voice.synthesize(text, syn_config=cfg):
                if first: wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(ch.sample_rate); first = False
                wf.writeframes(ch.audio_int16_bytes)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', w, '-af', FILTER, '-ac', '1', '-b:a', '24k', out], check=True)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--model', default=os.path.expanduser('~/voice/model'))
    ap.add_argument('--pack', default='common'); ap.add_argument('--only-list', action='store_true'); ap.add_argument('phrases', nargs='*')
    a = ap.parse_args()
    have = known(); todo = {}
    for p in a.phrases:
        for s in split(p):
            i = vid(s)
            if i not in have: todo[i] = s
    print(len(todo), 'phrase(s) à enregistrer'); [print(' ', i, t) for i, t in todo.items()]
    if a.only_list or not todo: raise SystemExit
    from piper import PiperVoice, SynthesisConfig
    voice = PiperVoice.load(os.path.join(a.model, 'fr_FR-siwis-medium.onnx'))
    cfg = SynthesisConfig(length_scale=1.15, noise_scale=0.75)
    pk = os.path.join(A, a.pack + '.mp3'); ix = os.path.join(A, a.pack + '.idx.json'); idx = json.load(open(ix))
    with tempfile.TemporaryDirectory() as td:
        for i, t in todo.items():
            o = os.path.join(td, i + '.mp3'); synth(voice, cfg, for_speech(t), o)
            data = open(o, 'rb').read(); off = os.path.getsize(pk)
            with open(pk, 'ab') as f: f.write(data)
            idx[i] = [off, len(data)]
    json.dump(idx, open(ix, 'w'), separators=(',', ':'))
    print('ajouté au paquet', a.pack)
