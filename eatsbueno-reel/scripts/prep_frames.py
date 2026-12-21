"""Extract frames from public/source.mp4, cut out the subject (rembg ISNet) and
extend the wall upward. Usage: python3 scripts/prep_frames.py START_SEC DURATION_SEC
Frame file NNNN.png = source frame (NNNN + 12) when START_SEC = 0.5."""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageFilter
from rembg import new_session, remove

start, dur = sys.argv[1], sys.argv[2]
PAD = 360
tmp = tempfile.mkdtemp()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', start, '-t', dur, '-i', 'public/source.mp4', '-vf', 'fps=25', f'{tmp}/%04d.png'], check=True)
os.makedirs('public/fr', exist_ok=True); os.makedirs('public/cut', exist_ok=True)
s = new_session('isnet-general-use')
for p in sorted(glob.glob(f'{tmp}/*.png')):
    n = os.path.basename(p)
    f = Image.open(p).convert('RGB'); w, h = f.size
    m = remove(f, session=s, only_mask=True)
    top = f.crop((0, 0, w, 4)).resize((w, PAD)).filter(ImageFilter.GaussianBlur(2))
    o = Image.new('RGB', (w, h + PAD)); o.paste(top, (0, 0)); o.paste(f, (0, PAD)); o.save(f'public/fr/{n}')
    c = f.copy(); c.putalpha(m)
    oc = Image.new('RGBA', (w, h + PAD), (0, 0, 0, 0)); oc.paste(c, (0, PAD)); oc.save(f'public/cut/{n}')
