## ComfyUI-MDSNodes (V2.0.0)
A collection of utility, model selection, routing, context, string manipulation, metadata, and switch nodes for ComfyUI workflows[cite: 16, 17, 18, 19, 20, 21, 22, 23, 24, 25].

---

### Image Nodes
- **Load Image With Path:** Loads an image from the ComfyUI input directory and outputs its `IMAGE` tensor, inverted alpha `MASK`, and full `FILEPATH` string. Supports a `none` option that returns empty placeholder image and mask tensors with a blank path[cite: 18].
- **Resolution Hub:** Generates a blank `LATENT` batch from preset aspect-ratio dimensions along with scaled `CLIP_WIDTH` and `CLIP_HEIGHT` values. Aligns scaled CLIP dimensions to multiples of `8` using `clip_scale` and `batch_size`[cite: 18].

  <img src="images/Node_Load Image With Path.png" alt="Load Image With Path" width="250">  <img src="images/Node_Resolution Hub.png" alt="Resolution Hub" width="250">

---

### Loaders Nodes
- **Load Checkpoint Hub Pro / Load Diffusion Hub Pro:** Loads a checkpoint (`MODEL`, `CLIP`, `VAE`) or diffusion/UNET model (`MODEL`) and routes sampling parameters, prompts, and `metadata` in one node. Appends a cached 10-character Civitai AutoV2 model hash to the output metadata string[cite: 19].
- **Load Model Hub Pro:** Unifies checkpoint and diffusion/UNET loading under a single model selector with `BaseModel` and `Anime` metadata tags. Accepts optional `clip`, `vae`, `text_pos_a`, and `text_neg_a` inputs and outputs an `RGTHREE_CONTEXT` bundle[cite: 19].
- **Unload All Models:** Passes any input through while optionally unpatching LoRAs from `MODEL` and `CLIP` and unloading models from VRAM, with optional garbage collection and CUDA cache clearing[cite: 19].
- **Model Short Hash Extractor:** Computes and caches the 10-character Civitai AutoV2 SHA256 hash for a given checkpoint or diffusion model filename[cite: 19].
  
  <img src="images/Node_LoadCheckpointHubPro.png" alt="Load Checkpoint Hub Pro" width="250">  <img src="images/Node_Load Model Hub Pro.png" alt="Load Model Hub Pro" width="250">
  
---

### Text Nodes
- **Merge Two Strings:** Merges two strings with an optional delimiter if both strings are not empty. Handles `None` or missing inputs as an empty string[cite: 4].
- **Convert to String:** Converts any incoming data type safely into a standard string[cite: 4].
- **String Replace (Multiple) / String Replace:** Performs up to 8 or 1 sequential search and replace operations on a main text string[cite: 4].
- **Text (Multiline) Dual:** Provides two independent multiline text boxes and outputs both strings[cite: 4].
- **String Selector by Key (8 Strings / 16 Strings):** Looks up a key and returns a value and matching slot index from up to 8 or 16 key/value slots[cite: 4].
- **String Search (Value Output):** Searches an input string for a specific word. Outputs the specified value if found; otherwise, outputs an empty string[cite: 4].
- **String Trim Fallback:** Trims the primary string (`string_a`). If it is empty after trimming, it outputs the trimmed fallback string (`fallback_b`). Otherwise, it outputs the trimmed primary string[cite: 4].

    <img src="images/Node_MarStrReplaceMultiple.png" alt="String Replace (Multiple)" width="250">   <img src="images/Node_MarKeyValueSelector8.png" alt="String Selector by Key (8 Strings)" width="250">

    <img src="images/Node_String Search (Value Output).png" alt="String Search (Value Output)" width="250">
    
---

### MetaData Nodes
Metadata is a string formatted to hold multiple keys and values with structure: `Key1 [Value1]; Key2 [Value2]; Key3 [Value3];...`[cite: 22]
- **MetaData Append:** Appends a key and value to metadata in `Key [Value]` format[cite: 22].
- **MetaData Remove:** Removes a key and its bracketed value from metadata[cite: 22].
- **MetaData Extract:** Extracts a value from appended metadata based on a specific key[cite: 22].
- **MetaData Append (Switch):** Appends metadata using a chosen value based on a toggle switch. Skips appending if the key or value is empty[cite: 22].
- **MetaData Convert to EXTRA_METADATA:** Converts the current metadata structure into a mapping/dict for `EXTRA_METADATA`[cite: 22].
- **MetaData Check Key & Value:** Checks if a specific key and value pair exists in the metadata string[cite: 22].

---

### Detailer Nodes
- **MetaData Extract Detailer Settings:** Parses detailer parameters (`denoise`, `guide_size`, `feather`, `bbox_crop_factor`) from a formatted metadata string. Falls back to default values if any parameter is missing or unparseable[cite: 22].
- **Detailer Settings:** Provides reusable detailer parameters (`denoise`, `guide_size`, `feather`, `bbox_crop_factor`, `metadata`, `Model-specific Setting`, `+/- Prompt`) for FaceDetailer and inpainting workflows[cite: 16].
- **BBox and SAM Model Selector:** Selects a BBOX detector model (Ultralytics) and a SAM model from installed model folders, and outputs both as combo-compatible sockets and clean `STRING` model names[cite: 24].

  <img src="images/Node_Detailer Settings.png" alt="Detailer Settings" width="250">     <img src="images/Node_BBox and SAM Model Selector.png" alt="BBox and SAM Model Selector" width="250">  

---

### Switch Nodes
These nodes allow you to dynamically toggle between two inputs (integers, single-line strings, multiline strings, floats, and models) using boolean switches[cite: 6].
- **Integer Switch**[cite: 6]
- **String Switch**[cite: 6]
- **String Switch (Multiline)**[cite: 6]
- **Float Switch (2 decimal)**[cite: 6]
- **Model Switch**[cite: 6]
  
---

### Routing Nodes
- **Set Value:** Stores any incoming value globally under a key name in shared runtime state and passes the value through. Marked as an output node so it executes even when its output wire is left unconnected[cite: 25].
- **Get Value:** Retrieves a globally stored value set by `Set Value` using its key name. Supports `trigger_order` for execution sequencing and `pass_value` with a `fallback_value` when disabled[cite: 25].

---

### Context Nodes
- **Context LoRA:** Bundles and unpacks three LoRA names and their model/CLIP strengths within an `RGTHREE_CONTEXT` dictionary. Exposes individual output pins alongside the combined `CONTEXT` pipe[cite: 25].
- **Context Metadata:** Reads the `metadata` string from an `RGTHREE_CONTEXT` bundle, optionally overrides it, and passes `CONTEXT` forward[cite: 25].
- **Context Ultra:** Merges and routes models, conditioning, latents, images, sampling settings, denoise, prompts (including `TEXT_POS_A` and `TEXT_NEG_A`), masks, ControlNet, and metadata while preserving extra `RGTHREE_CONTEXT` fields[cite: 25].
  <img src="images/Node_Context LoRA.png" alt="Context LoRA" width="200">  <img src="images/Node_Context Ultra.png" alt="Context Ultra" width="200">  

---

### Constants Nodes
- **Integer:** Outputs a fixed integer constant[cite: 16].
- **Float (0 Decimals) / Float (1 Decimal) / Float (2 Decimals):** Outputs a fixed floating-point constant rounded to 0, 1, or 2 decimal places[cite: 16].
- **Empty Variable:** Outputs an empty string alongside a blank zeroed `LATENT` tensor with configurable width, height, and batch size[cite: 16].
- **Ratio Combobox:** Lets you pick from predefined percentage options (`10%` through `100%`) and outputs the decimal float equivalent (e.g., `50%` outputs `0.5`)[cite: 16].

  <img src="images/Node_Ratio Combobox.png" alt="Ratio Combobox" width="200">
  
---

### Parameters Nodes
- **Guide Size / Denoise / Feather / BBox Crop Factor:** Outputs fixed parameter constants for sizing, denoising, feathering, and bounding-box expansion[cite: 16].
- **Generation Parameters Hub:** Configures and routes checkpoint selection, base steps, refiner steps, CFG, sampler, scheduler, and denoise values, including string exports for checkpoint, sampler, and scheduler[cite: 16].

  <img src="images/Node_Generation Parameters Hub.png" alt="Generation Parameters Hub" width="200">  
  
---

### Logic Nodes
- **Is Empty:** Checks whether an optional input is disconnected, `None`, a blank string, an empty collection, or a zero-element tensor. Outputs `True` when empty and `False` when data is present[cite: 20].
- **String Is Found:** Searches an input string for a target word or phrase using case-insensitive matching. Outputs `True` if found and `False` otherwise[cite: 20].

---

### Math Nodes
- **Round:** Rounds an incoming floating-point number to between `0` and `5` decimal places. Outputs both the rounded `FLOAT` and a formatted `STRING` (normalizing `-0.0` to `0.0`)[cite: 21].

---

### Model Nodes
- **CLIP Select:** Selects a CLIP or text encoder model and outputs it alongside the full filename and filename without extension[cite: 24].
- **ControlNet Select:** Selects a ControlNet model file and outputs it along with the full filename string and base name without extension[cite: 24].
- **Select Diffusion Model:** Selects a diffusion or UNET model filename and routes it to both `CKPT_NAME` and `UNET_NAME` outputs[cite: 24].
- **Top Upscale Models Selector (Auto-DL):** Lists curated upscale models with `[AVAILABLE]` / `[DOWNLOADABLE]` status and auto-downloads missing files when queued[cite: 24].
- **LoRA Selector:** Provides three LoRA slots—each with an enable toggle, LoRA dropdown, model strength, and CLIP strength—bundled into an `RGTHREE_CONTEXT` dictionary[cite: 24].
- **BBOX & SAM Model Selector:** Lists installed Ultralytics BBOX detector models and SAM models and outputs both model values and base filenames[cite: 24].
- **Embedding Selector (Prompt Prefix):** Prepends a formatted `embedding:<name>` or `(embedding:<name>:<weight>)` tag to an input prompt. Passes the original prompt through unchanged when disabled, set to `None`, or given zero weight[cite: 24].

  <img src="images/Node_CLIP Select.png" alt="CLIP Select" width="250"> <img src="images/Node_ControlNet Select.png" alt="ControlNet Select" width="250">
  
  <img src="images/Node_LoRA Selector.png" alt="LoRA Selector" width="250"> <img src="images/Node_Embedding Selector (Prompt Prefix).png" alt="Embedding Selector (Prompt Prefix)" width="250">  

---

### Debug Nodes
- **Show Any / Show Any (One Line):** Accepts any connected input type, displays a formatted text representation (or single-line string) on the node, and passes the value through[cite: 17].
- **Debug Assert Not Empty:** Validates an input and raises an error with a custom message if it is `None`, empty, whitespace-only, or an empty tensor/collection[cite: 17].

---

### Files Nodes
- **Extract Filename From Path:** Splits a full file path string into `filename`, `filename_no_ext`, and parent `directory`. Handles both Windows (`\`) and POSIX (`/`) path separators[cite: 23].

---

### UMTW Nodes
- **UMTW Combo Custom Prompt Selector:** Loads numbered prompt options from `TPrompt.txt` and outputs the selected prompt string, 1-based index, and combo text for subgroup-safe routing[cite: 23].

---

## Requirements

Requires `tqdm` (listed in `pyproject.toml` and `requirements.txt`) alongside standard ComfyUI dependencies[cite: 13, 14, 24].

## Installation

Install via ComfyUI Node Manager / ComfyUI-Manager: Search `ComfyUI-MDSNodes` and click Install, or clone into `ComfyUI/custom_nodes/comfyui-mdsnodes` and install dependencies[cite: 13, 14].
