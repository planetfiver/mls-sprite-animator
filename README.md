# MLS Sprite Animator

Universal sprite-sheet and GIF export service for user-supplied animation frames.

Defaults: Walking preset, 30 FPS, 48 frames recommended, 8x6 layout, transparent RGBA PNG, infinite-loop GIF.

## Deploy on Render Free
1. Upload this project to GitHub.
2. In Render choose New + > Blueprint and connect this repository.
3. Render reads `render.yaml`. Select the Free instance if asked, then deploy.
4. Check `/health` and `/docs` on the deployed service.

## API
`POST /export` accepts multipart form data: `files` (2-120 PNG/JPEG/WebP animation frames), `fps` (1-60, default 30), `columns` (default 8), `frame_width` and `frame_height` (default 256). It returns a ZIP containing sprite-sheet.png, animation.gif and report.json.

## Capability boundary
This service assembles real supplied animation poses. It does not generate new intermediate poses from one still image. That requires a separately configured image-generation provider. Do not claim generated animation from a single image unless such a provider is connected and its output has been inspected.
