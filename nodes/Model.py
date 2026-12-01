# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
import os
import re
import urllib.request
from tqdm import tqdm
import folder_paths
# ---------------------------------------------------------------------------

class AnyType(str):
    """Wildcard type that matches any ComfyUI socket type in backend validation."""
    def __ne__(self, __value: object) -> bool:
        return False


ANY_TYPE = AnyType("*")
# ---------------------------------------------------------------------------
# Select CLIP Model (Outputs clip_name combo & STRING)
# v2.0.0 Added  
# ---------------------------------------------------------------------------
class MarCLIPSelect:
    DESCRIPTION = (
        "Select a CLIP / Text Encoder model and output its selection to attach "
        "to a Load CLIP node alongside its filename as a standard STRING."
    )

    @classmethod
    def INPUT_TYPES(cls):
        # Scans ComfyUI/models/clip/ (and text_encoders)
        clip_list = folder_paths.get_filename_list("clip")
        if not clip_list:
            clip_list = ["None"]

        return {
            "required": {
                "clip_name": (
                    clip_list,
                    {
                        "default": clip_list[0],
                        "tooltip": "Select a CLIP model from your models/clip directory."
                    }
                ),
            }
        }

    # "*" allows connecting directly to Load CLIP / DualCLIPLoader clip_name inputs
    RETURN_TYPES = (ANY_TYPE, "STRING", "STRING")
    RETURN_NAMES = ("clip_name", "clip_name_str", "clip_name_no_ext")

    OUTPUT_TOOLTIPS = (
        "Connect directly to the converted clip_name input on a Load CLIP node.",
        "The full CLIP filename as a standard STRING (e.g., 'clip_l.safetensors').",
        "The CLIP filename without its extension as a STRING (e.g., 'clip_l')."
    )

    FUNCTION = "get_clip_name"
    CATEGORY = "MDSNodes/Model"

    def get_clip_name(self, clip_name):
        clean_name = str(clip_name) if clip_name is not None else ""
        clip_no_ext = os.path.splitext(clean_name)[0]
        return (clip_name, clean_name, clip_no_ext)
# ---------------------------------------------------------------------------
# To get control_net_name as STRING
# ---------------------------------------------------------------------------
class MarControlNetSelect:
    # Main Node Description (Shows in search dialog and "Node Info" panel)
    DESCRIPTION = "Allows you to easily select a ControlNet model name and connect it directly to the Load ControlNet Model node."

    @classmethod
    def INPUT_TYPES(cls):
        cnet_list = folder_paths.get_filename_list("controlnet")
        if not cnet_list:
            cnet_list = ["None"]

        return {
            "required": {
                "control_net_name": (
                    cnet_list,
                    {
                        "default": cnet_list[0],
                        "tooltip": "Select a ControlNet model file from your models/controlnet directory."
                    }
                ),
            }
        }

    # COMBO allows nodes expecting a dropdown selection list to accept it
    RETURN_TYPES = (ANY_TYPE, "STRING", "STRING",)
    RETURN_NAMES = ("control_net_name", "control_net_name (STRING)", "control_net_name_no_ext (STRING)",)
    
    # Tooltips for the output slots
    OUTPUT_TOOLTIPS = (
        "Passes the raw combo selection to nodes expecting a ControlNet name.",
        "The full filename as a standard STRING (e.g. 'control_v11p_sd15_canny.pth').",
        "The filename without the file extension as a STRING (e.g. 'control_v11p_sd15_canny')."
    )

    FUNCTION = "get_name"
    CATEGORY = "MDSNodes/Model"

    def get_name(self, control_net_name):
        clean_name = str(control_net_name) if control_net_name is not None else ""
        # Extract the base filename without its extension
        control_net_name_no_ext = os.path.splitext(clean_name)[0]
        
        # Returns COMBO, full string, and string without extension
        return (control_net_name, clean_name, control_net_name_no_ext)
# ---------------------------------------------------------------------------
# Select Diffusion Model (Outputs CKPT_NAME & UNET_NAME)
# Added v1.0.9
# ---------------------------------------------------------------------------
class MarSelectDiffusionModel:
    # Main Node Description (Shows in search dialog and "Node Info" panel)
    DESCRIPTION = "Select a diffusion/UNET model and output its filename as CKPT_NAME and UNET_NAME (e.g. for RGTHREE_CONTEXT)."
    # --------------------------
    @classmethod
    def INPUT_TYPES(cls):
        unet_list = folder_paths.get_filename_list("diffusion_models")
        if not unet_list:
            unet_list = ["None"]

        return {
            "required": {
                "unet_name": (
                    unet_list,
                    {
                        "default": unet_list[0],
                        "tooltip": "Select the diffusion / UNET model file whose filename you want to extract."
                    }
                ),
            }
        }

    RETURN_TYPES = (ANY_TYPE, ANY_TYPE)
    RETURN_NAMES = ("CKPT_NAME", "UNET_NAME")
    
    OUTPUT_TOOLTIPS = (
        "The selected model filename passed forward as CKPT_NAME (wildcard/string).",
        "The selected model filename passed forward as UNET_NAME (wildcard/string)."
    )
    
    FUNCTION = "get_name"
    CATEGORY = "MDSNodes/Model"

    def get_name(self, unet_name):
        return (unet_name, unet_name)
# ---------------------------------------------------------------------------
# Top Upscale Models Selector with Auto-Download & Status. to be connected to 
# the model_name of the Load Upscale Model.
# Added v1.0.9
# ---------------------------------------------------------------------------
# Updated exact registry with verified direct download URLs
UPSCALE_MODELS_REGISTRY = {
    "4x-UltraSharp.safetensors": {
        "url": "https://huggingface.co/Kim2091/UltraSharp/resolve/main/4x-UltraSharp.safetensors",
        "directory": "upscale_models"
    },
    "4xRealWebPhoto_v4_dat2.safetensors": {
        "url": "https://huggingface.co/Phips/4xRealWebPhoto_v4_dat2/resolve/main/4xRealWebPhoto_v4_dat2.safetensors",
        "directory": "upscale_models"
    },
    "4xNomos8kDAT.safetensors": {
        "url": "https://huggingface.co/Phips/4xNomos8kDAT/resolve/main/4xNomos8kDAT.safetensors",
        "directory": "upscale_models"
    },
    "4xNomos8k_atd_jpg.safetensors": {
        "url": "https://huggingface.co/Phips/4xNomos8k_atd_jpg/resolve/main/4xNomos8k_atd_jpg.safetensors",
        "directory": "upscale_models"
    },
    "4x_NMKD-Siax_200k.pth": {
        "url": "https://huggingface.co/gemasai/4x_NMKD-Siax_200k/resolve/main/4x_NMKD-Siax_200k.pth",
        "directory": "upscale_models"
    },
    "4x-AnimeSharp.safetensors": {
        "url": "https://huggingface.co/Kim2091/AnimeSharp/resolve/main/4x-AnimeSharp.safetensors",
        "directory": "upscale_models"
    }
    
}


def download_file_with_headers(url, dest_path, filename):
    """Downloads a file with proper browser headers and chunking to avoid blocks/redirect errors."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "*/*"
    }
    req = urllib.request.Request(url, headers=headers)
    
    temp_path = dest_path + ".tmp"
    with urllib.request.urlopen(req, timeout=60) as response:
        total_size = int(response.info().get('Content-Length', 0))
        chunk_size = 1024 * 1024  # 1MB chunks
        
        with open(temp_path, 'wb') as out_file, tqdm(
            desc=f"Downloading {filename}",
            total=total_size,
            unit='B',
            unit_scale=True,
            unit_divisor=1024
        ) as bar:
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                out_file.write(chunk)
                bar.update(len(chunk))
                
    os.replace(temp_path, dest_path)


class MarTopUpscaleModelsSelector:
    DESCRIPTION = "Selects an upscale model, displays availability status at the end, auto-downloads if missing, and outputs the clean filename. To be connected to the model_name of the Load Upscale Model"

    @classmethod
    def get_upscale_dir(cls):
        folder_list = folder_paths.get_folder_paths("upscale_models")
        if folder_list:
            return folder_list[0]
        return os.path.join(folder_paths.models_dir, "upscale_models")

    @classmethod
    def INPUT_TYPES(cls):
        save_dir = cls.get_upscale_dir()
        existing_files = set(os.listdir(save_dir)) if os.path.exists(save_dir) else set()

        dropdown_options = []
        for model_name in UPSCALE_MODELS_REGISTRY.keys():
            status = "[AVAILABLE]" if model_name in existing_files else "[DOWNLOADABLE]"
            # Format: Model name - [STATUS]
            dropdown_options.append(f"{model_name} - {status}")

        return {
            "required": {
                "model_name": (
                    dropdown_options,
                    {
                        "default": dropdown_options[0],
                        "tooltip": "Select an upscale model. If ending in [DOWNLOADABLE], clicking 'Queue Prompt' will auto-download it."
                    }
                ),
            }
        }

    RETURN_TYPES = (ANY_TYPE,)
    RETURN_NAMES = ("MODEL_NAME",)
    OUTPUT_NODE = True
    OUTPUT_TOOLTIPS = ("The clean model filename passed forward as a string/universal stream. to be connected to the model_name of the Load Upscale Model",)

    FUNCTION = "get_name"
    CATEGORY = "MDSNodes/Model"

    @classmethod
    def VALIDATE_INPUTS(cls, model_name):
        clean_model_name = re.sub(r"\s*-\s*\[.*?\]$", "", str(model_name)).strip()
        clean_model_name = re.sub(r"^\[.*?\]\s*", "", clean_model_name).strip()
        if clean_model_name in UPSCALE_MODELS_REGISTRY:
            return True
        return f"Invalid upscale model selection: '{model_name}'"

    def get_name(self, model_name):
        # Strip suffix " - [AVAILABLE]" or " - [DOWNLOADABLE]"
        clean_model_name = re.sub(r"\s*-\s*\[.*?\]$", "", str(model_name)).strip()
        # Fallback for old prefix format if already placed in a workflow
        clean_model_name = re.sub(r"^\[.*?\]\s*", "", clean_model_name).strip()
        
        save_dir = self.get_upscale_dir()
        os.makedirs(save_dir, exist_ok=True)
        target_path = os.path.join(save_dir, clean_model_name)
        
        model_info = UPSCALE_MODELS_REGISTRY.get(clean_model_name)
        downloaded = False

        # Download if file is not present in upscale_models
        if not os.path.exists(target_path):
            if not model_info:
                raise FileNotFoundError(f"[MarNodes] Model '{clean_model_name}' not found and has no download configuration.")
            
            url = model_info["url"]
            print(f"\n[MarNodes] Model '{clean_model_name}' is missing. Starting download from: {url}")
            
            try:
                download_file_with_headers(url, target_path, clean_model_name)
                downloaded = True
                print(f"[MarNodes] Download complete: saved to {target_path}\n")
            except Exception as e:
                temp_path = target_path + ".tmp"
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                raise RuntimeError(f"[MarNodes] Failed to download {clean_model_name}: {e}")

        status_text = "Status: Downloaded successfully" if downloaded else f"Status: Model exists locally ({clean_model_name})"

        return {
            "ui": {"text": [status_text]},
            "result": (clean_model_name,)
        }
# ---------------------------------------------------------------------------
# 3-LoRA Selector with Context Router
# v2.0.0 Added  
# -----------------------------------------------------------------

def get_lora_list():
    # Scans ComfyUI/models/loras/ to match native Load LoRA COMBO[STRING]
    lora_list = folder_paths.get_filename_list("loras")
    return lora_list if lora_list else ["None"]


class MarLoraSelector:
    DESCRIPTION = (
        "Select 3 LoRAs with individual ON/OFF switches, model strengths, and CLIP strengths, "
        "and bundle them into an RGTHREE_CONTEXT pipe."
    )

    @classmethod
    def INPUT_TYPES(cls):
        lora_combo = get_lora_list()
        default_lora = lora_combo[0]

        return {
            "required": {
                # --- LoRA 1 ---
                "enable_1": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "label_on": "ON",
                        "label_off": "OFF",
                        "tooltip": "Enable or disable LoRA 1. When OFF, outputs 0.0 strengths and locks selection.",
                    },
                ),
                "lora_name_1": (
                    lora_combo,
                    {"default": default_lora, "tooltip": "Select the first LoRA file."},
                ),
                "strength_1": (
                    "FLOAT",
                    {
                        "default": 1.0,
                        "min": -10.0,
                        "max": 10.0,
                        "step": 0.05,
                        "tooltip": "Model strength for LoRA 1.",
                    },
                ),
                "clip_strength_1": (
                    "FLOAT",
                    {
                        "default": 1.0,
                        "min": -10.0,
                        "max": 10.0,
                        "step": 0.05,
                        "tooltip": "CLIP strength for LoRA 1.",
                    },
                ),
                # --- LoRA 2 ---
                "enable_2": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "label_on": "ON",
                        "label_off": "OFF",
                        "tooltip": "Enable or disable LoRA 2. When OFF, outputs 0.0 strengths and locks selection.",
                    },
                ),
                "lora_name_2": (
                    lora_combo,
                    {"default": default_lora, "tooltip": "Select the second LoRA file."},
                ),
                "strength_2": (
                    "FLOAT",
                    {
                        "default": 1.0,
                        "min": -10.0,
                        "max": 10.0,
                        "step": 0.05,
                        "tooltip": "Model strength for LoRA 2.",
                    },
                ),
                "clip_strength_2": (
                    "FLOAT",
                    {
                        "default": 1.0,
                        "min": -10.0,
                        "max": 10.0,
                        "step": 0.05,
                        "tooltip": "CLIP strength for LoRA 2.",
                    },
                ),
                # --- LoRA 3 ---
                "enable_3": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "label_on": "ON",
                        "label_off": "OFF",
                        "tooltip": "Enable or disable LoRA 3. When OFF, outputs 0.0 strengths and locks selection.",
                    },
                ),
                "lora_name_3": (
                    lora_combo,
                    {"default": default_lora, "tooltip": "Select the third LoRA file."},
                ),
                "strength_3": (
                    "FLOAT",
                    {
                        "default": 1.0,
                        "min": -10.0,
                        "max": 10.0,
                        "step": 0.05,
                        "tooltip": "Model strength for LoRA 3.",
                    },
                ),
                "clip_strength_3": (
                    "FLOAT",
                    {
                        "default": 1.0,
                        "min": -10.0,
                        "max": 10.0,
                        "step": 0.05,
                        "tooltip": "CLIP strength for LoRA 3.",
                    },
                ),
            },
            "optional": {
                "base_ctx": (
                    "RGTHREE_CONTEXT",
                    {"tooltip": "Optional upstream CONTEXT pipe to merge with these LoRA selections."},
                ),
            },
        }

    RETURN_TYPES = ("RGTHREE_CONTEXT",)
    RETURN_NAMES = ("CONTEXT",)
    OUTPUT_TOOLTIPS = (
        "CONTEXT pipe containing the 3 selected LoRAs and their model/CLIP strengths.",
    )

    FUNCTION = "select_loras"
    CATEGORY = "MDSNodes/Model"

    def select_loras(
        self,
        enable_1,
        lora_name_1,
        strength_1,
        clip_strength_1,
        enable_2,
        lora_name_2,
        strength_2,
        clip_strength_2,
        enable_3,
        lora_name_3,
        strength_3,
        clip_strength_3,
        base_ctx=None,
    ):
        # Preserve upstream context values if connected, otherwise create a new dict
        ctx = dict(base_ctx) if isinstance(base_ctx, dict) else {}

        ctx["enable_1"] = bool(enable_1)
        ctx["lora_name_1"] = lora_name_1
        ctx["strength_1"] = float(strength_1) if enable_1 else 0.0
        ctx["clip_strength_1"] = float(clip_strength_1) if enable_1 else 0.0

        ctx["enable_2"] = bool(enable_2)
        ctx["lora_name_2"] = lora_name_2
        ctx["strength_2"] = float(strength_2) if enable_2 else 0.0
        ctx["clip_strength_2"] = float(clip_strength_2) if enable_2 else 0.0

        ctx["enable_3"] = bool(enable_3)
        ctx["lora_name_3"] = lora_name_3
        ctx["strength_3"] = float(strength_3) if enable_3 else 0.0
        ctx["clip_strength_3"] = float(clip_strength_3) if enable_3 else 0.0

        return (ctx,)
# ---------------------------------------------------------------------------
# BBOX & SAM Model Selector
# Dropdown selector for Ultralytics BBOX detector models and SAM models,
# outputting wildcard sockets (for UltralyticsDetectorProvider & SAMLoader)
# and clean STRING model names.
# v2.0.0 Added  
# ---------------------------------------------------------------------------
class MarBBoxAndSAMModelSelector:
    DESCRIPTION = (
        "Select a BBOX detector model (Ultralytics) and a SAM model from "
        "installed model folders, and output both as combo-compatible sockets "
        "(for UltralyticsDetectorProvider and SAMLoader) and clean STRING model names."
    )

    @classmethod
    def _get_bbox_models(cls):
        models = set()

        # Check Impact Pack registered folder keys if available
        for key in ("ultralytics_bbox", "ultralytics"):
            try:
                for item in folder_paths.get_filename_list(key):
                    normalized = item.replace("\\", "/")
                    if key == "ultralytics_bbox" and not normalized.startswith("bbox/"):
                        normalized = f"bbox/{normalized}"
                    if normalized.startswith("bbox/"):
                        models.add(normalized)
            except Exception:
                pass

        # Fallback direct scan of models/ultralytics/bbox
        bbox_dir = os.path.join(folder_paths.models_dir, "ultralytics", "bbox")
        if os.path.isdir(bbox_dir):
            valid_exts = {".pt", ".pth", ".onnx", ".engine"}
            for root, _, files in os.walk(bbox_dir):
                for f in files:
                    if os.path.splitext(f)[1].lower() in valid_exts:
                        rel_path = os.path.relpath(os.path.join(root, f), bbox_dir)
                        models.add(f"bbox/{rel_path.replace(os.sep, '/')}")

        sorted_models = sorted(models)
        return sorted_models if sorted_models else ["none"]

    @classmethod
    def _get_sam_models(cls):
        models = set()

        try:
            for item in folder_paths.get_filename_list("sams"):
                models.add(item.replace("\\", "/"))
        except Exception:
            pass

        # Fallback direct scan of models/sams
        sams_dir = os.path.join(folder_paths.models_dir, "sams")
        if os.path.isdir(sams_dir):
            valid_exts = {".pt", ".pth", ".safetensors", ".onnx"}
            for root, _, files in os.walk(sams_dir):
                for f in files:
                    if os.path.splitext(f)[1].lower() in valid_exts:
                        rel_path = os.path.relpath(os.path.join(root, f), sams_dir)
                        models.add(rel_path.replace(os.sep, "/"))

        sorted_models = sorted(models)
        return sorted_models if sorted_models else ["none"]

    @classmethod
    def INPUT_TYPES(cls):
        bbox_models = cls._get_bbox_models()
        sam_models = cls._get_sam_models()

        return {
            "required": {
                "bbox_model_name": (
                    bbox_models,
                    {
                        "tooltip": "Select the Ultralytics BBOX detector model (e.g., bbox/face_yolov8m.pt)."
                    },
                ),
                "sam_model_name": (
                    sam_models,
                    {
                        "tooltip": "Select the Segment Anything Model (SAM) file."
                    },
                ),
            }
        }

    CATEGORY = "MDSNodes/Detailer"
    RETURN_TYPES = (ANY_TYPE, ANY_TYPE, "STRING", "STRING")
    RETURN_NAMES = ("bbox_model", "sam_model", "bbox_model_name", "sam_model_name")

    OUTPUT_TOOLTIPS = (
        "Selected BBOX model value (connect to UltralyticsDetectorProvider model_name).",
        "Selected SAM model value (connect to SAMLoader model_name).",
        "Selected Ultralytics BBOX detector file name only (e.g., face_yolov8m.pt).",
        "Selected SAM model file name (STRING).",
    )

    FUNCTION = "get_model_names"

    @classmethod
    def VALIDATE_INPUTS(cls, bbox_model_name, sam_model_name):
        return True

    def get_model_names(self, bbox_model_name, sam_model_name):
        bbox_str = (
            ""
            if not bbox_model_name or bbox_model_name == "none"
            else os.path.basename(str(bbox_model_name))
        )
        sam_str = (
            ""
            if not sam_model_name or sam_model_name == "none"
            else os.path.basename(str(sam_model_name))
        )
        return (bbox_model_name, sam_model_name, bbox_str, sam_str)
# ---------------------------------------------------------------------------
# Embedding Selector (Prompt Prefix): 
# Prepends a selected Textual Inversion embedding tag to the beginning of an 
# input prompt, with an ON/OFF passthrough toggle
# v2.0.0 Added  
# ---------------------------------------------------------------------------
class MarEmbeddingSelector:
    DESCRIPTION = "Prepends a selected Textual Inversion embedding tag to the beginning of an input prompt, with an ON/OFF passthrough toggle."

    @classmethod
    def INPUT_TYPES(cls):
        embeddings = folder_paths.get_filename_list("embeddings")
        embedding_options = ["None"] + embeddings

        return {
            "required": {
                "prompt": (
                    "STRING",
                    {
                        "default": "",
                        "forceInput": True,
                        "tooltip": "Incoming prompt string to prepend the embedding tag to."
                    }
                ),
                "enabled": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "label_on": "ON",
                        "label_off": "OFF",
                        "tooltip": "Toggle the embedding on or off. When OFF, the input prompt passes through unchanged."
                    }
                ),
                "embedding_name": (
                    embedding_options,
                    {
                        "default": "None",
                        "tooltip": "Select a Textual Inversion embedding from models/embeddings."
                    }
                ),
                "weight": (
                    "FLOAT",
                    {
                        "default": 1.0,
                        "min": 0.0,
                        "max": 5.0,
                        "step": 0.05,
                        "round": 0.01,
                        "tooltip": "Strength multiplier for the embedding tag."
                    }
                ),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    OUTPUT_TOOLTIPS = ("The final prompt with the embedding tag prepended, or the original prompt when OFF.",)

    FUNCTION = "add_embedding"
    CATEGORY = "MDSNodes/Model"

    def add_embedding(self, prompt, enabled, embedding_name, weight):
        raw_prompt = str(prompt) if prompt is not None else ""

        # Pass through unchanged when toggled OFF, set to None, or weight is 0
        if not enabled or embedding_name == "None" or weight <= 0.0:
            return (raw_prompt,)

        clean_name = os.path.splitext(embedding_name)[0]

        if round(weight, 2) == 1.0:
            tag = f"embedding:{clean_name}"
        else:
            tag = f"(embedding:{clean_name}:{weight:.2f})"

        base_prompt = raw_prompt.strip()
        combined = f"{tag}, {base_prompt}" if base_prompt else tag

        return (combined,)
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------