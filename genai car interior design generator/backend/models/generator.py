
import os
from datetime import datetime
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

try:
    from diffusers import StableDiffusionPipeline
    import torch
    DIFFUSERS_AVAILABLE = True
except Exception:
    DIFFUSERS_AVAILABLE = False

from schemas import GenerateRequest, GenerateResponse

DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 640

class GenAIEngine:
    def __init__(self, engine_name: str = "placeholder", output_dir: str = "outputs"):
        self.engine_name = engine_name
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.device = os.environ.get("DEVICE") or ("cuda" if DIFFUSERS_AVAILABLE and torch.cuda.is_available() else "cpu")
        self.model_id = os.environ.get("MODEL_ID", "runwayml/stable-diffusion-v1-5")
        self._pipeline = None
        if self.engine_name == "diffusers" and DIFFUSERS_AVAILABLE:
            self._init_diffusers()

    def _init_diffusers(self):
        self._pipeline = StableDiffusionPipeline.from_pretrained(self.model_id)
        self._pipeline = self._pipeline.to(self.device)

    def _compose_prompt(self, req: GenerateRequest) -> str:
        parts = []
        if req.brand: parts.append(f"{req.brand} {req.model or ''}")
        if req.style: parts.append(f"{req.style} interior")
        if req.materials: parts.append("materials: " + ", ".join(req.materials))
        if req.colors: parts.append("colors: " + ", ".join(req.colors))
        if req.lighting: parts.append(f"ambient lighting {req.lighting}")
        if req.layout: parts.append(f"layout {req.layout}")
        if req.prompt: parts.append(req.prompt)
        parts.append("highly detailed, photorealistic, car interior, wide-angle lens, realistic textures")
        return ", ".join([p for p in parts if p])

    def _generate_placeholder(self, design_id: str, prompt: str, req: GenerateRequest) -> str:
        # Create a palette-based mock image
        width, height = DEFAULT_WIDTH, DEFAULT_HEIGHT
        img = Image.new("RGB", (width, height), color="#111111")
        draw = ImageDraw.Draw(img)

        # Draw color swatches
        swatch_w = 80
        swatch_h = 80
        padding = 20
        x = padding
        y = padding
        for c in (req.colors or ["#444444", "#888888", "#222222"]):
            try:
                draw.rectangle([x, y, x+swatch_w, y+swatch_h], fill=c)
            except Exception:
                draw.rectangle([x, y, x+swatch_w, y+swatch_h], fill="#777777")
            x += swatch_w + 10

        # Title box
        box_h = 140
        draw.rectangle([0, height-box_h, width, height], fill="#1a1a1a")

        # Text content
        text_lines = [
            f"Prompt: {prompt}",
            f"Brand/Model: {(req.brand or '-')}/{(req.model or '-')}",
            f"Style: {req.style or '-'} | Lighting: {req.lighting or '-'}",
            f"Materials: {', '.join(req.materials) if req.materials else '-'}",
            f"Layout: {req.layout or '-'}",
        ]
        try:
            font = ImageFont.load_default()
        except Exception:
            font = None
        ty = height - box_h + 10
        for line in text_lines:
            draw.text((20, ty), line, fill="#eaeaea", font=font)
            ty += 24

        # Simple geometric overlay to mimic dashboard/seat contours
        draw.rounded_rectangle([width*0.05, height*0.30, width*0.55, height*0.55], radius=20, outline="#bbbbbb", width=3)
        draw.rounded_rectangle([width*0.60, height*0.35, width*0.95, height*0.60], radius=20, outline="#888888", width=2)
        draw.line([width*0.10, height*0.20, width*0.45, height*0.25], fill="#666666", width=4)
        draw.ellipse([width*0.70, height*0.15, width*0.90, height*0.35], outline="#999999", width=3)

        out_path = os.path.join(self.output_dir, f"{design_id}.png")
        img.save(out_path)
        return out_path

    def _generate_diffusers(self, design_id: str, prompt: str) -> str:
        if not DIFFUSERS_AVAILABLE:
            raise RuntimeError("Diffusers not available; install optional dependencies.")
        if self._pipeline is None:
            self._init_diffusers()
        image = self._pipeline(prompt, num_inference_steps=30, guidance_scale=7.0, height=DEFAULT_HEIGHT, width=DEFAULT_WIDTH).images[0]
        out_path = os.path.join(self.output_dir, f"{design_id}.png")
        image.save(out_path)
        return out_path

    def generate_design(self, design_id: str, req: GenerateRequest) -> GenerateResponse:
        prompt = self._compose_prompt(req)
        if self.engine_name == "diffusers" and DIFFUSERS_AVAILABLE:
            out_path = self._generate_diffusers(design_id, prompt)
        else:
            out_path = self._generate_placeholder(design_id, prompt, req)
        created_at = datetime.utcnow().isoformat()
        image_url = f"/outputs/{os.path.basename(out_path)}"
        return GenerateResponse(id=design_id, prompt=prompt, image_url=image_url, created_at=created_at)
