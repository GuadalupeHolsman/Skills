# loomlock · Reel "Do your 30"

- Video final: `out/loomlock_do-your-30_9x16.mp4` (1080×1920, 30 fps, 22 s, -14 LUFS)
- Guion, chequeo de marketing y caption: `docs/concepto.md`
- Créditos de stock: `docs/creditos-stock.md`

Rehacer: `npm i`, luego `python3 tools_plan.py` (lista de cortes) y `MOTION_REEL_SKILL=<motion-reel skill> uv run audio/edit.py` (arma `public/mix.wav` desde `audio/afro.mp3`) y
`npx remotion render src/index.ts Reel out/loomlock_do-your-30_9x16.mp4 --browser-executable=<chrome-headless-shell>`.
Vista previa interactiva: `npx remotion studio src/index.ts`. Timing en beats: `src/timeline.ts`.
