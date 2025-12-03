"""
LLM module for building dynamic lace generation prompts.
"""


def build_lace_prompt(theme: str) -> str:
    """
    Builds a detailed prompt for generating lace trim with theme integration.
    
    Args:
        theme: The theme word to integrate into the lace design (e.g., "Chat")
    
    Returns:
        A formatted prompt string for Stable Diffusion XL
    """
    prompt = (
        f"seamless lace trim for lingerie, approx 16 cm width, "
        f"subtle {theme} motifs, scalloped edges top and bottom, "
        f"white embroidery thread on nude mesh, realistic textile pattern, "
        f"transparent lace holes, symmetric mirror vertical axis, "
        f"repeatable horizontally, ultra detailed, professional photography, "
        f"no text, no logos, no cartoon style, textile material"
    )
    return prompt


def build_negative_prompt() -> str:
    """
    Builds negative prompt to avoid unwanted elements.
    
    Returns:
        Negative prompt string
    """
    negative = (
        "text, logo, watermark, signature, cartoon, drawing, illustration, "
        "sketch, painting, digital art, low quality, blurry, distorted, "
        "asymmetric, non-repeating, solid background"
    )
    return negative

