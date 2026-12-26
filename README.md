# Project-building

## "Don't Stop Moving": 30 s vertical animated short

Everything is made in code: models, rigs, animation, shaders, music and foley.

| File | What it holds |
| --- | --- |
| `src/core.py` | Modelling toolkit, plastic / stone / fog shaders, sky, camera |
| `src/characters.py` | Jointed blocky characters, wardrobe, hair, faces, gaits |
| `src/town.py`, `src/interiors.py` | Town, square, bus; shop, dining room, bedroom |
| `src/shots.py` | The 12 shots: staging, acting, camera moves |
| `src/voice.py`, `src/audio.py` | Narration (Kokoro TTS); synthesised music box and sound effects |
| `src/render.py`, `src/finish.sh` | Frame renderer (Blender Cycles); grade and encode |

Rebuild (Python 3.13, `pip install bpy==5.3.1 kokoro-onnx soundfile scipy`, plus ffmpeg and the
Kokoro v1.0 model files from the kokoro-onnx GitHub releases), from `src/`:

    python render.py frames            # resumable; add shot names (s1,s3b) to render a subset
    python voice.py MODEL_DIR vo && python audio.py vo mix.wav
    ./finish.sh frames mix.wav ../dont_stop_moving.mp4
