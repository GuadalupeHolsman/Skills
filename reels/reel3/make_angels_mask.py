"""Snow-angel imprint mask for the snowfield displacement (shot 13 app positions)."""
import math, os
from PIL import Image as _PI, ImageDraw as _PD, ImageFilter as _PF
_N = 2048; _img = _PI.new("L", (_N, _N), 255); _dr = _PD.Draw(_img)
def _w2p(x, y): return ((x + 22.0) / 44.0 * _N, (1 - (y + 22.0) / 44.0) * _N)
for i, (px, py) in enumerate(((-0.9, -7.3), (0.45, -7.05), (1.8, -7.35))):
    rot = math.radians((i - 1) * 12)
    def P_(dx, dy): return _w2p(px + dx * math.cos(rot) - dy * math.sin(rot), py + dx * math.sin(rot) + dy * math.cos(rot))
    _dr.polygon([P_(x_, y_) for x_, y_ in ((-0.42, -0.42), (0.42, -0.42), (0.42, 0.42), (-0.42, 0.42))], fill=60)
    for side in (-1, 1):
        pts = [P_(side * 0.38, 0.0)] + [P_(side * (0.38 + 0.62 * math.cos(math.radians(a_))), 0.62 * math.sin(math.radians(a_))) for a_ in range(-10, 75, 5)]
        _dr.polygon(pts, fill=120)
    pts = [P_(0, -0.3)] + [P_(0.55 * math.sin(math.radians(a_)), -0.3 - 0.55 * math.cos(math.radians(a_))) for a_ in range(-35, 36, 5)]
    _dr.polygon(pts, fill=130)
_img = _img.filter(_PF.GaussianBlur(5)); _ip = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "angels_mask.png"); _img.save(_ip)
