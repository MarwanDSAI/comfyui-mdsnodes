# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# Constants/Parameters/Primitives
# v1.8.0 Added
# ---------------------------------------------------------------------------
import torch
import folder_paths
import comfy.samplers
# ---------------------------------------------------------------------------
class AnyType(str):
    """Wildcard type that matches any ComfyUI socket type in backend validation."""
    def __ne__(self, __value: object) -> bool:
        return False


ANY_TYPE = AnyType("*")
# ---------------------------------------------------------------------------
class MarInteger:
    DESCRIPTION = "Outputs a fixed integer constant."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "int_val": ("INT", {
                    "default": 0,
                    "min": -9007199254740991,
                    "max": 9007199254740991,
                    "step": 1,
                    "tooltip": "Integer value (whole number)."
                }),
            }
        }

    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("Integer",)
    OUTPUT_TOOLTIPS = ("The fixed integer value.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Constants"

    def get_value(self, int_val):
        return (int(int_val),)
# ---------------------------------------------------------------------------
class MarFloatNoDec:
    DESCRIPTION = "Outputs a fixed float constant with no decimal places."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "float_val": ("FLOAT", {
                    "default": 0.0,
                    "min": -1e15,
                    "max": 1e15,
                    "step": 1.0,        # Increases/decreases by whole numbers
                    "round": 1.0,       # Snaps dragged values to whole numbers
                    "precision": 0,     # Suppresses decimal places in the UI
                    "tooltip": "Float with no decimal places."
                }),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("FLOAT",)
    OUTPUT_TOOLTIPS = ("The float value with no decimals.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Constants"

    def get_value(self, float_val):
        # Enforce an integer conversion in Python before converting to float
        return (float(int(round(float_val))),)
# ---------------------------------------------------------------------------
class MarFloatOneDec:
    DESCRIPTION = "Outputs a fixed float constant with one decimal place."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "float_val": ("FLOAT", {
                    "default": 0.0,
                    "min": -1e15,
                    "max": 1e15,
                    "step": 0.1,
                    "round": 0.1,
                    "tooltip": "Float with one decimal place."
                }),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("FLOAT",)
    OUTPUT_TOOLTIPS = ("The float value with 1 decimal.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Constants"

    def get_value(self, float_val):
        return (round(float(float_val), 1),)
# ---------------------------------------------------------------------------
class MarFloatTwoDec:
    DESCRIPTION = "Outputs a fixed float constant with two decimal places."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "float_val": ("FLOAT", {
                    "default": 0.00,
                    "min": -1e15,
                    "max": 1e15,
                    "step": 0.01,
                    "round": 0.01,
                    "tooltip": "Float with two decimal places."
                }),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("FLOAT",)
    OUTPUT_TOOLTIPS = ("The float value with 2 decimals.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Constants"

    def get_value(self, float_val):
        return (round(float(float_val), 2),)
# ---------------------------------------------------------------------------
# Empty: Outputs completely empty variables
# ---------------------------------------------------------------------------
class MarEmptyVariables:
    DESCRIPTION = "Outputs a completely empty string and a blank latent."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "width": ("INT", {
                    "default": 512,
                    "min": 16,
                    "max": 16384,
                    "step": 8,
                    "tooltip": "Width of the empty latent image."
                }),
                "height": ("INT", {
                    "default": 512,
                    "min": 16,
                    "max": 16384,
                    "step": 8,
                    "tooltip": "Height of the empty latent image."
                }),
                "batch_size": ("INT", {
                    "default": 1,
                    "min": 1,
                    "max": 4096,
                    "tooltip": "Number of latents in the batch."
                })
            }
        }

    RETURN_TYPES = ("STRING", "LATENT")
    RETURN_NAMES = ("empty_string", "empty_latent")
    OUTPUT_TOOLTIPS = (
        "An empty string ('').",
        "A blank (zeroed) latent image tensor.",
    )
    FUNCTION = "generate_empty"
    CATEGORY = "MDSNodes/Constants"

    def generate_empty(self, width, height, batch_size):
        # 1. Generate the empty string
        empty_str = ""

        # 2. Generate the empty latent
        # ComfyUI latents are structured as a dictionary with a "samples" key
        # The tensor shape is [batch_size, channels (4), height // 8, width // 8]
        latent_tensor = torch.zeros([batch_size, 4, height // 8, width // 8])
        empty_latent = {"samples": latent_tensor}

        return (empty_str, empty_latent)
# ---------------------------------------------------------------------------
class MarGuideSize:
    DESCRIPTION = "Outputs a guide size constant for sizing bounding boxes/crops."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "guide_size": ("INT", {
                    "default": 512,
                    "min": 64,
                    "max": 8192,
                    "step": 8,
                    "tooltip": "Target guide resolution/size."
                }),
            }
        }

    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("guide_size",)
    OUTPUT_TOOLTIPS = ("The guide size integer value.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Parameters"

    def get_value(self, guide_size):
        return (int(guide_size),)
# ---------------------------------------------------------------------------
class MarDenoise:
    DESCRIPTION = "Outputs a denoise strength constant (0.0 to 1.0)."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "denoise": ("FLOAT", {
                    "default": 0.50,
                    "min": 0.00,
                    "max": 1.00,
                    "step": 0.01,
                    "round": 0.01,
                    "tooltip": "Denoising strength factor."
                }),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("denoise",)
    OUTPUT_TOOLTIPS = ("The denoise float value.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Parameters"

    def get_value(self, denoise):
        return (round(float(denoise), 2),)
# ---------------------------------------------------------------------------
class MarFeather:
    DESCRIPTION = "Outputs a mask feathering/blend radius constant."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "feather": ("INT", {
                    "default": 10,
                    "min": 0,
                    "max": 100,
                    "step": 1,
                    "tooltip": "Feather radius in pixels for blending."
                }),
            }
        }

    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("feather",)
    OUTPUT_TOOLTIPS = ("The feather radius integer value.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Parameters"

    def get_value(self, feather):
        return (int(feather),)
# ---------------------------------------------------------------------------
class MarBBoxCropFactor:
    DESCRIPTION = "Outputs a bounding box padding/expansion crop factor multiplier."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "bbox_crop_factor": ("FLOAT", {
                    "default": 1.50,
                    "min": 1.0,
                    "max": 10.0,
                    "step": 0.1,
                    "round": 0.1,
                    "tooltip": "Multiplier for bounding box crop context/expansion."
                }),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("bbox_crop_factor",)
    OUTPUT_TOOLTIPS = ("The bbox crop factor float value.",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Parameters"

    def get_value(self, bbox_crop_factor):
        return (round(float(bbox_crop_factor), 2),)
# ---------------------------------------------------------------------------
# Generation Parameters Hub:
# Central parameter hub that configures and routes checkpoint, steps,
# refiner steps, CFG, sampler algorithm, scheduler curve, and denoise values across workflows.
# v1.0.9 Added
# ---------------------------------------------------------------------------
class MarGenParamSelector:
    # 1. Main Node Description (Shows in Node Search and "Node Info" panel)
    DESCRIPTION = "Central parameter hub that configures and routes checkpoint, steps, refiner steps, CFG, sampler algorithm, scheduler curve, and denoise values across workflows."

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
            }
        }

    # Return data types matching native ComfyUI slots
    RETURN_TYPES = (
        ANY_TYPE,                                       # ckpt_name (connects to any checkpoint loader)
        "INT",                                          # steps
        "INT",                                          # step_refiner
        "FLOAT",                                        # cfg
        comfy.samplers.SAMPLER_NAMES,                   # sampler_name (COMBO)
        comfy.samplers.SCHEDULER_NAMES,                 # scheduler (COMBO)
        "FLOAT",                                        # denoise
        "STRING",                                       # ckpt_name_str
        "STRING",                                       # sampler_str
        "STRING",                                       # scheduler_str
    )

    # Names for each output socket
    RETURN_NAMES = (
        "ckpt_name",
        "steps",
        "step_refiner",
        "cfg",
        "sampler_name",
        "scheduler",
        "denoise",
        "ckpt_name_str",
        "sampler_str",
        "scheduler_str",
    )

    # 2. Output Socket Tooltips (Shows when hovering over individual output pins)
    OUTPUT_TOOLTIPS = (
        "The selected checkpoint filename (COMBO slot for Checkpoint Loaders).",
        "Base generation step count (INT).",
        "Refiner step count or threshold (INT).",
        "Classifier-Free Guidance scale (FLOAT).",
        "Sampler algorithm name (COMBO slot for KSampler / SamplerSelect).",
        "Scheduler curve type (COMBO slot for KSampler / BasicScheduler).",
        "Denoise strength multiplier (FLOAT).",
        "Checkpoint filename exported as a clean plain text string (for metadata/file naming).",
        "Sampler algorithm name exported as a plain text string.",
        "Scheduler type exported as a plain text string.",
    )

    FUNCTION = "get_params"
    CATEGORY = "MDSNodes/Parameters"

    def get_params(self, ckpt_name, steps, step_refiner, cfg, sampler_name, scheduler, denoise):
        return (
            ckpt_name,
            int(steps),
            int(step_refiner),
            round(float(cfg), 2),
            sampler_name,
            scheduler,
            round(float(denoise), 2),
            str(ckpt_name),
            str(sampler_name),
            str(scheduler),
        )
# ---------------------------------------------------------------------------
# Ratio Combobox:
# Provides an easy way to select from predefined aspect ratios or scaling
# percentages and output them as a float.
# v1.0.0 Added (First Node)
# ---------------------------------------------------------------------------
class MarRatioCombobox:
    # Main Node Description (Shows in search dialog and "Node Info" panel)
    DESCRIPTION = "Provides an easy way to select from predefined aspect ratios or scaling percentages and output them as a float."

    @classmethod
    def INPUT_TYPES(cls):
        options = ["10%", "15%", "25%", "50%", "75%", "85%", "100%"]
        return {
            "required": {
                # Added tooltip dictionary to the ratio dropdown widget
                "ratio": (
                    options,
                    {
                        "default": "50%",
                        "tooltip": "Select a predefined percentage option from the list."
                    }
                ),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("ratio_float",)

    # Tooltips for the output slots
    OUTPUT_TOOLTIPS = (
        "The selected percentage converted into a decimal float value (e.g., 50% becomes 0.5).",
    )

    FUNCTION = "make"
    CATEGORY = "MDSNodes/Constants"

    # The argument here MUST match the key "ratio" exactly
    def make(self, ratio):
        # Convert the selected string to a float
        numeric_value = round(float(ratio.replace("%", "")) / 100.0, 2)
        return (numeric_value,)
# ---------------------------------------------------------------------------
# Detailer Settings: outputs detailer parameters:
# denoise, guide_size, feather, bbox_crop_factor, Model-specific Setting,
# +Prompt, and -Prompt.
# metadata: (denoise [0.40]; guide_size [768]; feather [10]; bbox_crop_factor [2.5])
# v2.0.0 Added
# ---------------------------------------------------------------------------
class MarDetailerSettings:
    DESCRIPTION = (
        "Provides reusable detailer parameters (denoise, guide_size, feather, "
        "bbox_crop_factor, metadata, Model-specific Setting, +/- Prompt) "
        "for FaceDetailer and inpainting workflows."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "denoise": (
                    "FLOAT",
                    {
                        "default": 0.40,
                        "min": 0.00,
                        "max": 1.00,
                        "step": 0.01,
                        "round": 0.01,
                        "tooltip": "Denoising strength applied during detailing."
                    }
                ),
                "guide_size": (
                    "INT",
                    {
                        "default": 768,
                        "min": 64,
                        "max": 4096,
                        "step": 8,
                        "tooltip": "Target guide resolution for detailer cropping."
                    }
                ),
                "feather": (
                    "INT",
                    {
                        "default": 10,
                        "min": 0,
                        "max": 256,
                        "step": 1,
                        "tooltip": "Mask edge feathering in pixels."
                    }
                ),
                "bbox_crop_factor": (
                    "FLOAT",
                    {
                        "default": 2.5,
                        "min": 1.0,
                        "max": 10.0,
                        "step": 0.1,
                        "round": 0.1,
                        "tooltip": "Bounding box crop multiplier (smaller values zoom in closer)."
                    }
                ),
                "Model-specific Setting": (
                    "BOOLEAN",
                    {
                        "default": False,
                        "label_on": "ON",
                        "label_off": "OFF",
                        "tooltip": "Toggle model-specific detailing settings on or off."
                    }
                ),
                "+/- Prompt below (If empty default will be used)": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": False,
                        "tooltip": "Section divider for the positive and negative prompt fields below (value is ignored)."
                    }
                ),
                "+Prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "placeholder": "+Prompt",
                        "tooltip": "Positive prompt for detailing (leave empty to use default)."
                    }
                ),
                "-Prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "placeholder": "-Prompt",
                        "tooltip": "Negative prompt for detailing (leave empty to use default)."
                    }
                ),
            }
        }

    CATEGORY = "MDSNodes/Detailer"
    RETURN_TYPES = ("FLOAT", "INT", "INT", "FLOAT", "STRING", "BOOLEAN", "STRING", "STRING")
    RETURN_NAMES = (
        "denoise",
        "guide_size",
        "feather",
        "bbox_crop_factor",
        "metadata",
        "Model-specific Setting",
        "+Prompt",
        "-Prompt",
    )

    OUTPUT_TOOLTIPS = (
        "Denoise strength value (FLOAT).",
        "Guide size value in pixels (INT).",
        "Feather radius value in pixels (INT).",
        "Bounding box crop factor value (FLOAT).",
        "Formatted metadata string: denoise [val]; guide_size [val]; feather [val]; bbox_crop_factor [val].",
        "Model-specific setting toggle state (BOOLEAN).",
        "Positive prompt text (STRING).",
        "Negative prompt text (STRING)."
    )

    FUNCTION = "get_settings"

    def get_settings(self, denoise, guide_size, feather, bbox_crop_factor, **kwargs):
        denoise_val = float(denoise)
        guide_size_val = int(guide_size)
        feather_val = int(feather)
        bbox_val = float(bbox_crop_factor)
        model_specific = bool(kwargs.get("Model-specific Setting", False))
        pos_prompt = str(kwargs.get("+Prompt", ""))
        neg_prompt = str(kwargs.get("-Prompt", ""))

        metadata = (
            f"denoise [{denoise_val:.2f}]; "
            f"guide_size [{guide_size_val}]; "
            f"feather [{feather_val}]; "
            f"bbox_crop_factor [{round(bbox_val, 2)}]"
        )

        return (
            denoise_val,
            guide_size_val,
            feather_val,
            bbox_val,
            metadata,
            model_specific,
            pos_prompt,
            neg_prompt,
        )
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------