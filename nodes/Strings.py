# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# Merges two strings with an optional delimiter if both strings are not empty. 
# Handles None or missing inputs as empty string.
# v1.1.0 Added 8/25/26
# ----------------------------------------------------------------------------
class AnyType(str):
    def __eq__(self, _) -> bool:
        return True
    def __ne__(self, _) -> bool:
        return False
    def __hash__(self) -> int:
        return super().__hash__()

ANY_TYPE = AnyType("*")
# ----------------------------------------------------------------------------
class MarMergeTwoStrings:
    DESCRIPTION = "Merges two strings with an optional delimiter if both strings are not empty. Handles None or missing inputs as empty string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                "string_a": ("STRING", {
                    "default": "", 
                    "forceInput": True,
                    "tooltip": "First input string. If disconnected or None, treated as empty."
                }),
                "string_b": ("STRING", {
                    "default": "", 
                    "forceInput": True,
                    "tooltip": "Second input string. If disconnected or None, treated as empty."
                }),
                "delimiter": ("STRING", {
                    "default": " ", 
                    "multiline": False,
                    "tooltip": "Delimiter added between string_a and string_b only when both contain text."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("merged_string",)
    OUTPUT_TOOLTIPS = ("The merged output string, or an empty string if both inputs are empty.",)
    
    FUNCTION = "merge"
    CATEGORY = "MDSNodes/Text"

    def merge(self, string_a=None, string_b=None, delimiter=" "):
        # Sanitize inputs: Treat None or non-string inputs safely as strings
        str_a = str(string_a).strip() if string_a is not None else ""
        str_b = str(string_b).strip() if string_b is not None else ""
        delim = str(delimiter) if delimiter is not None else ""

        # Delimiter logic: add delimiter only if both sides contain text
        if str_a and str_b:
            result = f"{str_a}{delim}{str_b}"
        elif str_a:
            result = str_a
        elif str_b:
            result = str_b
        else:
            result = ""

        return (result,)
# ----------------------------------------------------------------------------
# Anything to String
# ----------------------------------------------------------------------------
class MarCStr:
    DESCRIPTION = "Converts any incoming data type safely into a standard string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Wildcard type "*" allows connection from any node output slot
                "any_input": (ANY_TYPE, {
                    "forceInput": True,
                    "tooltip": "Connect any data type (INT, FLOAT, COMBO, MODEL, etc.) here."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("string",)
    OUTPUT_TOOLTIPS = ("The input data converted into a clean text string.",)
    FUNCTION = "convert"
    CATEGORY = "MDSNodes/Text"

    def convert(self, any_input=None):
        if any_input is None:
            return ("",)
        return (str(any_input),)
# ----------------------------------------------------------------------------
# Performs up to 8 sequential search and replace operations on a main text string.
# Added v1.8.0
# ----------------------------------------------------------------------------
class MarStrReplaceMultiple:
    DESCRIPTION = "Performs up to 8 sequential search and replace operations on a main text string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # main text box to be modified
                "main_text": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": True,
                        "tooltip": "The main text block to be modified."
                    }
                ),
                "search_1": ("STRING", {"default": "", "multiline": False}),
                "replace_1": ("STRING", {"default": "", "multiline": False}),
                
                "search_2": ("STRING", {"default": "", "multiline": False}),
                "replace_2": ("STRING", {"default": "", "multiline": False}),
                
                "search_3": ("STRING", {"default": "", "multiline": False}),
                "replace_3": ("STRING", {"default": "", "multiline": False}),
                
                "search_4": ("STRING", {"default": "", "multiline": False}),
                "replace_4": ("STRING", {"default": "", "multiline": False}),
                
                "search_5": ("STRING", {"default": "", "multiline": False}),
                "replace_5": ("STRING", {"default": "", "multiline": False}),

                "search_6": ("STRING", {"default": "", "multiline": False}),
                "replace_6": ("STRING", {"default": "", "multiline": False}),
                
                "search_7": ("STRING", {"default": "", "multiline": False}),
                "replace_7": ("STRING", {"default": "", "multiline": False}),
                
                "search_8": ("STRING", {"default": "", "multiline": False}),
                "replace_8": ("STRING", {"default": "", "multiline": False}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("result_text",)
    OUTPUT_TOOLTIPS = ("The final string after all replacements have been applied.",)
    
    FUNCTION = "process_text"
    CATEGORY = "MDSNodes/Text"

    def process_text(self, main_text, search_1, replace_1, search_2, replace_2, search_3, replace_3, search_4, replace_4, search_5, replace_5, search_6, replace_6, search_7, replace_7, search_8, replace_8):
        # Cast the main input to a string to ensure safe manipulation
        result = str(main_text) if main_text is not None else ""
        
        pairs = (
            (search_1, replace_1),
            (search_2, replace_2),
            (search_3, replace_3),
            (search_4, replace_4),
            (search_5, replace_5),
            (search_6, replace_6),
            (search_7, replace_7),
            (search_8, replace_8),
        )

        # Sequentially execute search and replace for each pair
        for s_val, r_val in pairs:
            if s_val:
                result = result.replace(str(s_val), str(r_val) if r_val is not None else "")
            
        return (result,)
# ------------------------------------------------------------------------------
# Performs a single search and replace operation on a main text string.
# Added v1.8.0
# ------------------------------------------------------------------------------
class MarStrReplaceSingle:
    DESCRIPTION = "Performs a single search and replace operation on a string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Renamed from "main_text" to "string"
                "string": (
                    "STRING",
                    {
                        "forceInput": True,
                        "tooltip": "The text block to be modified."
                    }
                ),
                "search": ("STRING", {"default": "", "multiline": False}),
                "replace": ("STRING", {"default": "", "multiline": False}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("STRING",)
    OUTPUT_TOOLTIPS = ("The final string after the replacement has been applied.",)
    
    FUNCTION = "process_text"
    CATEGORY = "MDSNodes/Text"

    # Updated function arguments to match the new input name
    def process_text(self, string, search, replace):
        # Cast the input to a string to ensure safe manipulation
        result = str(string) if string is not None else ""
        
        # Execute search and replace
        if search:
            result = result.replace(str(search), str(replace) if replace is not None else "")
            
        return (result,)
# ------------------------------------------------------------------------------
# Dual Multiline Text Input Node
# Added v1.8.0 
# ------------------------------------------------------------------------------
class MarTextMultilineDual:
    DESCRIPTION = "Provides two independent multiline text boxes and outputs both strings."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text_a": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "First multiline text input."
                }),
                "text_b": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Second multiline text input."
                }),
            }
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("text_a", "text_b")
    OUTPUT_TOOLTIPS = (
        "Output of the first multiline text.",
        "Output of the second multiline text."
    )

    FUNCTION = "process"
    CATEGORY = "MDSNodes/Text"

    def process(self, text_a="", text_b=""):
        out_a = str(text_a) if text_a is not None else ""
        out_b = str(text_b) if text_b is not None else ""
        return (out_a, out_b)
# ------------------------------------------------------------------------------
# Look up a Key and return value from up to 8 key/value slots.
# Added v1.8.0
# ------------------------------------------------------------------------------
class MarKeyValueSelector8:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "key": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "forceInput": True,
                    "tooltip": "Lookup name.",
                }),
            },
            "optional": {
                "key1": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 1 name. Match this against the key input.",
                }),
                "value1": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 1 text. Returned on value when key matches key1.",
                }),
                "key2": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 2 name. Match this against the key input.",
                }),
                "value2": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 2 text. Returned on value when key matches key2.",
                }),
                "key3": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 3 name. Match this against the key input.",
                }),
                "value3": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 3 text. Returned on value when key matches key3.",
                }),
                "key4": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 4 name. Match this against the key input.",
                }),
                "value4": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 4 text. Returned on value when key matches key4.",
                }),
                "key5": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 5 name. Match this against the key input.",
                }),
                "value5": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 5 text. Returned on value when key matches key5.",
                }),
                "key6": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 6 name. Match this against the key input.",
                }),
                "value6": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 6 text. Returned on value when key matches key6.",
                }),
                "key7": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 7 name. Match this against the key input.",
                }),
                "value7": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 7 text. Returned on value when key matches key7.",
                }),
                "key8": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Slot 8 name. Match this against the key input.",
                }),
                "value8": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Slot 8 text. Returned on value when key matches key8.",
                }),
                "default": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Fallback text. Returned on value when key matches none of key1 to key8. Slot output is 0.",
                }),
                "case_sensitive": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "Off: case and surrounding spaces are ignored.",
                }),
            },
        }

    RETURN_TYPES = ("STRING", "INT")
    RETURN_NAMES = ("value", "slot")
    OUTPUT_TOOLTIPS = (
        "Matched multiline text from the selected slot, or default if nothing matched.",
        "Matched slot number 1 to 8. 0 means no match and default was used.",
    )
    FUNCTION = "select"
    CATEGORY = "MDSNodes/Text"
    DESCRIPTION = (
        "Select one multiline string from 8 named slots. "
        "The first slot whose key matches is returned on value, with the slot number on slot. "
        "Empty slot keys are skipped. If nothing matches, default is returned and slot is 0."
    )

    def select(
        self,
        key,
        key1="",
        value1="",
        key2="",
        value2="",
        key3="",
        value3="",
        key4="",
        value4="",
        key5="",
        value5="",
        key6="",
        value6="",
        key7="",
        value7="",
        key8="",
        value8="",
        default="",
        case_sensitive=False,
    ):
        key_str = str(key) if key is not None else ""
        needle = key_str if case_sensitive else key_str.strip().lower()
        slots = (
            (1, key1, value1),
            (2, key2, value2),
            (3, key3, value3),
            (4, key4, value4),
            (5, key5, value5),
            (6, key6, value6),
            (7, key7, value7),
            (8, key8, value8),
        )

        for slot, slot_key, slot_val in slots:
            slot_key_str = str(slot_key) if slot_key is not None else ""
            if not slot_key_str.strip():
                continue
            compare = slot_key_str if case_sensitive else slot_key_str.strip().lower()
            if compare == needle:
                return (str(slot_val) if slot_val is not None else "", slot)

        return (str(default) if default is not None else "", 0)
# ------------------------------------------------------------------------------
# Look up a Key and return value from up to 16 key/value slots.
# Added v2.0.0
# ------------------------------------------------------------------------------
class MarKeyValueSelector16:
    @classmethod
    def INPUT_TYPES(cls):
        optional = {
            "fallback": ("STRING", {
                "default": "",
                "multiline": False,
                "forceInput": True,
                "tooltip": "Optional fallback input. Passed to value when no key matches (takes priority over default).",
            }),
        }
        for i in range(1, 17):
            optional[f"key{i}"] = ("STRING", {
                "default": "",
                "multiline": False,
                "tooltip": f"Slot {i} name. Match this against the key input.",
            })
            optional[f"value{i}"] = ("STRING", {
                "default": "",
                "multiline": False,
                "tooltip": f"Slot {i} text. Returned on value when key matches key{i}.",
            })

        optional["default"] = ("STRING", {
            "default": "",
            "multiline": False,
            "tooltip": "Fallback text. Returned on value when key matches none of key1 to key16 and fallback is not connected. Slot output is 0.",
        })
        optional["case_sensitive"] = ("BOOLEAN", {
            "default": False,
            "tooltip": "Off: case and surrounding spaces are ignored.",
        })

        return {
            "required": {
                "key": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "forceInput": True,
                    "tooltip": "Lookup name.",
                }),
            },
            "optional": optional,
        }

    RETURN_TYPES = ("STRING", "INT")
    RETURN_NAMES = ("value", "slot")
    OUTPUT_TOOLTIPS = (
        "Matched text from the selected slot, or fallback/default if nothing matched.",
        "Matched slot number 1 to 16. 0 means no match and fallback or default was used.",
    )
    FUNCTION = "select"
    CATEGORY = "MDSNodes/Text"
    DESCRIPTION = (
        "Select one single-line string from 16 named slots. "
        "The first slot whose key matches is returned on value, with the slot number on slot. "
        "Empty slot keys are skipped. If nothing matches, the optional fallback input (or default if unconnected) is returned and slot is 0."
    )

    def select(self, key, fallback=None, default="", case_sensitive=False, **kwargs):
        key_str = str(key) if key is not None else ""
        needle = key_str if case_sensitive else key_str.strip().lower()

        for slot in range(1, 17):
            slot_key = kwargs.get(f"key{slot}", "")
            slot_val = kwargs.get(f"value{slot}", "")
            slot_key_str = str(slot_key) if slot_key is not None else ""
            if not slot_key_str.strip():
                continue
            compare = slot_key_str if case_sensitive else slot_key_str.strip().lower()
            if compare == needle:
                return (str(slot_val) if slot_val is not None else "", slot)

        if fallback is not None:
            return (str(fallback), 0)

        return (str(default) if default is not None else "", 0)
# ------------------------------------------------------------------------------
# Searches an input string for a specific word and outputs a target value if found, otherwise outputs an empty string.
# Added v2.0.0
# ------------------------------------------------------------------------------
class MarStrSearchValueOutput:
    DESCRIPTION = "Searches an input string for a specific word. Outputs the specified value if found; otherwise, outputs an empty string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "string": (
                    "STRING",
                    {
                        "forceInput": True,
                        "tooltip": "The input string to search within."
                    }
                ),
                "search_word": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": False,
                        "tooltip": "The specific word or phrase to look for."
                    }
                ),
                "output_if_found": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": True,
                        "tooltip": "The string value to output if the search word is found."
                    }
                ),
                "case_sensitive": (
                    "BOOLEAN",
                    {
                        "default": False,
                        "tooltip": "Enable for exact case matching; disable for case-insensitive search."
                    }
                ),
            }
        }

    RETURN_TYPES = ("STRING", "BOOLEAN")
    RETURN_NAMES = ("result_string", "found")
    OUTPUT_TOOLTIPS = (
        "The output value if the word is found, or an empty string if not.",
        "True if the word was found, False otherwise."
    )

    FUNCTION = "search_text"
    CATEGORY = "MDSNodes/Text"

    def search_text(self, string=None, search_word="", output_if_found="", case_sensitive=False):
        # Safely treat None or missing inputs as empty strings
        in_str = str(string) if string is not None else ""
        word_str = str(search_word) if search_word is not None else ""
        out_val = str(output_if_found) if output_if_found is not None else ""

        # Return empty string immediately if inputs are blank or whitespace-only
        if not in_str.strip() or not word_str.strip():
            return ("", False)

        # Evaluate match based on case sensitivity toggle
        if case_sensitive:
            is_found = word_str in in_str
        else:
            is_found = word_str.lower() in in_str.lower()

        if is_found:
            return (out_val, True)

        return ("", False)
# ------------------------------------------------------------------------------
# String Trim Fallback: return second string if first one is empty.
# v1.8.0 Added
# ------------------------------------------------------------------------------
class MarStrTrimFallback:
    DESCRIPTION = "Trims the primary string (string_a). If it is empty after trimming, it outputs the trimmed fallback string (fallback_b). Otherwise, it outputs the trimmed primary string."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                "string_a": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Primary string input. Trimmed and returned if non-empty."
                }),
                "fallback_b": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Fallback string input. Trimmed and returned if string_a is empty."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("string",)
    OUTPUT_TOOLTIPS = ("The trimmed primary string, or the trimmed fallback string if the primary string is empty.",)
    FUNCTION = "process_strings"
    CATEGORY = "MDSNodes/Text"

    def process_strings(self, string_a: str = "", fallback_b: str = ""):
        trimmed_a = str(string_a).strip() if string_a is not None else ""
        trimmed_b = str(fallback_b).strip() if fallback_b is not None else ""
        
        result = trimmed_a if trimmed_a != "" else trimmed_b
        return (result,)
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------