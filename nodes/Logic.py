# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# Is Empty: Checks if an incoming input is empty, None, or disconnected.
# Outputs True if empty, False if it contains data.
# v1.8.0 Added
# ---------------------------------------------------------------------------


class AnyType(str):
    """Wildcard type that matches any ComfyUI socket type in backend validation."""
    def __ne__(self, __value: object) -> bool:
        return False


ANY_TYPE = AnyType("*")


# ---------------------------------------------------------------------------
class MarIsEmpty:
    DESCRIPTION = "Checks if an incoming input is empty, None, or disconnected. Outputs True if empty, False if it contains data."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                # The "*" wildcard allows you to plug any data type into this slot.
                # Placing it in "optional" ensures it gracefully defaults to None if left disconnected.
                "any_input": (ANY_TYPE, {
                    "forceInput": True,
                    "tooltip": "The input to evaluate. If disconnected or an empty string, the node outputs True."
                })
            }
        }

    RETURN_TYPES = ("BOOLEAN",)
    RETURN_NAMES = ("is_empty",)
    OUTPUT_TOOLTIPS = ("True if the input is empty/None, False otherwise.",)

    FUNCTION = "evaluate"
    CATEGORY = "MDSNodes/Logic"

    def evaluate(self, any_input=None):
        # 1. Check if the input is completely disconnected (None)
        if any_input is None:
            return (True,)

        # 2. Check if the input is a string and is completely blank
        if isinstance(any_input, str):
            return (any_input.strip() == "",)

        # 3. Check if the input is an empty collection (list, dict, tuple, set)
        if isinstance(any_input, (list, dict, tuple, set)):
            return (len(any_input) == 0,)

        # 4. Check if the input is an empty tensor (0 elements)
        if hasattr(any_input, "numel") and callable(any_input.numel):
            return (int(any_input.numel()) == 0,)

        # 5. If it has any other data, it is not empty
        return (False,)
# ---------------------------------------------------------------------------
# v2.0.0 Added
# Searches an input string for a specific word and outputs True if found, otherwise False.
# ---------------------------------------------------------------------------
class MarStrIsFound:
    DESCRIPTION = "Searches an input string for a specific word (case-insensitive). Outputs True if found; otherwise, outputs False."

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
            }
        }

    RETURN_TYPES = ("BOOLEAN",)
    RETURN_NAMES = ("found",)
    OUTPUT_TOOLTIPS = (
        "True if the word was found, False otherwise.",
    )

    FUNCTION = "search_text"
    CATEGORY = "MDSNodes/Logic"

    def search_text(self, string=None, search_word=""):
        # Safely treat None or missing inputs as empty strings
        in_str = str(string) if string is not None else ""
        word_str = str(search_word) if search_word is not None else ""

        # Return False immediately if inputs are blank or whitespace-only
        if not in_str.strip() or not word_str.strip():
            return (False,)

        # Case-insensitive search
        is_found = word_str.lower() in in_str.lower()
        return (is_found,)
# ---------------------------------------------------------------------------