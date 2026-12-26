"""Narration via Kokoro. python voice.py MODEL_DIR OUT_DIR"""
import sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
md, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
k = Kokoro(f'{md}/kokoro-v1.0.onnx', f'{md}/voices-v1.0.bin')
LINES = [('n1', 'In this town, nobody is allowed to stop moving.', .86), ('n2', 'They eat moving.', .80), ('n3', 'They even sleep, moving.', .80),
         ('n4', 'The new kid thought it was a joke.', .82), ('n5', 'So whatever you do...', .92), ('n6', "don't stop scrolling.", .88)]
v = k.get_voice_style('bm_george') * .7 + k.get_voice_style('bm_lewis') * .3
for n, t, s in LINES:
    a, sr = k.create(t, voice=v, speed=s, lang='en-gb')
    i = np.where(np.abs(a) > .01)[0]; a = a[max(0, i[0] - 400):i[-1] + 2400]
    sf.write(f'{out}/{n}.wav', a, sr); print(n, round(len(a) / sr, 2), sr)
