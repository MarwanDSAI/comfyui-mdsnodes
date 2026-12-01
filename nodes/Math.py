# ---------------------------------------------------------------------------#
#                       ComfyUI MDS Custom Nodes                             #
# ---------------------------------------------------------------------------#
# Rounds an incoming float to a chosen number of decimal places (0-5) and outputs both FLOAT and STRING.
# v1.8.0 Added
# ---------------------------------------------------------------------------
class MarRound:
    DESCRIPTION = "Rounds an incoming float to a chosen number of decimal places (0-5) and outputs both FLOAT and STRING."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "float_val": ("FLOAT", {
                    "forceInput": True,
                    "tooltip": "The floating-point number to round."
                }),
                "decimals": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 5,
                    "step": 1,
                    "tooltip": "Number of decimal places to round to."
                }),
            }
        }

    RETURN_TYPES = ("FLOAT", "STRING")
    RETURN_NAMES = ("FLOAT", "STRING")
    OUTPUT_TOOLTIPS = (
        "The rounded number as a float.",
        "The rounded number formatted as a string."
    )
    FUNCTION = "round_float"
    CATEGORY = "MDSNodes/Math"

    def round_float(self, float_val, decimals):
        decimals = int(decimals)
        val = float(float_val) if float_val is not None else 0.0
        rounded_val = round(val, decimals)

        # Normalize negative zero (-0.0) to positive zero (0.0)
        if rounded_val == 0:
            rounded_val = 0.0

        # When decimals is 0, format cleanly as an integer string
        if decimals == 0:
            str_val = f"{int(rounded_val)}"
        else:
            str_val = f"{rounded_val:.{decimals}f}"

        return (float(rounded_val), str_val)
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------