# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# MetaData structure Key1 [Value1]; Key2 [Value2]; Key3 [Value3];...
# ---------------------------------------------------------------------------
import re
# ---------------------------------------------------------------------------
# Appends MetaData
# v1.3.0 Added 8/26/26
# v1.4.0 Changed value to textbox 9/3/26
# ---------------------------------------------------------------------------
class MarMetaDataAppend:
    DESCRIPTION = "Appends a key and value to metadata in the format: Key1 [Value1]; Key2 [Value2]; Key3 [Value3];..."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Single-line textbox entry for the key
                "key": ("STRING", {
                    "default": "my_key",
                    "multiline": False,
                    "tooltip": "The key name you type into the textbox."
                }),
                # Single-line textbox entry for the value
                "value": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "The single-line text value to insert inside the brackets."
                }),
            },
            "optional": {
                # Force this to be a connected input wire rather than a text box; optional so it can start a chain
                "metadata": ("STRING", {
                    "default": "",
                    "forceInput": True,
                    "tooltip": "The original base string. If disconnected, treated as empty."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("METADATA",)
    OUTPUT_TOOLTIPS = ("The combined output string with the appended key and value.",)

    FUNCTION = "append_data"
    CATEGORY = "MDSNodes/MetaData"

    def append_data(self, key="my_key", value="", metadata=None):
        # Safely treat None or missing inputs as empty strings and strip trailing semicolons
        in_str = str(metadata).strip().rstrip(";").strip() if metadata is not None else ""
        k_str = str(key).strip() if key is not None else ""
        val_str = str(value).strip() if value is not None else ""

        if not k_str:
            return (in_str,)

        # Add delimiter only if the base string contains text to keep things clean
        if in_str:
            result = f"{in_str}; {k_str} [{val_str}]"
        else:
            result = f"{k_str} [{val_str}]"

        return (result,)
# ---------------------------------------------------------------------------
# Removes a key from MetaData with structure Key1 [Value1]; Key2 [Value2]; Key3 [Value3];...
# v1.8.0 Added
# ---------------------------------------------------------------------------
class MarMetaDataRemove:
    DESCRIPTION = "Removes a key and its bracketed value from metadata formatted as: Key1 [Value1]; Key2 [Value2];..."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "metadata": ("STRING", {
                    "default": "",
                    "forceInput": True,
                    "tooltip": "The metadata string to remove the entry from."
                }),
                "key": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "The key name to find and remove."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("METADATA",)
    OUTPUT_TOOLTIPS = ("The metadata string with the specified key removed.",)

    FUNCTION = "remove_data"
    CATEGORY = "MDSNodes/MetaData"

    def remove_data(self, metadata=None, key=""):
        if not metadata:
            return ("",)

        target_key = str(key).strip()
        if not target_key:
            return (str(metadata).strip(),)

        # Split metadata into individual "Key [Value]" tokens
        entries = str(metadata).split(";")
        remaining_entries = []
        pattern = re.compile(rf"^{re.escape(target_key)}\s*\[.*\]$")

        for item in entries:
            clean_item = item.strip()
            # If the item doesn't match the target key, keep it
            if clean_item and not pattern.match(clean_item):
                remaining_entries.append(clean_item)

        # Re-join remaining items with standard delimiter
        result = "; ".join(remaining_entries)
        return (result,)
# ---------------------------------------------------------------------------
# Extracts a value from appended metadata based on a specific key.
# v1.3.0 Added
# ---------------------------------------------------------------------------
class MarMetaDataExtract:
    DESCRIPTION = "Extracts a value from appended metadata based on a specific key. metadata structure Key1 [Value1]; Key2 [Value2]; Key3 [Value3];..."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Receives the string generated by MarMetaDataAppend
                "metadata": ("STRING", {
                    "default": "",
                    "forceInput": True,
                    "tooltip": "The metadata string to parse."
                }),
                # Text box for the user to specify which key to find
                "key": ("STRING", {
                    "default": "my_key",
                    "multiline": False,
                    "tooltip": "The exact key name to search for in the metadata."
                }),
            }
        }

    RETURN_TYPES = ("STRING", "BOOLEAN")
    RETURN_NAMES = ("value", "key_exists")
    OUTPUT_TOOLTIPS = ("The extracted value string.", "True if the key was found, False otherwise.")

    FUNCTION = "extract_data"
    CATEGORY = "MDSNodes/MetaData"

    def extract_data(self, metadata=None, key=""):
        # Safely treat None or missing inputs as empty strings
        in_str = str(metadata).strip() if metadata is not None else ""
        k_str = str(key).strip() if key is not None else ""

        # Return empty/False immediately if inputs are missing
        if not k_str or not in_str:
            return ("", False)

        # Regex pattern to match: start or semicolon, optional space, the key, optional space, and brackets
        # Example format matched: "; Key1 [Value1]" or "Key1 [Value1]"
        pattern = rf"(?:^|;)\s*{re.escape(k_str)}\s*\[(.*?)\]"
        match = re.search(pattern, in_str)

        if match:
            # Group 1 contains the text captured inside the brackets
            return (match.group(1).strip(), True)

        return ("", False)
# ---------------------------------------------------------------------------
# Appends MetaData; chooses the value based on a toggle switch. Skips appending if the value is empty.
# v1.8.0 Added 9/15/26
# ---------------------------------------------------------------------------
class MarMetaDataAppendSwitch:
    DESCRIPTION = "Appends a key and chosen value to metadata based on a toggle switch. Skips appending if the value is empty."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # The True/False toggle checkbox
                "switch": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "True appends value_true, False appends value_false."
                }),
                # Single-line textbox entry for the key
                "key": ("STRING", {
                    "default": "my_key",
                    "multiline": False,
                    "tooltip": "The key name you type into the textbox."
                }),
                # Textbox entry passed when switch is ON
                "value_true": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "The text value to insert when the switch is True."
                }),
                # Textbox entry passed when switch is OFF
                "value_false": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "The text value to insert when the switch is False."
                }),
            },
            "optional": {
                # Placing this in 'optional' ensures it gracefully defaults to None if unhooked
                "metadata": ("STRING", {
                    "default": "",
                    "forceInput": True,
                    "tooltip": "The original base string. If disconnected, treated as empty."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("METADATA",)
    OUTPUT_TOOLTIPS = ("The combined output string with the appended key and value.",)

    FUNCTION = "append_data"
    CATEGORY = "MDSNodes/MetaData"

    def append_data(self, switch=True, key="", value_true="", value_false="", metadata=None):
        # Safely treat None or missing inputs as empty strings and strip trailing semicolons
        in_str = str(metadata).strip().rstrip(";").strip() if metadata is not None else ""
        k_str = str(key).strip() if key is not None else ""

        # Python routing to determine which value is active based on the switch
        chosen_value = value_true if switch else value_false
        val_str = str(chosen_value).strip() if chosen_value is not None else ""

        # If the key or chosen value is completely empty, do not append anything and return the original string
        if not k_str or val_str == "":
            return (in_str,)

        # Add delimiter only if the base string contains text to keep things clean
        if in_str:
            result = f"{in_str}; {k_str} [{val_str}]"
        else:
            result = f"{k_str} [{val_str}]"

        return (result,)
# ---------------------------------------------------------------------------
# Converts Current MetaData structure into a mapping/dict for EXTRA_METADATA.
# v1.3.0 Added
# ---------------------------------------------------------------------------
class MarMetaDataToJSON:
    DESCRIPTION = "Converts MetaData with structure Key1 [Value1]; Key2 [Value2]; Key3 [Value3];... into a dictionary for EXTRA_METADATA."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "metadata": ("STRING", {
                    "default": "",
                    "forceInput": True,
                    "tooltip": "The appended metadata string from MetaDataAppend format Key1 [Value1]; Key2 [Value2]; Key3 [Value3];..."
                }),
            }
        }

    RETURN_TYPES = ("EXTRA_METADATA",)
    RETURN_NAMES = ("EXTRA_METADATA",)
    OUTPUT_TOOLTIPS = ("The metadata formatted as a dictionary/mapping.",)

    FUNCTION = "convert"
    CATEGORY = "MDSNodes/MetaData"

    def convert(self, metadata=""):
        # Safely treat None or missing inputs as empty strings
        in_str = str(metadata).strip() if metadata is not None else ""

        if not in_str:
            return ({},)

        meta_dict = {}
        # Split by semicolon to separate individual key-value pairs
        pairs = in_str.split(";")

        for pair in pairs:
            pair = pair.strip()
            if not pair:
                continue

            # Leverage regular expressions to extract key and value
            match = re.search(r"^(.*?)\s*\[(.*?)\]$", pair)
            if match:
                key = match.group(1).strip()
                val = match.group(2).strip()
                if key:
                    meta_dict[key] = val

        # Return the dictionary directly instead of serializing to a JSON string
        return (meta_dict,)
# ---------------------------------------------------------------------------
# Checks if a specific key and value pair exists in the metadata string.
# v1.7.0 Added 9/07/26
# ---------------------------------------------------------------------------
class MarMetaDataCheckKeyValue:
    DESCRIPTION = "Checks if a specific key and value pair exists in the metadata string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Receives the string generated by appending nodes
                "metadata": ("STRING", {
                    "default": "",
                    "forceInput": True,
                    "tooltip": "The metadata string to parse."
                }),
                # Text box for the user to specify which key to find
                "key": ("STRING", {
                    "default": "my_key",
                    "multiline": False,
                    "tooltip": "The exact key name to search for."
                }),
                # Text box for the user to specify the required value
                "value": ("STRING", {
                    "default": "my_value",
                    "multiline": False,
                    "tooltip": "The exact value to verify."
                }),
            }
        }

    RETURN_TYPES = ("BOOLEAN",)
    RETURN_NAMES = ("exists",)
    OUTPUT_TOOLTIPS = ("True if both the key and the exact value match, False otherwise.",)

    FUNCTION = "check_pair"
    CATEGORY = "MDSNodes/MetaData"

    def check_pair(self, metadata=None, key="", value=""):
        # Safely treat None or missing inputs as empty strings
        in_str = str(metadata).strip() if metadata is not None else ""
        k_str = str(key).strip() if key is not None else ""
        v_str = str(value).strip() if value is not None else ""

        # Return False immediately if key or metadata is missing
        if not k_str or not in_str:
            return (False,)

        # Regex pattern to match all occurrences of the key and its bracketed value
        pattern = rf"(?:^|;)\s*{re.escape(k_str)}\s*\[(.*?)\]"
        for match in re.finditer(pattern, in_str):
            if match.group(1).strip() == v_str:
                return (True,)

        return (False,)
# ---------------------------------------------------------------------------
# MetaData Extract Detailer Settings: Parses a metadata string 
# back into individual detailer settings.
# v2.0.0 Added 
# ---------------------------------------------------------------------------
class MarMetaDataExtractDetailerSettings:
    DESCRIPTION = (
        "Parses a metadata string (e.g. "
        "'denoise []; guide_size []; feather []; bbox_crop_factor []') "
        "and outputs denoise, guide_size, feather, and bbox_crop_factor."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "metadata": (
                    "STRING",
                    {
                        "forceInput": True,
                        "tooltip": "Wire a metadata string formatted as: denoise []; guide_size []; feather []; bbox_crop_factor []",
                    },
                ),
            },
        }

    CATEGORY = "MDSNodes/Detailer"
    RETURN_TYPES = ("FLOAT", "FLOAT", "INT", "FLOAT")
    RETURN_NAMES = ("denoise", "guide_size", "feather", "bbox_crop_factor")

    OUTPUT_TOOLTIPS = (
        "Parsed denoise strength, rounded to 2 decimals.",
        "Parsed guide size as a float.",
        "Parsed feather radius in pixels (INT).",
        "Parsed bounding-box crop factor, rounded to 1 decimal.",
    )

    FUNCTION = "parse_metadata"

    @staticmethod
    def _parse_float(raw, fallback):
        try:
            return float(str(raw).strip())
        except (TypeError, ValueError):
            return float(fallback)

    @staticmethod
    def _parse_int(raw, fallback):
        try:
            return int(round(float(str(raw).strip())))
        except (TypeError, ValueError):
            return int(fallback)

    def parse_metadata(self, metadata):
        text = str(metadata) if metadata is not None else ""
        parsed = {}

        for match in re.finditer(r"([A-Za-z0-9_]+)\s*\[([^\]]*)\]", text):
            key = match.group(1).strip().lower()
            parsed[key] = match.group(2).strip()

        denoise = round(self._parse_float(parsed.get("denoise"), 0.40), 2)
        guide_size = self._parse_float(parsed.get("guide_size"), 768)
        feather = self._parse_int(parsed.get("feather"), 10)
        bbox_crop_factor = round(self._parse_float(parsed.get("bbox_crop_factor"), 2.5), 1)

        return (denoise, guide_size, feather, bbox_crop_factor)
# ---------------------------------------------------------------------------
