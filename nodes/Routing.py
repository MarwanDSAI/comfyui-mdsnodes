# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
import folder_paths
import comfy.samplers
# ----------------------------------------------------------------------------
#                              (Routing)                                     #
# ---------------------------------------------------------------------------#
# MarSetValue Store any value to be reused in ComfyUI, 
# MarGetValue node should be wired after excution of MarSetValue otherwise 
# will not work
# v1.8.0 Added 
# ----------------------------------------------------------------------------
# A special class to allow connections to any socket type in ComfyUI
class AnyType(str):
    def __eq__(self, _) -> bool:
        return True
    def __ne__(self, _) -> bool:
        return False
    def __hash__(self) -> int:
        return super().__hash__()

# Create the wildcard type
any_type = AnyType("*")

# Global dictionary to store variables
GLOBAL_SHARED_STATE = {}
# ----------------------------------------------------------------------------
class MarSetValue:
    DESCRIPTION = "Stores any value globally into a variable that can be retrieved later by MarGetValue. This node executes even if the output is unconnected."
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "key": ("STRING", {
                    "default": "my_variable", 
                    "multiline": False,
                    "tooltip": "The unique name/key to store the value under."
                }),
                "value": (any_type, {
                    "tooltip": "The data or connection you want to store. Accepts any type."
                }),
            }
        }
    
    RETURN_TYPES = (any_type,)
    RETURN_NAMES = ("value_passthrough",)
    OUTPUT_TOOLTIPS = ("Passes the stored value straight through.",)
    FUNCTION = "set_value"
    CATEGORY = "MDSNodes/Routing"
    OUTPUT_NODE = True # Ensures the node executes even if the output isn't connected

    def set_value(self, key, value):
        clean_key = str(key).strip() if key is not None else ""
        GLOBAL_SHARED_STATE[clean_key] = value
        return (value,)
# ----------------------------------------------------------------------------
class MarGetValue:
    DESCRIPTION = "Retrieves a globally stored value set by MarSetValue. Wire the trigger_order to ensure this node waits for the value to be set first."
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "key": ("STRING", {
                    "default": "my_variable", 
                    "multiline": False,
                    "tooltip": "The unique name/key of the stored variable to retrieve."
                }),
            },
            "optional": {
                "trigger_order": (any_type, {"tooltip": "Connect the passthrough from MarSetValue here to force ComfyUI to wait."}),
                "pass_value": ("BOOLEAN", {
                    "default": True,
                    "forceInput": True,
                    "tooltip": "If True, outputs the retrieved value. If False, outputs the fallback_value (or None)."
                }),
                "fallback_value": (any_type, {
                    "tooltip": "Optional: Connect an empty variable (e.g., empty string, empty latent) here to be output when pass_value is False."
                }),
            }
        }
    
    RETURN_TYPES = (any_type,)
    RETURN_NAMES = ("value",)
    OUTPUT_TOOLTIPS = ("The retrieved global value (or fallback_value when pass_value is False).",)
    FUNCTION = "get_value"
    CATEGORY = "MDSNodes/Routing"

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def get_value(self, key, trigger_order=None, pass_value=True, fallback_value=None):
        # If the boolean wire receives False, return the fallback value (defaults to None if unconnected)
        if not pass_value:
            return (fallback_value,)
            
        # Retrieve the value, or return None if it hasn't been set yet
        clean_key = str(key).strip() if key is not None else ""
        value = GLOBAL_SHARED_STATE.get(clean_key, None)
        return (value,)
# ---------------------------------------------------------------------------#
#                                  Context Nodes                             #
# ---------------------------------------------------------------------------#
# Context Node for 3 LoRAs (Exact Load LoRA COMBO Match)
# v2.0.0 Added 
# -----------------------------------------------------------------

def get_lora_list():
    # Matches native Load LoRA's exact folder_paths.get_filename_list("loras") list
    lora_list = folder_paths.get_filename_list("loras")
    return lora_list if lora_list else ["None"]


class MarContextLora:
    DESCRIPTION = (
        "Compact Context node compatible with RGTHREE_CONTEXT that bundles "
        "and unpacks 3 LoRA names (COMBO[STRING]) and their model/CLIP strengths "
        "for direct connection to Load LoRA nodes."
    )

    @classmethod
    def INPUT_TYPES(cls):
        lora_combo = get_lora_list()

        fields = [
            ("lora_name_1", lora_combo),
            ("strength_1", "FLOAT"),
            ("clip_strength_1", "FLOAT"),
            ("lora_name_2", lora_combo),
            ("strength_2", "FLOAT"),
            ("clip_strength_2", "FLOAT"),
            ("lora_name_3", lora_combo),
            ("strength_3", "FLOAT"),
            ("clip_strength_3", "FLOAT"),
        ]

        optional_inputs = {
            "base_ctx": (
                "RGTHREE_CONTEXT",
                {"tooltip": "Connect an upstream CONTEXT pipe to merge or unpack LoRA values."},
            )
        }

        for key, socket_type in fields:
            optional_inputs[key] = (
                socket_type,
                {
                    "forceInput": True,
                    "tooltip": f"Connect {key} (compatible with Load LoRA).",
                },
            )

        return {
            "required": {},
            "optional": optional_inputs,
        }

    # Exact COMBO[STRING] list from folder_paths.get_filename_list("loras")
    RETURN_TYPES = (
        "RGTHREE_CONTEXT",
        get_lora_list(),
        "FLOAT",
        "FLOAT",
        get_lora_list(),
        "FLOAT",
        "FLOAT",
        get_lora_list(),
        "FLOAT",
        "FLOAT",
    )

    RETURN_NAMES = (
        "CONTEXT",
        "LORA_NAME_1",
        "STRENGTH_1",
        "CLIP_STRENGTH_1",
        "LORA_NAME_2",
        "STRENGTH_2",
        "CLIP_STRENGTH_2",
        "LORA_NAME_3",
        "STRENGTH_3",
        "CLIP_STRENGTH_3",
    )

    OUTPUT_TOOLTIPS = (
        "The combined RGTHREE_CONTEXT dictionary pipe.",
        "Connect directly to lora_name on Load LoRA 1.",
        "Connect directly to strength_model on Load LoRA 1.",
        "Connect directly to strength_clip on Load LoRA 1.",
        "Connect directly to lora_name on Load LoRA 2.",
        "Connect directly to strength_model on Load LoRA 2.",
        "Connect directly to strength_clip on Load LoRA 2.",
        "Connect directly to lora_name on Load LoRA 3.",
        "Connect directly to strength_model on Load LoRA 3.",
        "Connect directly to strength_clip on Load LoRA 3.",
    )

    FUNCTION = "process_context"
    CATEGORY = "MDSNodes/Context"

    def process_context(self, base_ctx=None, **kwargs):
        # Copy upstream context dictionary if present
        ctx = dict(base_ctx) if isinstance(base_ctx, dict) else {}

        keys = (
            "lora_name_1",
            "strength_1",
            "clip_strength_1",
            "lora_name_2",
            "strength_2",
            "clip_strength_2",
            "lora_name_3",
            "strength_3",
            "clip_strength_3",
        )

        for key in keys:
            val = kwargs.get(key, None)
            if val is not None:
                ctx[key] = val
            elif key not in ctx:
                ctx[key] = None

        outputs = [ctx] + [ctx.get(k, None) for k in keys]
        return tuple(outputs)
# ----------------------------------------------------------------------------
# Context Metadata:
# Reads or overrides the metadata string in an RGTHREE_CONTEXT bundle and
# passes the context through for downstream chaining.
# v2.0.0 Added
# ---------------------------------------------------------------------------
class MarContextMetadata:
    DESCRIPTION = (
        "Reads the 'metadata' string from an RGTHREE_CONTEXT bundle, "
        "optionally overrides it when a metadata input is connected, "
        "and passes CONTEXT through for downstream chaining."
        
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "context": ("RGTHREE_CONTEXT", {
                    "tooltip": "Connect an RGTHREE_CONTEXT bundle containing a 'metadata' entry."
                }),
            },
            "optional": {
                "metadata": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Optional: Override the 'metadata' string in context."
                }),
            },
        }

    RETURN_TYPES = ("RGTHREE_CONTEXT", "STRING")
    RETURN_NAMES = ("CONTEXT", "metadata")
    OUTPUT_TOOLTIPS = (
        "Passthrough RGTHREE_CONTEXT bundle (with updated metadata if overridden).",
        "Metadata string from input override if connected, otherwise from context (empty string if missing).",
    )

    FUNCTION = "process_metadata"
    CATEGORY = "MDSNodes/Context"

    def process_metadata(self, context, metadata=None):
        ctx = dict(context) if isinstance(context, dict) else {}

        if metadata is not None:
            resolved_metadata = str(metadata)
            ctx["metadata"] = resolved_metadata
        else:
            raw_meta = ctx.get("metadata", "")
            resolved_metadata = str(raw_meta) if raw_meta is not None else ""

        return (ctx, resolved_metadata)
# ----------------------------------------------------------------------------
# Context Ultra
# Enhanced and compatible node with RGTHREE_CONTEXT that merges and routes
# model, conditioning, latent, image, sampling, denoise, prompt, additional
# prompt, mask, ControlNet, and metadata.
# v2.0.0 Added
# ---------------------------------------------------------------------------
class MarContextUltra:
    DESCRIPTION = (
        "RGTHREE_CONTEXT-compatible Context enhanced node that merges and routes "
        "model, conditioning, latent, image, sampling, denoise, prompt, "
        "additional prompt, mask, ControlNet, and metadata values."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                "base_ctx": ("RGTHREE_CONTEXT", {
                    "tooltip": "Optional base RGTHREE_CONTEXT bundle to inherit values from."
                }),
                "model": ("MODEL", {
                    "tooltip": "Override the diffusion model in context."
                }),
                "clip": ("CLIP", {
                    "tooltip": "Override the CLIP model in context."
                }),
                "vae": ("VAE", {
                    "tooltip": "Override the VAE model in context."
                }),
                "positive": ("CONDITIONING", {
                    "tooltip": "Override positive conditioning in context."
                }),
                "negative": ("CONDITIONING", {
                    "tooltip": "Override negative conditioning in context."
                }),
                "latent": ("LATENT", {
                    "tooltip": "Override latent tensor in context."
                }),
                "images": ("IMAGE", {
                    "tooltip": "Override image batch in context."
                }),
                "seed": ("INT", {
                    "forceInput": True,
                    "tooltip": "Override generation seed (INT) in context."
                }),
                "steps": ("INT", {
                    "forceInput": True,
                    "tooltip": "Override base step count (INT) in context."
                }),
                "step_refiner": ("INT", {
                    "forceInput": True,
                    "tooltip": "Override refiner step count/threshold (INT) in context."
                }),
                "cfg": ("FLOAT", {
                    "forceInput": True,
                    "tooltip": "Override CFG scale (FLOAT) in context."
                }),
                "model_name": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override selected model filename (STRING) in context."
                }),
                "sampler": (comfy.samplers.SAMPLER_NAMES, {
                    "forceInput": True,
                    "tooltip": "Override sampler algorithm (COMBO) in context."
                }),
                "scheduler": (comfy.samplers.SCHEDULER_NAMES, {
                    "forceInput": True,
                    "tooltip": "Override scheduler curve (COMBO) in context."
                }),
                "denoise": ("FLOAT", {
                    "forceInput": True,
                    "tooltip": "Override denoise strength (FLOAT) in context."
                }),
                "clip_width": ("INT", {
                    "forceInput": True,
                    "tooltip": "Override CLIP width (INT) in context."
                }),
                "clip_height": ("INT", {
                    "forceInput": True,
                    "tooltip": "Override CLIP height (INT) in context."
                }),
                "text_pos_g": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override global positive prompt text (STRING) in context."
                }),
                "text_pos_l": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override local positive prompt text (STRING) in context."
                }),
                "text_pos_a": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override additional positive prompt text (STRING) in context."
                }),
                "text_neg_g": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override global negative prompt text (STRING) in context."
                }),
                "text_neg_l": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override local negative prompt text (STRING) in context."
                }),
                "text_neg_a": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override additional negative prompt text (STRING) in context."
                }),
                "mask": ("MASK", {
                    "tooltip": "Override mask tensor in context."
                }),
                "control_net": ("CONTROL_NET", {
                    "tooltip": "Override ControlNet model in context."
                }),
                "metadata": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Override metadata string (STRING) in context."
                }),
            },
        }

    RETURN_TYPES = (
        "RGTHREE_CONTEXT",              # CONTEXT
        "MODEL",                        # MODEL
        "CLIP",                         # CLIP
        "VAE",                          # VAE
        "CONDITIONING",                 # POSITIVE
        "CONDITIONING",                 # NEGATIVE
        "LATENT",                       # LATENT
        "IMAGE",                        # IMAGE
        "INT",                          # SEED
        "INT",                          # STEPS
        "INT",                          # STEP_REFINER
        "FLOAT",                        # CFG
        "STRING",                       # MODEL_NAME
        comfy.samplers.SAMPLER_NAMES,   # SAMPLER
        comfy.samplers.SCHEDULER_NAMES, # SCHEDULER
        "FLOAT",                        # DENOISE
        "INT",                          # CLIP_WIDTH
        "INT",                          # CLIP_HEIGHT
        "STRING",                       # TEXT_POS_G
        "STRING",                       # TEXT_POS_L
        "STRING",                       # TEXT_POS_A
        "STRING",                       # TEXT_NEG_G
        "STRING",                       # TEXT_NEG_L
        "STRING",                       # TEXT_NEG_A
        "MASK",                         # MASK
        "CONTROL_NET",                  # CONTROL_NET
        "STRING",                       # METADATA
    )

    RETURN_NAMES = (
        "CONTEXT",
        "MODEL",
        "CLIP",
        "VAE",
        "POSITIVE",
        "NEGATIVE",
        "LATENT",
        "IMAGE",
        "SEED",
        "STEPS",
        "STEP_REFINER",
        "CFG",
        "MODEL_NAME",
        "SAMPLER",
        "SCHEDULER",
        "DENOISE",
        "CLIP_WIDTH",
        "CLIP_HEIGHT",
        "TEXT_POS_G",
        "TEXT_POS_L",
        "TEXT_POS_A",
        "TEXT_NEG_G",
        "TEXT_NEG_L",
        "TEXT_NEG_A",
        "MASK",
        "CONTROL_NET",
        "METADATA",
    )

    OUTPUT_TOOLTIPS = (
        "Merged RGTHREE_CONTEXT dictionary containing all fields.",
        "Diffusion model from context.",
        "CLIP model from context.",
        "VAE model from context.",
        "Positive conditioning from context.",
        "Negative conditioning from context.",
        "Latent tensor from context.",
        "Image batch from context.",
        "Generation seed (INT).",
        "Base step count (INT).",
        "Refiner step count or threshold (INT).",
        "Classifier-Free Guidance scale (FLOAT).",
        "Model filename string (STRING).",
        "Sampler algorithm name (COMBO).",
        "Scheduler curve type (COMBO).",
        "Denoise strength (FLOAT).",
        "CLIP width (INT).",
        "CLIP height (INT).",
        "Global positive prompt text (STRING).",
        "Local positive prompt text (STRING).",
        "Additional positive prompt text (STRING).",
        "Global negative prompt text (STRING).",
        "Local negative prompt text (STRING).",
        "Additional negative prompt text (STRING).",
        "Mask tensor (MASK).",
        "ControlNet model (CONTROL_NET).",
        "Metadata string (STRING).",
    )

    FUNCTION = "merge_context"
    CATEGORY = "MDSNodes/Context"

    def merge_context(
        self,
        base_ctx=None,
        model=None,
        clip=None,
        vae=None,
        positive=None,
        negative=None,
        latent=None,
        images=None,
        seed=None,
        steps=None,
        step_refiner=None,
        cfg=None,
        model_name=None,
        sampler=None,
        scheduler=None,
        denoise=None,
        clip_width=None,
        clip_height=None,
        text_pos_g=None,
        text_pos_l=None,
        text_pos_a=None,
        text_neg_g=None,
        text_neg_l=None,
        text_neg_a=None,
        mask=None,
        control_net=None,
        metadata=None,
    ):
        ctx = dict(base_ctx) if isinstance(base_ctx, dict) else {}

        def _pick(key, value):
            return value if value is not None else ctx.get(key, None)

        if model_name is not None:
            resolved_model_name = model_name
        elif ctx.get("model_name") is not None:
            resolved_model_name = ctx.get("model_name")
        else:
            resolved_model_name = ctx.get("ckpt_name", None)

        out_model = _pick("model", model)
        out_clip = _pick("clip", clip)
        out_vae = _pick("vae", vae)
        out_positive = _pick("positive", positive)
        out_negative = _pick("negative", negative)
        out_latent = _pick("latent", latent)
        out_images = _pick("images", images)
        out_seed = _pick("seed", seed)
        out_steps = _pick("steps", steps)
        out_step_refiner = _pick("step_refiner", step_refiner)
        out_cfg = _pick("cfg", cfg)
        out_sampler = _pick("sampler", sampler)
        out_scheduler = _pick("scheduler", scheduler)
        out_denoise = _pick("denoise", denoise)
        out_clip_width = _pick("clip_width", clip_width)
        out_clip_height = _pick("clip_height", clip_height)
        out_text_pos_g = _pick("text_pos_g", text_pos_g)
        out_text_pos_l = _pick("text_pos_l", text_pos_l)
        out_text_pos_a = _pick("text_pos_a", text_pos_a)
        out_text_neg_g = _pick("text_neg_g", text_neg_g)
        out_text_neg_l = _pick("text_neg_l", text_neg_l)
        out_text_neg_a = _pick("text_neg_a", text_neg_a)
        out_mask = _pick("mask", mask)
        out_control_net = _pick("control_net", control_net)
        out_metadata = _pick("metadata", metadata)

        ctx.update({
            "model": out_model,
            "clip": out_clip,
            "vae": out_vae,
            "positive": out_positive,
            "negative": out_negative,
            "latent": out_latent,
            "images": out_images,
            "seed": out_seed,
            "steps": out_steps,
            "step_refiner": out_step_refiner,
            "cfg": out_cfg,
            "ckpt_name": resolved_model_name,
            "model_name": resolved_model_name,
            "sampler": out_sampler,
            "scheduler": out_scheduler,
            "denoise": out_denoise,
            "clip_width": out_clip_width,
            "clip_height": out_clip_height,
            "text_pos_g": out_text_pos_g,
            "text_pos_l": out_text_pos_l,
            "text_pos_a": out_text_pos_a,
            "text_neg_g": out_text_neg_g,
            "text_neg_l": out_text_neg_l,
            "text_neg_a": out_text_neg_a,
            "mask": out_mask,
            "control_net": out_control_net,
            "metadata": out_metadata,
        })

        return (
            ctx,
            out_model,
            out_clip,
            out_vae,
            out_positive,
            out_negative,
            out_latent,
            out_images,
            out_seed,
            out_steps,
            out_step_refiner,
            out_cfg,
            resolved_model_name,
            out_sampler,
            out_scheduler,
            out_denoise,
            out_clip_width,
            out_clip_height,
            out_text_pos_g,
            out_text_pos_l,
            out_text_pos_a,
            out_text_neg_g,
            out_text_neg_l,
            out_text_neg_a,
            out_mask,
            out_control_net,
            out_metadata,
        )

# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------