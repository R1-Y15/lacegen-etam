# 🎯 LaceGen ETAM — AI Lace Generator MVP

A local MVP for generating professional lingerie lace trim using AI. Takes a theme word and automatically generates realistic lace patterns with transparent mesh backgrounds, scalloped edges, and seamless horizontal repetition.

## Features

- ✅ **Theme-based generation**: Input a single word (e.g., "Chat") to generate themed lace
- ✅ **Realistic textile**: Produces actual lace texture, not drawings or illustrations
- ✅ **Transparent mesh**: Alpha channel support for transparent lace holes
- ✅ **Scalloped edges**: Top and bottom edges with professional scallop pattern
- ✅ **Vertical symmetry**: Mirror-symmetric design along vertical axis
- ✅ **Horizontal seamless**: Pattern repeats seamlessly for continuous trim
- ✅ **Standard dimensions**: 16 cm width mapped to 2048px
- ✅ **White on nude**: White embroidery thread on nude mesh background

## Project Structure

```
lacegen-etam/
├── backend/
│   ├── main.py          # FastAPI application with /generate endpoint
│   ├── generator.py     # SDXL pipeline + image processing
│   ├── llm.py           # Dynamic prompt builder
│   └── test_backend.py  # Unit tests
├── frontend/
│   └── app.py           # Streamlit UI
├── lora/
│   └── (lace_sdxl_lora.safetensors placeholder)
├── requirements.txt     # Python dependencies
├── start.sh            # Launch script
└── README.md           # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- CUDA-capable GPU (recommended) or CPU
- ~15 GB disk space for SDXL model

### Setup Steps

1. **Clone or navigate to the project directory:**
   ```bash
   cd lacegen-etam
   ```

2. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download Stable Diffusion XL model:**
   The model will be automatically downloaded on first run from HuggingFace (`stabilityai/stable-diffusion-xl-base-1.0`). This is a one-time download (~6-7 GB).

5. **Optional: Add Lace LoRA:**
   If you have a `lace_sdxl_lora.safetensors` file, place it in the `lora/` directory. The generator will automatically load it if present.

## Usage

### Quick Start

Run the startup script to launch both backend and frontend:

```bash
chmod +x start.sh
./start.sh
```

This will:
- Start the FastAPI backend on `http://localhost:8000`
- Start the Streamlit frontend on `http://localhost:8501`
- Open your browser to the Streamlit interface

### Manual Start

**Backend (FastAPI):**
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**Frontend (Streamlit):**
```bash
cd frontend
streamlit run app.py
```

### Using the UI

1. Open `http://localhost:8501` in your browser
2. Enter a theme word (e.g., "Chat", "Rose", "Butterfly")
3. Click "Generate Lace"
4. Wait for generation (typically 30-60 seconds on GPU)
5. Download the PNG result

### API Usage

You can also call the API directly:

```bash
curl -X POST "http://localhost:8000/generate" \
     -H "Content-Type: application/json" \
     -d '{"theme": "Chat"}'
```

Response includes a base64-encoded PNG image.

## Technical Details

### Backend Architecture

- **FastAPI**: REST API with `/generate` endpoint
- **Stable Diffusion XL**: Base model for image generation
- **Image Processing**: PIL/OpenCV for symmetry, scallops, transparency
- **Post-processing Pipeline**:
  1. Generate base image (2048x2048)
  2. Apply vertical symmetry
  3. Enhance transparency (mesh holes)
  4. Apply scalloped edges
  5. Ensure horizontal seamlessness

### Frontend

- **Streamlit**: Simple, local web interface
- **Real-time generation**: Shows progress and results
- **Download support**: Direct PNG download

### Generation Parameters

- **Resolution**: 1024x1024 pixels (default, configurable up to 2048x2048)
- **Inference Steps**: 30 (default, configurable 20-50)
- **Guidance Scale**: 7.5
- **Format**: PNG with alpha channel

**Performance Note**: Default settings are optimized for speed (3-4x faster than previous 2048x2048/50 steps). See [PERFORMANCE.md](PERFORMANCE.md) for optimization details.

## Testing

Run unit tests:

```bash
pytest backend/test_backend.py -v
```

## Configuration

### Model Path

Edit `backend/generator.py` to change the SDXL model:

```python
model_path = "stabilityai/stable-diffusion-xl-base-1.0"  # Or local path
```

### LoRA Support

Place your LoRA file at:
```
lora/lace_sdxl_lora.safetensors
```

The generator will automatically detect and load it.

### Device Selection

The generator automatically uses CUDA if available, otherwise CPU. To force CPU:

Edit `backend/generator.py`:
```python
device = "cpu"
```

## Troubleshooting

### Backend not starting

- Check if port 8000 is available: `lsof -i :8000`
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### Out of memory errors

- Reduce image resolution in `generator.py` (change `width=2048, height=2048`)
- Enable CPU offloading (already enabled for CUDA)
- Use a smaller model variant

### Slow generation

- **Default settings are now optimized for speed** (1024x1024, 30 steps)
- Install xformers for 20-30% speed boost: `pip install xformers==0.0.22.post7`
- Ensure CUDA is available: `python -c "import torch; print(torch.cuda.is_available())"`
- Reduce `num_inference_steps` in API calls (default is now 30, can go down to 20)
- Use lower resolution via API parameters (width/height, default is 1024)
- See [PERFORMANCE.md](PERFORMANCE.md) for detailed optimization guide
- Use a GPU with more VRAM for better performance

### Model download issues

- Ensure internet connection for first-time model download
- Models are cached in `~/.cache/huggingface/`
- For offline use, download model manually and point to local path

## Quality Guidelines

The generator is designed to produce:
- ✅ Realistic textile patterns (not drawings)
- ✅ No text or logos
- ✅ Professional lace appearance
- ✅ Transparent mesh backgrounds
- ✅ Symmetric, seamless patterns

## License

For internal ETAM use only.

## Support

For issues or questions, contact the development team.

---

**LaceGen ETAM MVP** — AI Lace Generator for Lingerie Design

