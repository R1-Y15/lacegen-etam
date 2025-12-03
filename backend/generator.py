"""
Lace generator module using Stable Diffusion XL and image processing.
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import cv2
from diffusers import StableDiffusionXLPipeline
import torch


class LaceGenerator:
    """
    Generates realistic lace trim using SDXL and post-processing.
    """
    
    def __init__(self, model_path: str = "stabilityai/stable-diffusion-xl-base-1.0", 
                 lora_path: str = None, device: str = None):
        """
        Initialize the lace generator.
        
        Args:
            model_path: Path to SDXL model or HuggingFace model ID
            lora_path: Optional path to Lace LoRA safetensors file
            device: Device to run on ('cuda', 'cpu', or None for auto)
        """
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        print(f"Loading SDXL pipeline on {self.device}...")
        self.pipeline = StableDiffusionXLPipeline.from_pretrained(
            model_path,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            use_safetensors=True,
            variant="fp16" if self.device == "cuda" else None
        )
        
        # Load LoRA if provided
        if lora_path and os.path.exists(lora_path):
            print(f"Loading LoRA from {lora_path}...")
            self.pipeline.load_lora_weights(lora_path)
        
        # Optimize for inference - PERFORMANCE OPTIMIZATIONS
        if self.device == "cuda":
            # Move pipeline to GPU first
            self.pipeline = self.pipeline.to(self.device)
            
            # Enable VAE slicing for better memory efficiency (faster than sequential offload)
            self.pipeline.enable_vae_slicing()
            
            # Try to enable xformers first (much faster attention, requires less memory)
            try:
                self.pipeline.enable_xformers_memory_efficient_attention()
                print("✅ XFormers memory efficient attention enabled")
            except Exception as e:
                print(f"⚠️  XFormers not available: {e}")
                # Fallback to attention slicing (less memory, slightly slower)
                self.pipeline.enable_attention_slicing(2)
                print("✅ Using attention slicing instead")
            
            # Only use CPU offload if GPU memory is really tight
            # This is slower but uses less VRAM
            # Uncomment if you get OOM errors:
            # self.pipeline.enable_model_cpu_offload()
        else:
            # For CPU, move to CPU and enable optimizations
            self.pipeline = self.pipeline.to(self.device)
            self.pipeline.enable_attention_slicing(1)
            self.pipeline.enable_vae_slicing()
    
    def generate_base_image(self, prompt: str, negative_prompt: str = "", 
                           num_inference_steps: int = 30, 
                           guidance_scale: float = 7.5,
                           seed: int = None,
                           width: int = 1024,
                           height: int = 1024) -> Image.Image:
        """
        Generate base lace image using SDXL.
        
        Args:
            prompt: Positive prompt
            negative_prompt: Negative prompt
            num_inference_steps: Number of diffusion steps
            guidance_scale: CFG scale
            seed: Random seed for reproducibility
        
        Returns:
            PIL Image (1024x1024 or 2048x2048)
        """
        generator = None
        if seed is not None:
            generator = torch.Generator(device=self.device).manual_seed(seed)
        
        print(f"Generating lace image ({width}x{height}) with prompt: {prompt[:50]}...")
        result = self.pipeline(
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            width=width,
            height=height,
            generator=generator
        )
        
        return result.images[0]
    
    def apply_symmetry(self, image: Image.Image) -> Image.Image:
        """
        Apply vertical symmetry (mirror) to the lace pattern.
        
        Args:
            image: Input PIL Image
        
        Returns:
            Symmetrized PIL Image
        """
        img_array = np.array(image)
        height, width = img_array.shape[:2]
        
        # Take left half and mirror it
        left_half = img_array[:, :width//2]
        mirrored = np.fliplr(left_half)
        
        # Combine: left half + mirrored left half
        symmetric = np.concatenate([left_half, mirrored], axis=1)
        
        return Image.fromarray(symmetric)
    
    def create_scallop_mask(self, width: int, height: int, 
                           top_scallops: int = 8, bottom_scallops: int = 8,
                           scallop_depth: float = 0.05) -> np.ndarray:
        """
        Create a mask for scalloped edges.
        
        Args:
            width: Image width
            height: Image height
            top_scallops: Number of scallops on top edge
            bottom_scallops: Number of scallops on bottom edge
            scallop_depth: Depth of scallops as fraction of height
        
        Returns:
            Binary mask (1 = keep, 0 = remove)
        """
        mask = np.ones((height, width), dtype=np.float32)
        depth_px = int(height * scallop_depth)
        
        # Top scallops
        for i in range(top_scallops):
            x_center = int((i + 0.5) * width / top_scallops)
            radius = width / (2 * top_scallops)
            y_center = depth_px
            
            y, x = np.ogrid[:height, :width]
            dist = np.sqrt((x - x_center)**2 + (y - y_center)**2)
            mask[dist < radius] = 0
        
        # Bottom scallops
        for i in range(bottom_scallops):
            x_center = int((i + 0.5) * width / bottom_scallops)
            radius = width / (2 * bottom_scallops)
            y_center = height - depth_px
            
            y, x = np.ogrid[:height, :width]
            dist = np.sqrt((x - x_center)**2 + (y - y_center)**2)
            mask[dist < radius] = 0
        
        return mask
    
    def apply_scallops(self, image: Image.Image) -> Image.Image:
        """
        Apply scalloped edges to the lace image.
        
        Args:
            image: Input PIL Image
        
        Returns:
            Image with scalloped edges
        """
        img_array = np.array(image.convert("RGBA"))
        height, width = img_array.shape[:2]
        
        mask = self.create_scallop_mask(width, height)
        
        # Apply mask to alpha channel
        mask_3d = np.stack([mask] * 4, axis=2)
        img_array = img_array * mask_3d
        
        return Image.fromarray(img_array.astype(np.uint8), "RGBA")
    
    def enhance_transparency(self, image: Image.Image) -> Image.Image:
        """
        Enhance transparency by making dark areas more transparent.
        This simulates lace mesh holes.
        
        Args:
            image: Input PIL Image (RGBA)
        
        Returns:
            Image with enhanced transparency
        """
        img_array = np.array(image)
        
        # Convert to grayscale for transparency calculation
        gray = cv2.cvtColor(img_array[:, :, :3], cv2.COLOR_RGB2GRAY)
        
        # Invert: darker areas should be more transparent
        # Normalize to 0-1 range
        gray_norm = gray.astype(np.float32) / 255.0
        
        # Create alpha channel: darker = more transparent
        # But keep some base opacity for mesh structure
        alpha = (1.0 - gray_norm * 0.7) * 255  # Scale back transparency
        alpha = np.clip(alpha, 50, 255).astype(np.uint8)  # Keep minimum opacity
        
        img_array[:, :, 3] = alpha
        
        return Image.fromarray(img_array, "RGBA")
    
    def ensure_horizontal_seamless(self, image: Image.Image) -> Image.Image:
        """
        Make the image horizontally seamless by blending edges.
        
        Args:
            image: Input PIL Image
        
        Returns:
            Horizontally seamless image
        """
        img_array = np.array(image)
        height, width = img_array.shape[:2]
        
        # Blend left and right edges
        blend_width = width // 10  # Blend 10% of width
        
        left_edge = img_array[:, :blend_width]
        right_edge = img_array[:, -blend_width:]
        
        # Create gradient for blending
        gradient = np.linspace(0, 1, blend_width).reshape(1, -1, 1)
        
        # Blend left edge
        blended_left = left_edge * (1 - gradient) + right_edge * gradient
        
        # Blend right edge
        blended_right = right_edge * (1 - gradient) + left_edge * gradient
        
        img_array[:, :blend_width] = blended_left.astype(np.uint8)
        img_array[:, -blend_width:] = blended_right.astype(np.uint8)
        
        return Image.fromarray(img_array)
    
    def _post_process(self, base_image: Image.Image) -> Image.Image:
        """Apply the full post-processing pipeline."""
        if base_image.mode != "RGBA":
            base_image = base_image.convert("RGBA")
        
        print("Applying vertical symmetry...")
        symmetric = self.apply_symmetry(base_image)
        
        print("Enhancing transparency...")
        transparent = self.enhance_transparency(symmetric)
        
        print("Applying scalloped edges...")
        scalloped = self.apply_scallops(transparent)
        
        print("Making horizontally seamless...")
        seamless = self.ensure_horizontal_seamless(scalloped)
        
        return seamless
    
    def generate_lace(self, theme: str, prompt_builder, num_inference_steps: int = 30,
                     seed: int = None, width: int = 1024, height: int = 1024) -> Image.Image:
        """
        Complete lace generation pipeline.
        
        Args:
            theme: Theme word for lace design
            prompt_builder: Function to build prompts (from llm.py)
            num_inference_steps: Number of diffusion steps (default: 30 for speed)
            seed: Random seed
            width: Image width (default: 1024 for better performance)
            height: Image height (default: 1024 for better performance)
        
        Returns:
            Final lace image (PNG with alpha)
        """
        # Build prompts
        prompt = prompt_builder(theme)
        from .llm import build_negative_prompt
        neg_prompt = build_negative_prompt()
        
        # Generate base image
        base_image = self.generate_base_image(
            prompt, neg_prompt, num_inference_steps, seed=seed, width=width, height=height
        )
        
        # Convert to RGBA
        if base_image.mode != "RGBA":
            base_image = base_image.convert("RGBA")
        
        # Apply symmetry
        print("Applying vertical symmetry...")
        symmetric = self.apply_symmetry(base_image)
        
        # Enhance transparency
        print("Enhancing transparency...")
        transparent = self.enhance_transparency(symmetric)
        
        # Apply scallops
        print("Applying scalloped edges...")
        scalloped = self.apply_scallops(transparent)
        
        # Ensure horizontal seamlessness
        print("Making horizontally seamless...")
        seamless = self.ensure_horizontal_seamless(scalloped)
        
        return seamless

