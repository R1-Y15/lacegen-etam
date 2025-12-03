"""
FastAPI backend for LaceGen ETAM - Optimized version.
"""

import os
import io
import base64
import uuid
import random
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from PIL import Image

from .generator import LaceGenerator
from .config import settings
from .llm import build_lace_prompt, build_negative_prompt


app = FastAPI(title="LaceGen ETAM API", version="2.0.0")

# Serve generated outputs so the Next.js frontend can display/download them
OUTPUTS_DIR = Path(settings.outputs_dir)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

MOODBOARD_DIR = Path(settings.moodboard_uploads_dir)
MOODBOARD_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/outputs", StaticFiles(directory=OUTPUTS_DIR), name="outputs")

# CORS middleware for local development (Streamlit / Next.js)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global generator instance (lazy loaded)
_generator = None


def get_generator():
    """Lazy load the generator to avoid loading model at startup."""
    global _generator
    if _generator is None:
        _generator = LaceGenerator(
            model_path=settings.model_path,
            lora_path=settings.lora_path,
            device=settings.device,
        )
    return _generator


class GenerateRequest(BaseModel):
    """Request model for legacy Streamlit lace generation."""
    theme: str


class GenerateResponse(BaseModel):
    """Response model for legacy Streamlit lace generation."""
    success: bool
    image_base64: str
    message: str


class TextGenerationRequest(BaseModel):
    """Request from the Next.js text generation UI."""
    prompt: str = Field(..., description="User description of lace")
    trend: Optional[str] = Field(None, description="Optional style trend")
    negative_prompt: Optional[str] = Field(None, description="Elements to avoid")
    num_images: int = Field(1, ge=1, le=4)  # Default 1 for speed
    guidance_scale: float = Field(7.5, ge=1.0, le=20.0)
    inference_steps: int = Field(10, ge=5, le=50)  # Default 10 for speed
    seed: Optional[int] = Field(None, ge=0)
    width: int = Field(512, ge=256, le=1024)  # Default 512 for speed
    height: int = Field(512, ge=256, le=1024)  # Default 512 for speed


class TextGenerationResponse(BaseModel):
    """Response matching the Next.js UI expectations."""
    success: bool
    message: str
    images: List[str]
    prompt: str
    base_prompt: str
    negative_prompt: str
    guidance_scale: float
    inference_steps: int
    seeds: List[int]
    seed: Optional[int]
    captions: List[str] = []


def _build_prompt(prompt: str, trend: Optional[str]) -> str:
    prompt = prompt.strip()
    if trend:
        return (
            f"High-end lace trim inspired by {trend.strip()}, "
            f"{prompt}, transparent mesh, realistic textile, "
            "white embroidery on nude mesh, studio lighting, seamless pattern"
        )
    return (
        f"{prompt}, delicate lace trim, transparent mesh, white embroidery on nude mesh, "
        "professional macro textile photography, seamless repeating pattern"
    )


def _save_generated_image(image: Image.Image) -> str:
    filename = f"lace_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.png"
    path = OUTPUTS_DIR / filename
    image.save(path, format="PNG")
    return f"/outputs/{filename}"


def _save_moodboard_file(upload: UploadFile) -> Path:
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_suffix = Path(upload.filename).suffix or ".png"
    safe_name = f"{timestamp}_{uuid.uuid4().hex[:6]}{safe_suffix}"
    dest = MOODBOARD_DIR / safe_name
    contents = upload.file.read()
    dest.write_bytes(contents)
    upload.file.close()
    return dest


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "LaceGen ETAM API", "version": "2.0.0"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/generate", response_model=GenerateResponse)
async def generate_lace(request: GenerateRequest):
    """Generate lace trim based on theme (legacy endpoint for Streamlit prototype)."""
    if not request.theme or not request.theme.strip():
        raise HTTPException(status_code=400, detail="Theme cannot be empty")

    theme = request.theme.strip()

    try:
        generator = get_generator()
        lace_image = generator.generate_lace(
            theme=theme,
            prompt_builder=build_lace_prompt,
            num_inference_steps=settings.default_steps,
            seed=None,
            width=settings.default_width,
            height=settings.default_height,
        )

        buffer = io.BytesIO()
        lace_image.save(buffer, format="PNG")
        image_bytes = buffer.getvalue()
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        return GenerateResponse(
            success=True,
            image_base64=image_base64,
            message=f"Lace generated successfully for theme: {theme}",
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating lace: {str(e)}",
        )


@app.post("/api/generate-text", response_model=TextGenerationResponse)
async def generate_from_text(request: TextGenerationRequest):
    """Next.js endpoint – generates motifs from text input with FAST defaults."""
    if not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")

    generator = get_generator()
    base_prompt = _build_prompt(request.prompt, request.trend)
    negative_prompt = request.negative_prompt or build_negative_prompt()

    images: List[str] = []
    seeds: List[int] = []

    # Use fast mode by default (skip heavy post-processing)
    fast_mode = settings.fast_mode

    for idx in range(request.num_images):
        seed = (request.seed + idx) if request.seed is not None else random.randint(0, 2**32 - 1)
        print(f"Generating image {idx + 1}/{request.num_images} with seed {seed} (FAST MODE: {fast_mode})")
        
        base_image = generator.generate_base_image(
            prompt=base_prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=request.inference_steps,
            guidance_scale=request.guidance_scale,
            seed=seed,
            width=request.width,
            height=request.height,
        )
        
        # Minimal post-processing in fast mode
        if base_image.mode != "RGBA":
            base_image = base_image.convert("RGBA")
        
        if fast_mode:
            # Fast: just symmetry + basic transparency
            symmetric = generator.apply_symmetry(base_image)
            final_image = generator.enhance_transparency(symmetric)
        else:
            # Full pipeline
            final_image = generator._post_process(base_image)
        
        path = _save_generated_image(final_image)
        images.append(path)
        seeds.append(seed)

    return TextGenerationResponse(
        success=True,
        message=f"{len(images)} motif(s) généré(s)",
        images=images,
        prompt=base_prompt,
        base_prompt=base_prompt,
        negative_prompt=negative_prompt,
        guidance_scale=request.guidance_scale,
        inference_steps=request.inference_steps,
        seeds=seeds,
        seed=seeds[0] if seeds else None,
        captions=[],
    )


@app.post("/api/generate-moodboard", response_model=TextGenerationResponse)
async def generate_from_moodboard(
    images: List[UploadFile] = File(...),
    trend: Optional[str] = Form(None),
    prompt: Optional[str] = Form(None),
):
    """Generate motifs using uploaded inspiration images + optional text."""
    if not images:
        raise HTTPException(status_code=400, detail="At least one image is required.")

    saved_refs = []
    for upload in images:
        saved_refs.append(_save_moodboard_file(upload))

    inspiration_desc = ", ".join(f"reference {idx+1}" for idx in range(len(saved_refs)))
    combined_prompt = (
        f"Translate {inspiration_desc} moodboard references into a cohesive lace trim design. "
        "Focus on texture, motifs, and symmetry suitable for lingerie."
    )
    if trend:
        combined_prompt = f"{trend.strip()} inspired lace. {combined_prompt}"
    if prompt:
        combined_prompt += f" Additional instructions: {prompt.strip()}."

    text_request = TextGenerationRequest(
        prompt=combined_prompt,
        trend=None,  # already merged
        negative_prompt=None,
        num_images=1,  # Default 1 for speed
        guidance_scale=7.5,
        inference_steps=10,  # Fast default
        seed=None,
        width=512,  # Fast default
        height=512,  # Fast default
    )

    return await generate_from_text(text_request)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
