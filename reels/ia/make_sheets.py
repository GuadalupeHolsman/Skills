"""Assemble turnaround renders into labelled character sheets. python3 make_sheets.py RENDERS OUT"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
R, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
F = os.path.join(os.path.dirname(__file__), "..", "fonts")
title_f = ImageFont.truetype(os.path.join(F, "Montserrat-ExtraBold.ttf"), 64)
lab_f = ImageFont.truetype(os.path.join(F, "Montserrat-SemiBold.ttf"), 38)
NAMES = {"locky": "LOCKY", "AppVideo": "YOUTUBE", "AppSocial": "INSTAGRAM", "AppChat": "TIKTOK"}
VIEWS = (("frente", "FRENTE"), ("tres_cuartos", "3/4"), ("perfil", "PERFIL"), ("espalda", "ESPALDA"))
for subj, nice in NAMES.items():
    ims = [Image.open(os.path.join(R, f"{subj}_{v}.png")).convert("RGB") for v, _ in VIEWS]
    w, h = ims[0].size; top = 150
    sheet = Image.new("RGB", (w * 4, h + top), (40, 36, 44)); d = ImageDraw.Draw(sheet)
    d.text((60, 40), f"{nice} · hoja de personaje", font=title_f, fill=(250, 244, 236))
    for i, (im, (_, lab)) in enumerate(zip(ims, VIEWS)):
        sheet.paste(im, (i * w, top))
        tw = d.textlength(lab, font=lab_f); d.text((i * w + (w - tw) / 2, top + h - 90), lab, font=lab_f, fill=(70, 55, 45))
    sheet.save(os.path.join(O, f"hoja_{nice.lower()}.png"))
    for (v, _), im in zip(VIEWS, ims): im.save(os.path.join(O, "vistas", f"{subj}_{v}.png")) if os.path.isdir(os.path.join(O, "vistas")) else None
    print("ok", nice)
