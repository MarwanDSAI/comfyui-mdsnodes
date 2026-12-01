# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# Universal Debug / Show Anything Node
# Added v2.0.0
# ---------------------------------------------------------------------------
import json
import torch
import numpy as np
# ---------------------------------------------------------------------------
class AnyType(str):
    """Wildcard type that matches any ComfyUI socket type in backend validation."""
    def __ne__(self, __value: object) -> bool:
        return False


ANY_TYPE = AnyType("*")


def _serialize_fallback(obj):
    """Formats tensors cleanly when nested inside dicts/lists (e.g., LATENT, CONDITIONING)."""
    if hasattr(obj, "shape"):
        dtype = getattr(obj, "dtype", "unknown")
        return f"Tensor(shape={list(obj.shape)}, dtype={dtype})"
    return str(obj)


# ---------------------------------------------------------------------------
class MarShowAny:
    DESCRIPTION = "Debug node that accepts any input type, displays its value as text on the node, and passes it through."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                # Wildcard "*" allows connecting any data type
                "any_input": (ANY_TYPE, {
                    "forceInput": True,
                    "tooltip": "Connect any wire here to inspect and debug its value."
                }),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = (ANY_TYPE,)
    RETURN_NAMES = ("passthrough",)
    OUTPUT_TOOLTIPS = (
        "Passes the original unmodified data straight through.",
    )

    FUNCTION = "show_value"
    CATEGORY = "MDSNodes/Debug"
    OUTPUT_NODE = True  # Required to trigger UI execution updates

    def show_value(self, any_input=None, unique_id=None, extra_pnginfo=None):
        # 1. Format incoming object into clean text
        if any_input is None:
            text_out = "None (Disconnected or Null)"
        elif isinstance(any_input, str):
            text_out = any_input
        elif isinstance(any_input, (list, dict, tuple)):
            try:
                text_out = json.dumps(any_input, indent=2, default=_serialize_fallback)
            except Exception:
                text_out = str(any_input)
        elif hasattr(any_input, "shape"):
            dtype = getattr(any_input, "dtype", "unknown")
            text_out = f"Tensor(shape={list(any_input.shape)}, dtype={dtype})"
        else:
            try:
                text_out = str(any_input)
            except Exception as e:
                text_out = f"<Unprintable {type(any_input).__name__}: {e}>"

        # 2. Persist text in workflow JSON so it stays visible on reload
        if unique_id is not None and extra_pnginfo is not None:
            extra_info = extra_pnginfo[0] if isinstance(extra_pnginfo, list) and extra_pnginfo else extra_pnginfo
            if isinstance(extra_info, dict) and "workflow" in extra_info:
                workflow = extra_info["workflow"]
                if isinstance(workflow, dict):
                    node = next((x for x in workflow.get("nodes", []) if isinstance(x, dict) and str(x.get("id")) == str(unique_id)), None)
                    if node:
                        node["widgets_values"] = [text_out]

        # 3. "ui" sends the text payload to LiteGraph JS frontend
        return {
            "ui": {"text": [text_out]},
            "result": (any_input,)
        }
# ---------------------------------------------------------------------------
# Universal Debug / Single-Line Text Display Node
# Added v2.0.0
# ---------------------------------------------------------------------------
class MarShowAnyOneLine:
    DESCRIPTION = "Debug node that accepts any input type, formats it into a single-line string, displays it on the node, and passes it through."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                "any_input": (ANY_TYPE, {
                    "forceInput": True,
                    "tooltip": "Connect any wire here to inspect and debug its value in a single line."
                }),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = (ANY_TYPE,)
    RETURN_NAMES = ("passthrough",)
    OUTPUT_TOOLTIPS = (
        "Passes the original unmodified data straight through.",
    )

    FUNCTION = "show_value"
    CATEGORY = "MDSNodes/Debug"
    OUTPUT_NODE = True

    def show_value(self, any_input=None, unique_id=None, extra_pnginfo=None):
        # 1. Format incoming value into text
        if any_input is None:
            text_out = "None (Disconnected or Null)"
        elif isinstance(any_input, str):
            text_out = any_input
        elif isinstance(any_input, (list, dict, tuple)):
            try:
                # No indentation to keep compact
                text_out = json.dumps(any_input, default=_serialize_fallback)
            except Exception:
                text_out = str(any_input)
        elif hasattr(any_input, "shape"):
            dtype = getattr(any_input, "dtype", "unknown")
            text_out = f"Tensor(shape={list(any_input.shape)}, dtype={dtype})"
        else:
            try:
                text_out = str(any_input)
            except Exception as e:
                text_out = f"<Unprintable {type(any_input).__name__}: {e}>"

        # 2. Flatten all newlines and excess whitespace into a single line
        text_out = " ".join(text_out.split())

        # 3. Persist the text in workflow metadata across reloads
        if unique_id is not None and extra_pnginfo is not None:
            extra_info = extra_pnginfo[0] if isinstance(extra_pnginfo, list) and extra_pnginfo else extra_pnginfo
            if isinstance(extra_info, dict) and "workflow" in extra_info:
                workflow = extra_info["workflow"]
                if isinstance(workflow, dict):
                    node = next((x for x in workflow.get("nodes", []) if isinstance(x, dict) and str(x.get("id")) == str(unique_id)), None)
                    if node:
                        node["widgets_values"] = [text_out]

        # 4. UI send & output passthrough
        return {
            "ui": {"text": [text_out]},
            "result": (any_input,)
        }
# ---------------------------------------------------------------------------
# Debug node that accepts any input type and raises an error if the input
# is unconnected or empty. Has no outputs (terminal debug sink).
# Added v2.0.0
# ---------------------------------------------------------------------------
class MarDebugAssertNotEmpty:
    DESCRIPTION = (
        "Debug node that accepts any input and throws an error if the input "
        "is unconnected, None, an empty string, an empty collection, or an "
        "empty tensor."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "error_message": (
                    "STRING",
                    {
                        "default": "Debug Error: Input is empty!",
                        "multiline": False,
                        "tooltip": "Custom error message displayed when the input is empty.",
                    },
                ),
                "strip_whitespace": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "label_on": "ON",
                        "label_off": "OFF",
                        "tooltip": "When ON, whitespace-only strings are treated as empty.",
                    },
                ),
            },
            "optional": {
                "any_input": (
                    ANY_TYPE,
                    {
                        "tooltip": "Any value to validate. Throws an error if unconnected or empty.",
                    },
                ),
            },
        }

    CATEGORY = "MDSNodes/Debug"
    RETURN_TYPES = ()
    RETURN_NAMES = ()
    OUTPUT_TOOLTIPS = ()
    FUNCTION = "check_input"
    OUTPUT_NODE = True

    @staticmethod
    def _is_empty(value, strip_whitespace=True):
        if value is None:
            return True
        if isinstance(value, str):
            return len(value.strip()) == 0 if strip_whitespace else len(value) == 0
        if isinstance(value, (list, tuple, dict, set)):
            return len(value) == 0
        if isinstance(value, torch.Tensor):
            return value.numel() == 0
        if isinstance(value, np.ndarray):
            return value.size == 0
        return False

    def check_input(self, error_message, strip_whitespace=True, any_input=None):
        if self._is_empty(any_input, strip_whitespace=strip_whitespace):
            msg = error_message.strip() if error_message and error_message.strip() else "Debug Error: Input is empty!"
            raise ValueError(msg)

        return ()
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------