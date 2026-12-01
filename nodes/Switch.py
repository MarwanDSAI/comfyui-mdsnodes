# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# Outputs either the first or second integer depending on the boolean switch.
# v1.7.0 Added 
# ----------------------------------------------------------------------------
class MarIntSwitch:
    DESCRIPTION = "Outputs either the first or second integer depending on the boolean switch."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # The True/False toggle checkbox
                "switch": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "True outputs the First Int, False outputs the Second Int."
                }),
                # Native number text box for the first integer
                "true_switch_int": ("INT", {
                    "default": 1,
                    "min": -9007199254740991,
                    "max": 9007199254740991,
                    "step": 1,
                    "tooltip": "Value returned when the switch is True."
                }),
                # Native number text box for the second integer
                "false_switch_int": ("INT", {
                    "default": 0,
                    "min": -9007199254740991,
                    "max": 9007199254740991,
                    "step": 1,
                    "tooltip": "Value returned when the switch is False."
                }),
            }
        }

    RETURN_TYPES = ("INT",)
    RETURN_NAMES = ("INT",)
    OUTPUT_TOOLTIPS = ("The selected integer.",)

    FUNCTION = "select_int"
    CATEGORY = "MDSNodes/Switch"

    def select_int(self, switch, true_switch_int, false_switch_int):
        # Python routing to determine what data gets sent downstream based on the switch
        chosen = true_switch_int if switch else false_switch_int
        return (int(chosen),)
# ----------------------------------------------------------------------------
# Outputs either the first or second string depending on the boolean switch.
# Added v1.8.0
# ----------------------------------------------------------------------------
class MarStrSwitch:
    DESCRIPTION = "Outputs either the first or second string depending on the boolean switch."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # The True/False toggle checkbox
                "switch": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "True outputs the First String, False outputs the Second String."
                }),
                # Single-line text box for the first string
                "true_switch_string": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Text returned when the switch is True."
                }),
                # Single-line text box for the second string
                "false_switch_string": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Text returned when the switch is False."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("STRING",)
    OUTPUT_TOOLTIPS = ("The selected string.",)

    FUNCTION = "select_string"
    CATEGORY = "MDSNodes/Switch"

    def select_string(self, switch, true_switch_string, false_switch_string):
        # Python routing to determine what data gets sent downstream based on the switch
        chosen = true_switch_string if switch else false_switch_string
        return (str(chosen) if chosen is not None else "",)
# ----------------------------------------------------------------------------
# Outputs either the first or second multiline string depending on the boolean switch.
# Added v1.8.0 
# ----------------------------------------------------------------------------
class MarStrMultilineSwitch:
    DESCRIPTION = "Outputs either the first or second multiline string depending on the boolean switch."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # The True/False toggle checkbox
                "switch": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "True outputs the First String, False outputs the Second String."
                }),
                # Multiline text box for the first string
                "true_switch_string": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Text returned when the switch is True."
                }),
                # Multiline text box for the second string
                "false_switch_string": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "Text returned when the switch is False."
                }),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("STRING",)
    OUTPUT_TOOLTIPS = ("The selected multiline string.",)

    FUNCTION = "select_string"
    CATEGORY = "MDSNodes/Switch"

    def select_string(self, switch, true_switch_string, false_switch_string):
        # Python routing to determine what data gets sent downstream based on the switch
        chosen = true_switch_string if switch else false_switch_string
        return (str(chosen) if chosen is not None else "",)
# ----------------------------------------------------------------------------
# Outputs either the first or second float depending on the boolean switch.
# Added v1.8.0
# ----------------------------------------------------------------------------
class MarFloat2Switch:
    DESCRIPTION = "Outputs either the first or second float depending on the boolean switch."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # The True/False toggle checkbox
                "switch": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "True outputs the First Float, False outputs the Second Float."
                }),
                # Native number text box for the first float
                "true_switch_float": ("FLOAT", {
                    "default": 1.00,
                    "min": -9007199254740991,
                    "max": 9007199254740991,
                    "step": 0.01,
                    "round": 0.01,
                    "tooltip": "Value returned when the switch is True."
                }),
                # Native number text box for the second float
                "false_switch_float": ("FLOAT", {
                    "default": 0.00,
                    "min": -9007199254740991,
                    "max": 9007199254740991,
                    "step": 0.01,
                    "round": 0.01,
                    "tooltip": "Value returned when the switch is False."
                }),
            }
        }

    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("FLOAT",)
    OUTPUT_TOOLTIPS = ("The selected float.",)

    FUNCTION = "select_float"
    CATEGORY = "MDSNodes/Switch"

    def select_float(self, switch, true_switch_float, false_switch_float):
        # Python routing to determine what data gets sent downstream based on the switch
        chosen = true_switch_float if switch else false_switch_float
        return (round(float(chosen), 2),)
# ----------------------------------------------------------------------------
# Outputs either the first or second Model depending on the boolean switch.
# Added v1.8.0
# ----------------------------------------------------------------------------
class MarModelSwitch:
    """
    A switch node to alternate between Model A and Model B using a boolean toggle.
    - switch_on = True (ON)   -> outputs Model A
    - switch_on = False (OFF) -> outputs Model B
    """
    DESCRIPTION = "Outputs either Model A or Model B depending on the boolean toggle switch."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "switch_on": ("BOOLEAN", {
                    "default": True,
                    "label_on": "Model A (ON)",
                    "label_off": "Model B (OFF)",
                    "tooltip": "True outputs Model A, False outputs Model B."
                }),
            },
            "optional": {
                "model_a": ("MODEL", {
                    "lazy": True,
                    "tooltip": "Model output when switch_on is True (ON)."
                }),
                "model_b": ("MODEL", {
                    "lazy": True,
                    "tooltip": "Model output when switch_on is False (OFF)."
                }),
            }
        }

    RETURN_TYPES = ("MODEL",)
    RETURN_NAMES = ("MODEL",)
    OUTPUT_TOOLTIPS = ("The selected diffusion model.",)
    FUNCTION = "switch_models"
    CATEGORY = "MDSNodes/Switch"

    def check_lazy_status(self, switch_on, model_a=None, model_b=None):
        if switch_on and model_a is None:
            return ["model_a"]
        if not switch_on and model_b is None:
            return ["model_b"]
        return []

    def switch_models(self, switch_on=True, model_a=None, model_b=None):
        selected_model = model_a if switch_on else model_b
        return (selected_model,)
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------