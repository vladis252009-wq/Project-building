"""python render.py OUTDIR [shots,comma] [--test f1,f2] : renders film frames as 00000.png ..."""
import sys, os, time
from shots import *


def settings(w=720, h=1280, spp=8):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles
    c.samples = spp; c.use_denoising = True; c.denoising_quality = 'FAST'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = int(os.environ.get('PCT', 100)); r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 30
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Punchy'; v.exposure = .35


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    want = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'all' else [n for n, _, _ in SHOTS]
    test = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
    for name, fn, first in SHOTS:
        if name not in want: continue
        n0 = len(os.listdir(out)); reset(); Char.cache.clear(); settings(); n, up = fn(); s = bpy.context.scene
        for i in ([int(q * (n - 1)) for q in test] if test else range(n)):
            p = os.path.join(out, f'{first + i:05d}.png')
            if os.path.exists(p) and not test: continue
            t = time.time(); up(i / FPS); s.cycles.seed = i; s.render.filepath = p + '.tmp.png'
            bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print(f'FRAME {name} {i}/{n} {time.time() - t:.1f}s', flush=True)
