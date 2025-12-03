"""
Configuration settings for LaceGen ETAM.
Environment variables can override defaults.
"""

import os
from pathlib import Path


class Settings:
    """Settings loaded from environment variables or defaults."""
    
    def __init__(self):
        # Model configuration
        self.model_path = os.getenv(
            "LACEGEN_MODEL_PATH",
            "stabilityai/stable-diffusion-xl-base-1.0"
        )
        
        # LoRA path (optional)
        default_lora = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "lora",
            "lace_sdxl_lora.safetensors"
        )
        self.lora_path = os.getenv("LACEGEN_LORA_PATH", default_lora)
        if not os.path.exists(self.lora_path):
            self.lora_path = None
        
        # Device (cuda/cpu/auto)
        device_env = os.getenv("LACEGEN_DEVICE", "auto").lower()
        if device_env == "auto":
            try:
                import torch
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                self.device = "cpu"
        else:
            self.device = device_env
        
        # Output directories
        project_root = Path(os.path.dirname(os.path.dirname(__file__)))
        self.outputs_dir = os.getenv(
            "LACEGEN_OUTPUTS_DIR",
            str(project_root / "outputs")
        )
        
        self.moodboard_uploads_dir = os.getenv(
            "LACEGEN_MOODBOARD_DIR",
            str(project_root / "uploads" / "moodboard")
        )
        
        # Performance settings (ultra-fast defaults)
        self.default_width = int(os.getenv("LACEGEN_DEFAULT_WIDTH", "512"))
        self.default_height = int(os.getenv("LACEGEN_DEFAULT_HEIGHT", "512"))
        self.default_steps = int(os.getenv("LACEGEN_DEFAULT_STEPS", "10"))
        self.default_guidance = float(os.getenv("LACEGEN_DEFAULT_GUIDANCE", "7.5"))
        
        # Fast mode: skip heavy post-processing (much faster, slightly lower quality)
        self.fast_mode = os.getenv("LACEGEN_FAST_MODE", "true").lower() == "true"


# Global settings instance
settings = Settings()

