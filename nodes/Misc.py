# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
#                     UMTW Custom Prompt Selector
#
# This node was designed for The Ultimate Model Tester Workflow Custom Test 
# for Prompt Selection after ComfyUI v0.30+ update. since  ComfyUI v0.30+ 
# (V2 / Nodes 2.0 schema) tightened boundary socket type enforcement, 
# rejecting raw combo objects across subgroup boundaries. 
# This node outputs standard primitive strings to ensure seamless routing.
# can be edited and used for predetermined combo text selection. 
#
# Added v1.5.0 9/03/26 
# v1.7.0: 12 items total
# v1.8.0: expanding the list and editing items, adding index/combo text output  
# ---------------------------------------------------------------------------- 
import ntpath
import os
# ---------------------------------------------------------------------------- 
class MarUMTWComboCustomPromptSelector:
    # Main Node Description
    DESCRIPTION = "Designed for UMTW Custom Test Prompt Selection after ComfyUI v0.30+ update. Note: ComfyUI v0.30+ (V2 / Nodes 2.0 schema) tightened boundary socket type enforcement, rejecting raw combo objects across subgroup boundaries. This node outputs standard primitive strings to ensure seamless routing."

    @classmethod
    def _load_combo_file(cls):
        # Path to TPrompt.txt in the same folder as this script
        file_path = os.path.join(os.path.dirname(__file__), "TPrompt.txt")

        if not os.path.isfile(file_path):
            print(f"[MDSNodes] Warning: Prompt list file not found at {file_path}")
            return []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return [
                    line.strip() for line in f.readlines()
                    if line.strip() and not line.strip().startswith("#")
                ]
        except Exception as e:
            print(f"[MDSNodes] Error reading {file_path}: {e}")
            return []

    @classmethod
    def INPUT_TYPES(cls):
        # 1. Load all lines directly from TPrompt.txt
        combo_options = cls._load_combo_file()

        # 2. Filter combobox to only load numbers that have a title after ":"
        valid_combo_options = [
            opt for opt in combo_options
            if ":" in opt and opt.split(":", 1)[1].strip()
        ]

        # Fallback guard to prevent UI crashes if the file is missing or empty
        if not valid_combo_options:
            valid_combo_options = ["1: No Options Found"]

        # 3. Generate optional inputs matching the total lines in the file (at least 1 if empty)
        total_slots = max(len(combo_options), 1)
        optional_inputs = {
            str(i): (
                "STRING", 
                {
                    "forceInput": True, 
                    "default": "",
                    "tooltip": f"Prompt string input for slot {i}."
                }
            )
            for i in range(1, total_slots + 1)
        }

        return {
            "required": {
                "test_prompt": (
                    valid_combo_options, 
                    {
                        "default": valid_combo_options[0],
                        "tooltip": "Select the test prompt slot to output."
                    }
                ),
            },
            "optional": optional_inputs
        }

    RETURN_TYPES = ("STRING", "INT", "STRING")
    RETURN_NAMES = ("CUSTOM PROMPT", "INDEX", "COMBO TEXT")
    OUTPUT_TOOLTIPS = (
        "The Prompt selected via the combo box.", 
        "1-based integer index of the selection.", 
        "The exact text of the selected combo option."
    )

    FUNCTION = "select_string"
    CATEGORY = "MDSNodes/UMTW"

    def select_string(self, test_prompt, **kwargs):
        combo_str = str(test_prompt) if test_prompt is not None else ""
        # Extract the index number from the combo string (e.g., "1: Runway Portrait" -> "1")
        slot_key = combo_str.split(":", 1)[0].strip() if ":" in combo_str else "1"
        
        # Retrieve the string from kwargs matching the numbered slot
        val = kwargs.get(slot_key, "")
        
        # Convert slot_key to a 1-based integer index
        try:
            index_val = int(slot_key)
        except ValueError:
            index_val = 0
            
        # Safely convert to string and return all three outputs
        return (str(val) if val is not None else "", index_val, combo_str)
# ----------------------------------------------------------------------------
# Filepath Split: Extracts the file name (with and without extension) and directory from a full file path string.
# v2.0.0: Added  
# ----------------------------------------------------------------------------
class MarExtractFilenameFromPath:
    DESCRIPTION = "Extracts the file name (with and without extension) and directory from a full file path string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": (
                    "STRING",
                    {
                        "default": "",
                        "forceInput": True,
                        "tooltip": "The full file path string (e.g., E:\\ComfyUI\\input\\image.png)."
                    }
                ),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("filename", "filename_no_ext", "directory")
    OUTPUT_TOOLTIPS = (
        "The file name including its extension (e.g., image.png).",
        "The file name without its extension (e.g., image).",
        "The parent folder directory path."
    )

    FUNCTION = "extract_name"
    CATEGORY = "MDSNodes/Files"

    def extract_name(self, file_path):
        if not file_path:
            return ("", "", "")

        raw_path = str(file_path).strip()
        if "\\" in raw_path:
            clean_path = ntpath.normpath(raw_path)
            filename = ntpath.basename(clean_path)
            directory = ntpath.dirname(clean_path)
        else:
            clean_path = os.path.normpath(raw_path)
            filename = os.path.basename(clean_path)
            directory = os.path.dirname(clean_path)

        filename_no_ext = os.path.splitext(filename)[0]
        return (filename, filename_no_ext, directory)
# ----------------------------------------------------------------------------