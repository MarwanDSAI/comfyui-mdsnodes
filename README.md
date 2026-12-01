## ComfyUI-MDSNodes (V2.0.0) coming 
A collection of utility, model selection, routing, context, string manipulation, and switch nodes for ComfyUI workflows.

---

### Image Nodes

- **Load Image With Path:** Loads an image from the ComfyUI input directory and outputs its `IMAGE` tensor, inverted alpha `MASK`, and full `FILEPATH` string.
Supports a `none` option that returns empty placeholder image and mask tensors with a blank path.
- **Resolution Hub:** Generates a blank `LATENT` batch from preset aspect-ratio dimensions along with scaled `CLIP_WIDTH` and `CLIP_HEIGHT` values.
Aligns scaled CLIP and `batch_size`.

  <img src="images/Node_Load Image With Path.png" alt="Load Image With Path" width="250">  <img src="images/Node_Resolution Hub.png" alt="Resolution Hub" width="250">

---

### Loaders Nodes
- **Load Checkpoint Hub Pro / Load Diffusion Model Hub Pro:** Loads a checkpoint (`MODEL`, `CLIP`, `VAE`) or diffusion or UNET model (`MODEL`) and routes sampling parameters, prompts, and `metadata` in one node.
Appends a cached 10-character Civitai AutoV2 model hash to the output metadata string.
- **Load Model Hub Pro:** One loader to rule them all. Unifies checkpoint and diffusion/UNET loading under a single model selector with `BaseModel` and `Anime` metadata tags.
Accepts optional `clip`, `vae`, `add_positive`, and `add_negative` inputs and outputs an `RGTHREE_CONTEXT` bundle.
- **Unload All Models:** Passes any input through while optionally unpatching LoRAs from `MODEL` and `CLIP` and unloading models from VRAM.  
- **Model Short Hash Extractor:** Computes and caches the 10-character Civitai AutoV2 SHA256 hash for a given checkpoint or diffusion model filename.
  
  <img src="images/Node_LoadCheckpointHubPro.png" alt="Load Checkpoint Hub Pro" width="250">  <img src="images/Node_Load Model Hub Pro.png" alt="Load Model Hub Pro" width="250">
  
---
### Text Nodes:
- **Merge Two Strings:** Merges two strings with an optional delimiter if both strings are not empty. Handles None or missing inputs as an empty string.    
- **Convert to String:** Converts any incoming data type safely into a standard string.
- **String Replace (Multiple) / String Replace:** Performs up to 1 or 8 sequential search and replace operations on a main text string.
- **Text (Multiline) Dual:** Provides two independent multiline text boxes and outputs both strings.
- **String Selector by Key (8 Strings/16 Strings):** Look up a Key and return a value from up to 8 or 16 key/value slots.
- **String Search (Value Output):** Searches an input string for a specific word. Outputs the specified value if found; otherwise, outputs an empty string.
- **String Trim Fallback:** Trims the primary string (string_a). If it is empty after trimming, it outputs the trimmed fallback string (fallback_b). Otherwise, it outputs the trimmed primary string.

    <img src="images/Node_MarStrReplaceMultiple.png" alt="String Replace (Multiple)" width="250">   <img src="images/Node_MarKeyValueSelector8.png" alt="String Selector by Key (8 Strings)" width="250">

    <img src="images/Node_String Search (Value Output).png" alt="String Search (Value Output)" width="250">
    
---
### MetaData Nodes:
  Metadata is a string formatted to hold multiple keys and values with structure as follows: Key1 [Value1]; Key2 [Value2]; Key3 [Value3];...
  - **MetaData Append**: Appends a key and value to metadata  
  - **MetaData Remove**: Removes a key from MetaData  
  - **MetaData Extract**: Extracts a value from appended metadata based on a specific key  
  - **MetaData Convert to EXTRA_METADATA**: Converts the current metadata structure into a mapping/dict for EXTRA_METADATA
  - **MetaData Append (Switch)**: Appends MetaData; chosen the value based on a toggle switch. Skips appending if the value is empty  
  - **MetaData Check Key & Value**: Checks if a specific key and value pair exists in the metadata string.

---
### Detailer Nodes:
  - **MetaData Extract Detailer Settings**: Parses detailer parameters (`denoise`, `guide_size`, `feather`, `bbox_crop_factor`) from a formatted metadata string.
Falls back to default values if any parameter is missing or unparseable.
  - **Detailer Settings**: Provides reusable detailer parameters (denoise, guide_size, feather, bbox_crop_factor, metadata, Model-specific Setting, +/- Prompt) for FaceDetailer and inpainting workflows.  
  - **BBox and SAM Model Selector**: Select a BBOX detector model (Ultralytics) and a SAM model from installed model folders, and output both as combo-compatible sockets (for UltralyticsDetectorProvider and SAMLoader) and clean STRING model names.

  <img src="images/Node_Detailer Settings.png" alt="Detailer Settings" width="250">     <img src="images/Node_BBox and SAM Model Selector.png" alt="BBox and SAM Model Selector" width="250">  

---
### Switch Nodes:
These nodes allow you to dynamically toggle between two inputs (strings, multiline prompts, integers, floats, and model pipelines) using simple boolean switches
- **Integer Switch**
- **String Switch**
- **String Switch (Multiline)**: Routes complex text
- **Float Switch (2 decimal)**: Switches between two floating-point numbers with high precision and step controls.
- **Model Switch**
  
---
### Routing Nodes:
- **Set Value**: Stores any incoming value globally under a key name in shared runtime state and passes the value through. Marked as an output node so it executes even when its output wire is left unconnected.
- **Get Value**: Retrieves a globally stored value set by `Set Value` using its key name. Supports `trigger_order` for execution sequencing and `pass_value` with a `fallback_value` when disabled.

---
### Context Nodes:
- **Context LoRA**: Merges and unpacks three LoRA names and their model/CLIP strengths within an `RGTHREE_CONTEXT` dictionary.Exposes individual output pins alongside the combined `CONTEXT` pipe.
- **Context Metadata**: Reads the `metadata` string from an `RGTHREE_CONTEXT` bundle
- **Context Ultra**: Merges and routes models, conditioning, latents, images, sampling settings, denoise, prompts, masks, ControlNet, and metadata. Preserves existing `RGTHREE_CONTEXT` fields while overriding any values provided on connected inputs.
  <img src="images/Node_Context LoRA.png" alt="Context LoRA" width="200">  <img src="images/Node_Context Ultra.png" alt="Context Ultra" width="100">  

---
### Constants Nodes:
- **Integer**
- **Float (0 Decimals)/Float (1 Decimal)/Float (2 Decimals):** Outputs a fixed floating-point number rounded to two decimal places.
- **Empty Variable:** Outputs an empty string alongside a blank zeroed `LATENT` tensor. Lets you configure width, height, and batch size for empty latent initialization.
- **Ratio Combobox:** Lets you pick from predefined percentage options (`10%` through `100%`) and outputs the decimal float equivalent. For example, selecting `50%` outputs `0.5`.

  <img src="images/Node_Ratio Combobox.png" alt="Ratio Combobox" width="200">
  
---
### Parameters Nodes:
- **Guide Size/Denoise/Feather/BBox Crop Factor**
- **Generation Parameters Hub:** Configures and routes checkpoint selection, base steps, refiner steps, CFG, sampler, scheduler, and denoise values. Also exports the checkpoint filename, sampler, and scheduler as plain strings for naming or metadata.

  <img src="images/Node_Generation Parameters Hub.png" alt="Generation Parameters Hub" width="200">  
  
---
### Logic Nodes:
- **Is Empty:** Checks whether an optional input is disconnected, `None`, a blank string, an empty collection, or a zero-element tensor. Outputs `True` when empty and `False` when data is present.
- **String Is Found:** Searches an input string for a target word or phrase using case-insensitive matching. Outputs `True` if found and `False` otherwise.

---
### Math Nodes:
- **Round:** Rounds an incoming floating-point number to between `0` and `5` decimal places.
Outputs both the rounded `FLOAT` and a formatted `STRING` (normalizing `-0.0` to `0.0`).

---
### Model Nodes:
- **CLIP Select:** Selects a CLIP or text encoder model and outputs it alongside the full filename and filename without extension. Useful for wiring model names into loaders and naming nodes.
- **ControlNet Select:** Selects a ControlNet model file and outputs it along with the full filename string and base name without extension. Helps connect model selections to ControlNet loaders and text utilities.
- **Select Diffusion Model:** Selects a diffusion or UNET model filename and routes it to both `CKPT_NAME` and `UNET_NAME` outputs. Helpful for context and routing setups that expect either key.
- **Top Upscale Models Selector (Auto-DL):** Selects top upscale models (e.g., 4x-UltraSharp, 4xRealWebPhoto) and auto-downloads missing files when queued.
- **LoRA Selector:** Provides three LoRA slots—each with an enable toggle, LoRA dropdown, model strength, and CLIP strength. Bundles the selections into an `RGTHREE_CONTEXT` dictionary, outputting `0.0` strengths when a slot is off.
- **BBOX & SAM Model Selector:** Lists installed Ultralytics BBOX detector models and SAM models and outputs both model values and base filenames. Designed for wiring into detector providers, SAM loaders, and metadata nodes.
- **Embedding Selector (Prompt Prefix):** Prepends a formatted `embedding:<name>` or `(embedding:<name>:<weight>)` tag to an input prompt.Passes the original prompt through unchanged when disabled, set to `None`, or given zero weight.

  <img src="images/Node_CLIP Select.png" alt="CLIP Select" width="250"> <img src="images/Node_ControlNet Select.png" alt="ControlNet Select" width="250">
  
  <img src="images/Node_LoRA Selector.png" alt="LoRA Selector" width="250"> <img src="images/Node_Embedding Selector (Prompt Prefix).png" alt="Embedding Selector (Prompt Prefix)" width="250">  

---
### Debug Nodes:
- **Show Any/Show Any (One Line):** Accepts any connected input type, displays a formatted text representation on the node, and passes the value through. Serializes collections and tensors cleanly and persists display text across workflow reloads.

---
### Files Nodes:
- **Extract Filename From Path:** Splits a full file path string into `filename`, `filename_no_ext`, and parent `directory`. Handles both Windows (`\`) and POSIX (`/`) path separators.


---
## Requirements

No extra packages required. Works out-of-the-box with standard ComfyUI dependencies.

## Installation

Install via ComfyUI Node Manager: Search `ComfyUI-MDSNodes` in ComfyUI Node Manager and click the Install button.
