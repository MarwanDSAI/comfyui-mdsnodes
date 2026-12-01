# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
import gc
import hashlib
import os
import torch
import comfy.model_management
import comfy.samplers
import comfy.sd
import folder_paths
# Civitai -------------------------------------------------------------------

# ---------------------------------------------------------------------------
class AnyType(str):
    """Wildcard type that matches any ComfyUI socket type in backend validation."""
    def __ne__(self, __value: object) -> bool:
        return False


ANY_TYPE = AnyType("*")

# In-memory cache for Civitai AutoV2 10-char SHA256 hashes: {(abspath, mtime, size): hash_str}
_MODEL_HASH_CACHE = {}
# ---------------------------------------------------------------------------
def _get_civitai_autov2_hash(file_path, node_label="MDSNodes"):
    """Calculates and caches the 10-character Civitai AutoV2 SHA256 hash for a model file."""
    if not file_path or not os.path.isfile(file_path):
        return ""
    try:
        abs_path = os.path.abspath(file_path)
        stat = os.stat(abs_path)
        cache_key = (abs_path, stat.st_mtime, stat.st_size)
        if cache_key in _MODEL_HASH_CACHE:
            return _MODEL_HASH_CACHE[cache_key]

        sha256 = hashlib.sha256()
        with open(abs_path, "rb") as f:
            # Read the file in 4MB chunks to prevent memory spikes
            for chunk in iter(lambda: f.read(4194304), b""):
                sha256.update(chunk)

        calculated_hash = sha256.hexdigest()[:10]
        _MODEL_HASH_CACHE[cache_key] = calculated_hash
        return calculated_hash
    except Exception as e:
        print(f"[{node_label}] Error calculating model hash: {e}")
        return ""

# ---------------------------------------------------------------------------
def _format_metadata_with_hash(metadata, calculated_hash):
    """Appends 'Model hash [xxxxxxxxxx]' to the user's metadata string."""
    base_meta = str(metadata).strip() if metadata else ""
    hash_injection = f"Model hash [{calculated_hash}]" if calculated_hash else ""
    if base_meta and hash_injection:
        return f"{base_meta}; {hash_injection}"
    if hash_injection:
        return hash_injection
    return base_meta
# --------------------------------Civitai---------------------------------

# ---------------------------------------------------------------------------
# Central parameter hub that loads a checkpoint and routes MODEL, CLIP, VAE,
# sampling settings, prompts, and metadata across workflows.
# Added v1.0.14; Updated v1.8.0 9/15/26 to include hashtag
# ---------------------------------------------------------------------------
class MarLoadCheckpointHubPro:
    DESCRIPTION = "Central parameter hub that loads a checkpoint and routes MODEL, CLIP, VAE, steps, refiner steps, CFG, sampler algorithm, scheduler curve, denoise values, positive/negative prompts, and metadata across workflows."

    @classmethod
    def INPUT_TYPES(cls):
        ckpt_list = folder_paths.get_filename_list("checkpoints")
        if not ckpt_list:
            ckpt_list = ["None"]

        return {
            "required": {
                "ckpt_name": (ckpt_list, {
                    "default": ckpt_list[0],
                    "tooltip": "Select the base checkpoint diffusion model file from your models/checkpoints folder."
                }),
                "steps": ("INT", {
                    "default": 20,
                    "min": 1,
                    "max": 10000,
                    "step": 1,
                    "tooltip": "The total number of sampling/denoising steps for base generation."
                }),
                "step_refiner": ("INT", {
                    "default": 10,
                    "min": 0,
                    "max": 10000,
                    "step": 1,
                    "tooltip": "Target step count for refiner passes or the step transition threshold for multi-pass pipelines."
                }),
                "cfg": ("FLOAT", {
                    "default": 7.0,
                    "min": 0.0,
                    "max": 100.0,
                    "step": 0.1,
                    "round": 0.01,
                    "tooltip": "Classifier-Free Guidance (CFG) scale. Controls how strictly the model adheres to your prompt."
                }),
                "sampler_name": (comfy.samplers.SAMPLER_NAMES, {
                    "tooltip": "The mathematical sampling algorithm used to generate or denoise the image (e.g., euler, dpmpp_2m)."
                }),
                "scheduler": (comfy.samplers.SCHEDULER_NAMES, {
                    "tooltip": "The noise scheduling rate/curve across the steps (e.g., normal, karras, sgm_uniform, simple)."
                }),
                "denoise": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01,
                    "round": 0.01,
                    "tooltip": "Denoise strength. Set to 1.0 for initial txt2img generation, or 0.20-0.60 for img2img / upscaling."
                }),
                "positive_prompt": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "dynamicPrompts": True,
                    "tooltip": "Enter positive prompt text. Expanding the node will enlarge this text box."
                }),
                "negative_prompt": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "dynamicPrompts": True,
                    "tooltip": "Enter negative prompt text. Expanding the node will enlarge this text box."
                }),
                "metadata": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Single-line metadata text or workflow tags to pass downstream."
                }),
            }
        }

    # Output data types
    RETURN_TYPES = (
        "MODEL",
        "CLIP",
        "VAE",
        "INT",                                          # steps
        "INT",                                          # step_refiner
        "FLOAT",                                        # cfg
        ANY_TYPE,                                       # ckpt_name (WILDCARD - safe when checkpoints folder is empty)
        comfy.samplers.SAMPLER_NAMES,                   # sampler_name (COMBO)
        comfy.samplers.SCHEDULER_NAMES,                 # scheduler (COMBO)
        "FLOAT",                                        # denoise
        "STRING",                                       # positive_prompt
        "STRING",                                       # negative_prompt
        "STRING",                                       # metadata
    )

    # Output pin labels
    RETURN_NAMES = (
        "MODEL",
        "CLIP",
        "VAE",
        "steps",
        "step_refiner",
        "cfg",
        "ckpt_name",
        "sampler_name",
        "scheduler",
        "denoise",
        "positive_prompt",
        "negative_prompt",
        "metadata",
    )

    # Hover tooltips for output pins
    OUTPUT_TOOLTIPS = (
        "The loaded diffusion model.",
        "The loaded CLIP model for text encoding.",
        "The loaded VAE model for image encoding/decoding.",
        "Base generation step count (INT).",
        "Refiner step count or threshold (INT).",
        "Classifier-Free Guidance scale (FLOAT).",
        "The selected checkpoint filename (COMBO slot for external Checkpoint Loaders).",
        "Sampler algorithm name (COMBO slot for KSampler / SamplerSelect).",
        "Scheduler curve type (COMBO slot for KSampler / BasicScheduler).",
        "Denoise strength multiplier (FLOAT).",
        "Positive prompt string (connect to CLIP Text Encode).",
        "Negative prompt string (connect to CLIP Text Encode).",
        "Passthrough metadata string with injected model hash.",
    )

    FUNCTION = "load_and_get_params"
    CATEGORY = "MDSNodes/Loaders"

    def load_and_get_params(
        self,
        ckpt_name,
        steps,
        step_refiner,
        cfg,
        sampler_name,
        scheduler,
        denoise,
        positive_prompt,
        negative_prompt,
        metadata
    ):
        # Resolve full path and validate checkpoint existence
        ckpt_path = folder_paths.get_full_path("checkpoints", ckpt_name)
        if not ckpt_path or not os.path.isfile(ckpt_path):
            raise FileNotFoundError(f"[LoadCheckpointHubPro] Checkpoint file not found: '{ckpt_name}'")

        # Calculate/fetch cached Civitai AutoV2 10-char SHA256 hash and format metadata
        calculated_hash = _get_civitai_autov2_hash(ckpt_path, "LoadCheckpointHubPro")
        final_metadata = _format_metadata_with_hash(metadata, calculated_hash)

        out = comfy.sd.load_checkpoint_guess_config(
            ckpt_path,
            output_vae=True,
            output_clip=True,
            embedding_directory=folder_paths.get_folder_paths("embeddings")
        )

        # Unpack loaded components (MODEL, CLIP, VAE)
        model, clip, vae = out[0], out[1], out[2]

        return (
            model,
            clip,
            vae,
            int(steps),
            int(step_refiner),
            round(float(cfg), 2),
            ckpt_name,
            sampler_name,
            scheduler,
            round(float(denoise), 2),
            str(positive_prompt),
            str(negative_prompt),
            final_metadata,
        )
# ---------------------------------------------------------------------------
# Central parameter hub that loads a Diffusion/UNET model and routes MODEL,
# sampling settings, prompts, and metadata across workflows.
# Added v1.0.14; Updated v1.8.0 9/15/26 to include hashtag
# ---------------------------------------------------------------------------
class MarLoadDiffusionHubPro:
    DESCRIPTION = "Central parameter hub that loads a diffusion/UNET model and routes MODEL, steps, refiner steps, CFG, sampler algorithm, scheduler curve, denoise values, positive/negative prompts, and metadata across workflows."

    @classmethod
    def INPUT_TYPES(cls):
        # Fetch models from models/diffusion_models or models/unet
        model_list = folder_paths.get_filename_list("diffusion_models")
        if not model_list:
            model_list = ["None"]

        return {
            "required": {
                "unet_name": (model_list, {
                    "default": model_list[0],
                    "tooltip": "Select the diffusion / UNET model file from your models/diffusion_models or models/unet folder."
                }),
                "steps": ("INT", {
                    "default": 20,
                    "min": 1,
                    "max": 10000,
                    "step": 1,
                    "tooltip": "The total number of sampling/denoising steps for base generation."
                }),
                "step_refiner": ("INT", {
                    "default": 10,
                    "min": 0,
                    "max": 10000,
                    "step": 1,
                    "tooltip": "Target step count for refiner passes or the step transition threshold for multi-pass pipelines."
                }),
                "cfg": ("FLOAT", {
                    "default": 7.0,
                    "min": 0.0,
                    "max": 100.0,
                    "step": 0.1,
                    "round": 0.01,
                    "tooltip": "Classifier-Free Guidance (CFG) scale. Controls how strictly the model adheres to your prompt."
                }),
                "sampler_name": (comfy.samplers.SAMPLER_NAMES, {
                    "tooltip": "The mathematical sampling algorithm used to generate or denoise the image (e.g., euler, dpmpp_2m)."
                }),
                "scheduler": (comfy.samplers.SCHEDULER_NAMES, {
                    "tooltip": "The noise scheduling rate/curve across the steps (e.g., normal, karras, sgm_uniform, simple)."
                }),
                "denoise": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01,
                    "round": 0.01,
                    "tooltip": "Denoise strength. Set to 1.0 for initial txt2img generation, or 0.20-0.60 for img2img / upscaling."
                }),
                "positive_prompt": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "dynamicPrompts": True,
                    "tooltip": "Enter positive prompt text. Expanding the node will enlarge this text box."
                }),
                "negative_prompt": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "dynamicPrompts": True,
                    "tooltip": "Enter negative prompt text. Expanding the node will enlarge this text box."
                }),
                "metadata": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Single-line metadata text or workflow tags to pass downstream."
                }),
            }
        }

    # Output data types (unet_name set to wildcard "*")
    RETURN_TYPES = (
        "MODEL",
        "INT",                                          # steps
        "INT",                                          # step_refiner
        "FLOAT",                                        # cfg
        ANY_TYPE,                                       # unet_name (WILDCARD)
        comfy.samplers.SAMPLER_NAMES,                   # sampler_name (COMBO)
        comfy.samplers.SCHEDULER_NAMES,                 # scheduler (COMBO)
        "FLOAT",                                        # denoise
        "STRING",                                       # positive_prompt
        "STRING",                                       # negative_prompt
        "STRING",                                       # metadata
    )

    # Output pin labels
    RETURN_NAMES = (
        "MODEL",
        "steps",
        "step_refiner",
        "cfg",
        "unet_name",
        "sampler_name",
        "scheduler",
        "denoise",
        "positive_prompt",
        "negative_prompt",
        "metadata",
    )

    # Hover tooltips for output pins
    OUTPUT_TOOLTIPS = (
        "The loaded diffusion model.",
        "Base generation step count (INT).",
        "Refiner step count or threshold (INT).",
        "Classifier-Free Guidance scale (FLOAT).",
        "The selected diffusion/UNET model filename (Universal Wildcard *).",
        "Sampler algorithm name (COMBO slot for KSampler / SamplerSelect).",
        "Scheduler curve type (COMBO slot for KSampler / BasicScheduler).",
        "Denoise strength multiplier (FLOAT).",
        "Positive prompt string (connect to CLIP Text Encode).",
        "Negative prompt string (connect to CLIP Text Encode).",
        "Passthrough metadata string with injected model hash.",
    )

    FUNCTION = "load_and_get_params"
    CATEGORY = "MDSNodes/Loaders"

    def load_and_get_params(
        self,
        unet_name,
        steps,
        step_refiner,
        cfg,
        sampler_name,
        scheduler,
        denoise,
        positive_prompt,
        negative_prompt,
        metadata,
    ):
        # Resolve full path and validate diffusion/UNET model existence
        model_path = folder_paths.get_full_path("diffusion_models", unet_name)
        if not model_path or not os.path.isfile(model_path):
            raise FileNotFoundError(
                f"[LoadDiffusionHubPro] Diffusion/UNET model file not found: '{unet_name}'"
            )

        # Calculate/fetch cached Civitai AutoV2 10-char SHA256 hash and format metadata
        calculated_hash = _get_civitai_autov2_hash(model_path, "LoadDiffusionHubPro")
        final_metadata = _format_metadata_with_hash(metadata, calculated_hash)

        model = comfy.sd.load_diffusion_model(model_path)

        return (
            model,
            int(steps),
            int(step_refiner),
            round(float(cfg), 2),
            unet_name,
            sampler_name,
            scheduler,
            round(float(denoise), 2),
            str(positive_prompt),
            str(negative_prompt),
            final_metadata,
        )

# ---------------------------------------------------------------------------
# Load Model Hub Pro:
# Central parameter hub that combines Checkpoint and Diffusion/UNET loading
# into a single clean model_name dropdown, optional CLIP/VAE overrides, 
# and optional text_pos_a / text_neg_a prompt inputs, outputting a single 
# RGTHREE_CONTEXT bundle matching also output Civitai AutoV2 hash injection.
# v2.0.0 Added
# ---------------------------------------------------------------------------
class MarLoadModelHubPro:
    DESCRIPTION = (
        "Unified parameter hub with a single dropdown for both Checkpoint "
        "and Diffusion/UNET models, BaseModel selector, Anime toggle, "
        "optional CLIP/VAE override inputs, and optional text_pos_a / "
        "text_neg_a prompt inputs. Outputs a single RGTHREE_CONTEXT bundle "
        "formatted for Context Ultra."
    )

    BASE_MODELS = [
        "SD1.5",
        "SD3.5",
        "SDXL",
        "Pony",
        "Flux",
        "Krea",
        "Qwen-Image",
        "Z-Image",
        "Anima",
    ]

    @classmethod
    def INPUT_TYPES(cls):
        ckpt_list = folder_paths.get_filename_list("checkpoints") or []
        unet_list = folder_paths.get_filename_list("diffusion_models") or []

        combined_models = list(dict.fromkeys(ckpt_list + unet_list))
        if not combined_models:
            combined_models = ["None"]

        return {
            "required": {
                "model_name": (combined_models, {
                    "default": combined_models[0],
                    "tooltip": "Select a Checkpoint or Diffusion/UNET model file."
                }),
                "steps": ("INT", {
                    "default": 20,
                    "min": 1,
                    "max": 10000,
                    "step": 1,
                    "tooltip": "The total number of sampling/denoising steps for base generation."
                }),
                "step_refiner": ("INT", {
                    "default": 10,
                    "min": 0,
                    "max": 10000,
                    "step": 1,
                    "tooltip": "Target step count for refiner passes or the step transition threshold for multi-pass pipelines."
                }),
                "cfg": ("FLOAT", {
                    "default": 7.0,
                    "min": 0.0,
                    "max": 100.0,
                    "step": 0.1,
                    "round": 0.01,
                    "tooltip": "Classifier-Free Guidance (CFG) scale. Controls how strictly the model adheres to your prompt."
                }),
                "sampler_name": (comfy.samplers.SAMPLER_NAMES, {
                    "tooltip": "The mathematical sampling algorithm used to generate or denoise the image (e.g., euler, dpmpp_2m)."
                }),
                "scheduler": (comfy.samplers.SCHEDULER_NAMES, {
                    "tooltip": "The noise scheduling rate/curve across the steps (e.g., normal, karras, sgm_uniform, simple)."
                }),
                "denoise": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01,
                    "round": 0.01,
                    "tooltip": "Denoise strength. Set to 1.0 for initial txt2img generation, or 0.20-0.60 for img2img / upscaling."
                }),
                "positive_prompt": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "dynamicPrompts": True,
                    "tooltip": "Enter positive prompt text (stored in text_pos_g). Expanding the node will enlarge this text box."
                }),
                "negative_prompt": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "dynamicPrompts": True,
                    "tooltip": "Enter negative prompt text (stored in text_neg_g). Expanding the node will enlarge this text box."
                }),
                "BaseModel (metadata)": (cls.BASE_MODELS, {
                    "default": "SDXL",
                    "tooltip": "Select the base model architecture. Injected into metadata as 'BaseModel [value]'."
                }),
                "Anime (metadata)": ("BOOLEAN", {
                    "default": False,
                    "label_on": "ON",
                    "label_off": "OFF",
                    "tooltip": "When ON, adds 'Anime [Yes]' to metadata. When OFF, adds nothing."
                }),
                "metadata": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Single-line metadata text or workflow tags to pass downstream."
                }),
            },
            "optional": {
                "clip": ("CLIP", {
                    "tooltip": "Optional: Connect an external CLIP to override the checkpoint's CLIP or supply CLIP for a Diffusion/UNET model."
                }),
                "vae": ("VAE", {
                    "tooltip": "Optional: Connect an external VAE to override the checkpoint's VAE or supply VAE for a Diffusion/UNET model."
                }),
                "text_pos_a": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Optional: Additional positive prompt text stored in context['text_pos_a']."
                }),
                "text_neg_a": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Optional: Additional negative prompt text stored in context['text_neg_a']."
                }),
            },
        }

    RETURN_TYPES = ("RGTHREE_CONTEXT",)
    RETURN_NAMES = ("CONTEXT",)
    OUTPUT_TOOLTIPS = (
        "RGTHREE_CONTEXT bundle (MarContextUltra format) containing model, clip, vae, sampling, denoise, prompt, additional prompt, and metadata values.",
    )

    FUNCTION = "load_and_get_params"
    CATEGORY = "MDSNodes/Loaders"

    @staticmethod
    def _build_metadata(metadata, model_name, base_model, anime, calculated_hash):
        parts = []
        base_meta = str(metadata).strip() if metadata else ""
        if base_meta:
            parts.append(base_meta)
        if model_name:
            parts.append(f"Model [{model_name}]")
        if base_model:
            parts.append(f"BaseModel [{base_model}]")
        if anime:
            parts.append("Anime [Yes]")
        if calculated_hash:
            parts.append(f"Model hash [{calculated_hash}]")
        return "; ".join(parts)

    def load_and_get_params(
        self,
        model_name,
        steps,
        step_refiner,
        cfg,
        sampler_name,
        scheduler,
        denoise,
        positive_prompt,
        negative_prompt,
        metadata,
        clip=None,
        vae=None,
        text_pos_a=None,
        text_neg_a=None,
        **kwargs,
    ):
        if not model_name or model_name == "None":
            raise FileNotFoundError("[LoadModelHubPro] No model selected.")

        base_model = kwargs.get("BaseModel (metadata)", kwargs.get("BaseModel", "SDXL"))
        anime = bool(kwargs.get("Anime (metadata)", kwargs.get("Anime", False)))

        clean_name = str(model_name)
        ckpt_path = folder_paths.get_full_path("checkpoints", clean_name)
        unet_path = folder_paths.get_full_path("diffusion_models", clean_name)

        if ckpt_path and os.path.isfile(ckpt_path):
            calculated_hash = _get_civitai_autov2_hash(ckpt_path, "LoadModelHubPro")
            final_metadata = self._build_metadata(
                metadata, clean_name, base_model, anime, calculated_hash
            )

            out = comfy.sd.load_checkpoint_guess_config(
                ckpt_path,
                output_vae=(vae is None),
                output_clip=(clip is None),
                embedding_directory=folder_paths.get_folder_paths("embeddings"),
            )
            model = out[0]
            final_clip = clip if clip is not None else out[1]
            final_vae = vae if vae is not None else out[2]
        elif unet_path and os.path.isfile(unet_path):
            calculated_hash = _get_civitai_autov2_hash(unet_path, "LoadModelHubPro")
            final_metadata = self._build_metadata(
                metadata, clean_name, base_model, anime, calculated_hash
            )

            model = comfy.sd.load_diffusion_model(unet_path)
            final_clip = clip
            final_vae = vae
        else:
            raise FileNotFoundError(
                f"[LoadModelHubPro] Model file not found in checkpoints or diffusion_models: '{clean_name}'"
            )

        steps_val = int(steps)
        step_refiner_val = int(step_refiner)
        cfg_val = round(float(cfg), 2)
        denoise_val = round(float(denoise), 2)
        text_pos_g_val = str(positive_prompt) if positive_prompt is not None else ""
        text_neg_g_val = str(negative_prompt) if negative_prompt is not None else ""
        text_pos_a_val = str(text_pos_a) if text_pos_a is not None else None
        text_neg_a_val = str(text_neg_a) if text_neg_a is not None else None

        # Build RGTHREE_CONTEXT-compatible dictionary (MarContextUltra format)
        context = {
            "model": model,
            "clip": final_clip,
            "vae": final_vae,
            "positive": None,
            "negative": None,
            "latent": None,
            "images": None,
            "seed": None,
            "steps": steps_val,
            "step_refiner": step_refiner_val,
            "cfg": cfg_val,
            "ckpt_name": clean_name,
            "model_name": clean_name,
            "sampler": sampler_name,
            "scheduler": scheduler,
            "denoise": denoise_val,
            "clip_width": None,
            "clip_height": None,
            "text_pos_g": text_pos_g_val,
            "text_pos_l": None,
            "text_pos_a": text_pos_a_val,
            "text_neg_g": text_neg_g_val,
            "text_neg_l": None,
            "text_neg_a": text_neg_a_val,
            "mask": None,
            "control_net": None,
            "metadata": final_metadata,
        }

        return (context,)
# ---------------------------------------------------------------------------
# Unload All Models: Passthrough node that strips LoRA patches, unloads all
# models from VRAM, and flushes PyTorch CUDA cache.
# v1.3.0 Added
# ---------------------------------------------------------------------------
class MarUnloadAllModels:
    DESCRIPTION = "Passthrough node that strips LoRA patches, unloads all models from VRAM, and flushes PyTorch CUDA cache."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Wildcard passthrough wire
                "passthrough": (ANY_TYPE, {"tooltip": "Connect the data stream you want to pass through."}),
            },
            "optional": {
                "model_to_unpatch": ("MODEL", {
                    "tooltip": "Optional: Connect your MODEL stream to forcefully detach/unpatch all applied LoRAs."
                }),
                "clip_to_unpatch": ("CLIP", {
                    "tooltip": "Optional: Connect your CLIP stream to forcefully detach/unpatch all applied LoRAs."
                }),
                "force_gc": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "Force Python garbage collection and CUDA cache empty."
                }),
            }
        }

    RETURN_TYPES = (ANY_TYPE,)
    RETURN_NAMES = ("passthrough",)
    OUTPUT_TOOLTIPS = ("The untouched input data passed forward.",)

    FUNCTION = "unload_models"
    CATEGORY = "MDSNodes/Loaders"

    def unload_models(self, passthrough, model_to_unpatch=None, clip_to_unpatch=None, force_gc=True):
        # 1. Strip and detach LoRA patches from MODEL / CLIP if connected
        if model_to_unpatch is not None:
            try:
                if hasattr(model_to_unpatch, "unpatch_model"):
                    model_to_unpatch.unpatch_model(unpatch_weights=True)
                if hasattr(model_to_unpatch, "detach"):
                    model_to_unpatch.detach()
            except Exception as e:
                print(f"[MarNodes] Warning unpatching model: {e}")

        if clip_to_unpatch is not None:
            try:
                clip_patcher = getattr(clip_to_unpatch, "patcher", clip_to_unpatch)
                if hasattr(clip_patcher, "unpatch_model"):
                    clip_patcher.unpatch_model(unpatch_weights=True)
                if hasattr(clip_patcher, "detach"):
                    clip_patcher.detach()
            except Exception as e:
                print(f"[MarNodes] Warning unpatching clip: {e}")

        # 2. Unload all models (Base models + LoRAs) managed by ComfyUI
        comfy.model_management.unload_all_models()
        comfy.model_management.soft_empty_cache()

        # 3. Force garbage collection & CUDA cache clearing
        if force_gc:
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.ipc_collect()

        return (passthrough,)
# ---------------------------------------------------------------------------
# Model Short Hash Extractor: Calculates a 10-character short hash
# (Civitai AutoV2 Format) from a checkpoint or diffusion model filename.
# v1.6.0 Added 9/03/26
# ---------------------------------------------------------------------------
class MarModelShortHashExtractor:
    DESCRIPTION = "Calculates a 10-character short hash (Civitai AutoV2 Format) from a checkpoint or diffusion model filename."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model_filename": ("STRING", {
                    "forceInput": True,
                    "tooltip": "The model filename string."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("short_hash",)
    OUTPUT_TOOLTIPS = ("The 10-character model hash.",)

    FUNCTION = "get_short_hash"
    CATEGORY = "MDSNodes/Loaders"

    def get_short_hash(self, model_filename):
        if not model_filename or model_filename == "None":
            return ("",)

        clean_name = str(model_filename).strip()
        if not clean_name:
            return ("",)

        # Attempt to resolve the path from the checkpoints folder first
        model_path = folder_paths.get_full_path("checkpoints", clean_name)

        # If not found, attempt to resolve from the diffusion_models (UNET) folder
        if not model_path or not os.path.isfile(model_path):
            model_path = folder_paths.get_full_path("diffusion_models", clean_name)

        # If the file still does not exist on disk, return an error string
        if not model_path or not os.path.isfile(model_path):
            return (f"Error: {clean_name} not found",)

        try:
            calculated_hash = _get_civitai_autov2_hash(model_path, "ModelShortHashExtractor")
            if not calculated_hash:
                return (f"Error: Failed to hash {clean_name}",)
            return (calculated_hash,)
        except Exception as e:
            return (f"Error: {str(e)}",)
# ---------------------------------------------------------------------------