"""ComfyUI Recap: tu año en ComfyUI (estilo "Wrapped"), a partir de la carpeta output."""

from .recap_scan import RecapScan
from .recap_prompts import RecapImagePrompts, RecapVideoPrompt
from .recap_render import RecapAnimate

NODE_CLASS_MAPPINGS = {
    "RecapScan": RecapScan,
    "RecapImagePrompts": RecapImagePrompts,
    "RecapVideoPrompt": RecapVideoPrompt,
    "RecapAnimate": RecapAnimate,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RecapScan": "Recap · Scan outputs",
    "RecapImagePrompts": "Recap · Slide prompts (MOSS)",
    "RecapVideoPrompt": "Recap · Video prompt (MiniMax H3)",
    "RecapAnimate": "Recap · Animate & save video",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
