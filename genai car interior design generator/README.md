
# GenAI Car Interior Design Generator

An end-to-end reference implementation to generate car interior concept images using a Generative AI backend and a React frontend.

> ⚠️ This is a **starter project**. For photorealistic results, enable the optional **Stable Diffusion** engine in the backend or integrate with your preferred model provider. The default engine creates placeholder images (color palettes + labeled mockups) to keep the app runnable without heavy dependencies.

---

## Features
- Text + structured prompts (brand, model, style, colors, materials, lighting, layout).
- Backend API (FastAPI) with pluggable engines:
  - **Placeholder** (no external deps) for demos.
  - **Stable Diffusion (Diffusers)** — optional, if installed.
- Image gallery with metadata.
- Simple React UI with live previews and downloads.
- CORS-enabled, static file serving.

## Tech Stack
- **Backend:** Python 3.10+, FastAPI, Pillow, optional Diffusers/Transformers/Torch.
- **Frontend:** React (Vite), Axios.

## Quick Start

### 1) Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scriptsctivate
pip install -r requirements.txt

# Optional: enable Stable Diffusion
# pip install diffusers transformers accelerate torch --extra-index-url https://download.pytorch.org/whl/cu121
# export MODEL_ID=runwayml/stable-diffusion-v1-5  # or your HF model id
# export ENGINE=diffusers

uvicorn app:app --reload --port 8000
```

### 2) Frontend
```bash
cd ../frontend
npm install
npm run dev
```
Open **http://localhost:5173** (or the Vite dev port shown) in your browser.

### Engine Selection
- Default: `ENGINE=placeholder`
- Stable Diffusion: set `ENGINE=diffusers` and `MODEL_ID=<huggingface-model-id>`
- You can add custom engines in `backend/models/generator.py`.

### Environment Variables
- `ENGINE` — `placeholder` | `diffusers`
- `MODEL_ID` — Hugging Face model id (e.g., `runwayml/stable-diffusion-v1-5`)
- `DEVICE` — `cpu` | `cuda` (defaults to auto)
- `OUTPUT_DIR` — folder for generated images (defaults to `outputs/`)

---

## API
- `POST /generate` — Generate a design.
- `GET /gallery` — List generated designs.
- `GET /designs/{id}` — Retrieve a design by id.
- `GET /health` — Health check.

See `backend/schemas.py` for request/response schemas.

---

## Notes
- Running diffusers on CPU is slow; prefer GPU.
- Consider fine-tuning or LoRA adapters on car interiors for higher fidelity.
- For production, add authentication, rate limiting, observability, and persistence (e.g., Postgres + object storage).

## License
MIT
