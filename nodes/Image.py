# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# Loads an image from the input folder and outputs the decoded tensor, alpha
# mask, and full absolute file path string.
# v1.0.9 Added 8/18/26
# v2.0.0 Added "none" as the first dropdown option to output an empty image tensor
#        Removed full_path/directory outputs, renamed filename to FILEPATH, and
#        updated FILEPATH to output the full absolute path.
# ---------------------------------------------------------------------------
import os
import hashlib
import torch
import numpy as np
from PIL import Image, ImageOps, ImageSequence
import folder_paths
import re
import comfy.model_management
# ---------------------------------------------------------------------------
try:
    import node_helpers
except ImportError:
    node_helpers = None
# ---------------------------------------------------------------------------
class MarLoadImageWithPath:
    DESCRIPTION = (
        "Loads an image from the input folder and outputs the decoded tensor, "
        "alpha mask, and full absolute file path string."
    )

    @classmethod
    def INPUT_TYPES(cls):
        input_dir = folder_paths.get_input_directory()
        files = []
        if os.path.exists(input_dir):
            files = [
                f for f in os.listdir(input_dir)
                if os.path.isfile(os.path.join(input_dir, f))
            ]
        image_options = ["none"] + sorted(
            [f for f in files if f.lower() != "none"]
        )
        return {
            "required": {
                "image": (
                    image_options,
                    {
                        "image_upload": True,
                        "tooltip": "Select 'none' for an empty image, pick an existing image from the input directory, or upload a new file."
                    }
                )
            }
        }

    CATEGORY = "MDSNodes/Image"
    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("IMAGE", "MASK", "FILEPATH")

    OUTPUT_TOOLTIPS = (
        "The decoded image tensor (RGB) formatted for VAE, ControlNet, or upscalers.",
        "The alpha transparency mask channel (inverted for inpainting).",
        "The full absolute file path on disk (e.g., E:\\ComfyUI\\ComfyUI\\input\\photo.png)."
    )

    FUNCTION = "load_image"

    @classmethod
    def VALIDATE_INPUTS(cls, image):
        # Always return True to bypass ComfyUI's pre-execution "value not available" check
        return True

    @staticmethod
    def _pillow_call(fn, arg):
        if node_helpers is not None and hasattr(node_helpers, "pillow"):
            return node_helpers.pillow(fn, arg)
        return fn(arg)

    def _empty_fallback(self):
        """Returns empty placeholder image, mask, and blank path string."""
        empty_image = torch.zeros((1, 64, 64, 3), dtype=torch.float32, device="cpu")
        empty_mask = torch.zeros((1, 64, 64), dtype=torch.float32, device="cpu")
        return (empty_image, empty_mask, "")

    def load_image(self, image):
        if not image or str(image).strip().lower() == "none":
            return self._empty_fallback()

        try:
            image_path = folder_paths.get_annotated_filepath(image)
        except Exception:
            return self._empty_fallback()

        # Check if the resolved file actually exists on disk
        if not image_path or not os.path.isfile(image_path):
            return self._empty_fallback()

        try:
            excluded_formats = ["MPO"]
            with self._pillow_call(Image.open, image_path) as img:
                img_format = img.format
                output_images = []
                output_masks = []
                w, h = None, None

                for i in ImageSequence.Iterator(img):
                    i = self._pillow_call(ImageOps.exif_transpose, i)

                    if i.mode == "I":
                        i = i.point(lambda p: p * (1 / 255))

                    image_rgb = i.convert("RGB")

                    if len(output_images) == 0:
                        w = image_rgb.size[0]
                        h = image_rgb.size[1]

                    if image_rgb.size[0] != w or image_rgb.size[1] != h:
                        continue

                    image_tensor = np.array(image_rgb).astype(np.float32) / 255.0
                    image_tensor = torch.from_numpy(image_tensor)[None,]

                    # Extract alpha transparency mask channel
                    if "A" in i.getbands():
                        mask = np.array(i.getchannel("A")).astype(np.float32) / 255.0
                        mask = 1.0 - torch.from_numpy(mask)
                    elif i.mode == "P" and "transparency" in i.info:
                        mask = np.array(i.convert("RGBA").getchannel("A")).astype(np.float32) / 255.0
                        mask = 1.0 - torch.from_numpy(mask)
                    else:
                        mask = torch.zeros((h, w), dtype=torch.float32, device="cpu")

                    output_images.append(image_tensor)
                    output_masks.append(mask.unsqueeze(0))

            if not output_images:
                return self._empty_fallback()

            if len(output_images) > 1 and img_format not in excluded_formats:
                output_image = torch.cat(output_images, dim=0)
                output_mask = torch.cat(output_masks, dim=0)
            else:
                output_image = output_images[0]
                output_mask = output_masks[0]

            full_path = os.path.abspath(image_path)

            return (output_image, output_mask, str(full_path))

        except Exception:
            return self._empty_fallback()

    @classmethod
    def IS_CHANGED(cls, image):
        if not image or str(image).strip().lower() == "none":
            return "none"
        try:
            image_path = folder_paths.get_annotated_filepath(image)
            if image_path and os.path.isfile(image_path):
                m = hashlib.sha256()
                with open(image_path, "rb") as f:
                    m.update(f.read())
                return m.digest().hex()
        except Exception:
            pass
        return float("nan")
# ---------------------------------------------------------------------------
# Resolution Hub node that provides preset dimensions with aspect ratios,
# clip_scale, and batch_size, outputting a LATENT tensor along with scaled
# CLIP_WIDTH and CLIP_HEIGHT values.
# v2.0.0 Added
# ---------------------------------------------------------------------------
class MarResolutionHub:
    DESCRIPTION = (
        "Select preset base dimensions (with aspect ratio), clip scale factor, "
        "and batch size to generate a LATENT tensor and scaled CLIP_WIDTH / "
        "CLIP_HEIGHT values."
    )

    PRESETS = [
        "1536 \u00d7 640 (21:9 landscape)",
        "1344 \u00d7 768 (16:9 landscape)",
        "1216 \u00d7 832 (3:2 landscape)",
        "1152 \u00d7 896 (4:3 landscape)",
        "1024 \u00d7 1024 (1:1 square)",
        "896 \u00d7 1152 (3:4 portrait)",
        "832 \u00d7 1216 (2:3 portrait)",
        "768 \u00d7 1344 (9:16 portrait)",
        "640 \u00d7 1536 (9:21 portrait)",
    ]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "dimensions": (
                    cls.PRESETS,
                    {
                        "default": "640 \u00d7 1536 (9:21 portrait)",
                        "tooltip": "Select target width \u00d7 height resolution and aspect ratio preset.",
                    },
                ),
                "clip_scale": (
                    "FLOAT",
                    {
                        "default": 1.5,
                        "min": 0.1,
                        "max": 8.0,
                        "step": 0.1,
                        "round": 0.1,
                        "tooltip": "Multiplier applied to base width and height for CLIP_WIDTH and CLIP_HEIGHT.",
                    },
                ),
                "batch_size": (
                    "INT",
                    {
                        "default": 1,
                        "min": 1,
                        "max": 64,
                        "step": 1,
                        "tooltip": "Number of latent images to generate in the batch.",
                    },
                ),
            }
        }

    CATEGORY = "MDSNodes/Image"
    RETURN_TYPES = ("LATENT", "INT", "INT")
    RETURN_NAMES = ("LATENT", "CLIP_WIDTH", "CLIP_HEIGHT")

    OUTPUT_TOOLTIPS = (
        "Empty latent batch matching the selected dimensions and batch_size.",
        "Scaled CLIP width in pixels (width * clip_scale, aligned to 8).",
        "Scaled CLIP height in pixels (height * clip_scale, aligned to 8).",
    )

    FUNCTION = "generate"

    @staticmethod
    def _parse_dimensions(dim_str):
        match = re.search(r"(\d+)\s*[\xd7xX*]\s*(\d+)", str(dim_str or ""))
        if match:
            return int(match.group(1)), int(match.group(2))
        return 640, 1536

    def generate(self, dimensions, clip_scale, batch_size):
        width, height = self._parse_dimensions(dimensions)
        scale = round(float(clip_scale), 1)
        batch = int(batch_size)

        clip_width = max(8, int(round((width * scale) / 8.0) * 8))
        clip_height = max(8, int(round((height * scale) / 8.0) * 8))

        latent_w = max(1, width // 8)
        latent_h = max(1, height // 8)
        device = comfy.model_management.intermediate_device()
        latent = torch.zeros(
            [batch, 4, latent_h, latent_w],
            device=device,
        )

        return ({"samples": latent}, int(clip_width), int(clip_height))
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
