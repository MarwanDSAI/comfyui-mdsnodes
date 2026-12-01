# --------------------------------------------------#
# ComfyUI-MDSNodes
# --------------------------------------------------#
import logging
# --------------------------------------------------

version_code = [2, 0, 1]
version_str = f"V{'.'.join(map(str, version_code))}"
logging.info(f"### Loading: ComfyUI-MDSNodes ({version_str})")

####################################################
# -------------------Image--------------------------
from .nodes.Image import MarLoadImageWithPath
from .nodes.Image import MarResolutionHub
# -------------------Loaders------------------------
from .nodes.Loaders import MarLoadCheckpointHubPro
from .nodes.Loaders import MarLoadDiffusionHubPro
from .nodes.Loaders import MarLoadModelHubPro
from .nodes.Loaders import MarUnloadAllModels
from .nodes.Loaders import MarModelShortHashExtractor
# -------------------Strings------------------------
from .nodes.Strings import MarMergeTwoStrings
from .nodes.Strings import MarCStr
from .nodes.Strings import MarStrReplaceMultiple
from .nodes.Strings import MarStrReplaceSingle
from .nodes.Strings import MarTextMultilineDual
from .nodes.Strings import MarKeyValueSelector8
from .nodes.Strings import MarKeyValueSelector16
from .nodes.Strings import MarStrSearchValueOutput
from .nodes.Strings import MarStrTrimFallback
# -------------------MetaData-----------------------
from .nodes.MetaData import MarMetaDataAppend
from .nodes.MetaData import MarMetaDataRemove
from .nodes.MetaData import MarMetaDataExtract
from .nodes.MetaData import MarMetaDataAppendSwitch
from .nodes.MetaData import MarMetaDataToJSON
from .nodes.MetaData import MarMetaDataCheckKeyValue
from .nodes.MetaData import MarMetaDataExtractDetailerSettings
# -------------------Switch------------------------
from .nodes.Switch import MarIntSwitch
from .nodes.Switch import MarStrSwitch
from .nodes.Switch import MarStrMultilineSwitch
from .nodes.Switch import MarFloat2Switch
from .nodes.Switch import MarModelSwitch
# -------------------Routing-----------------------
from .nodes.Routing import MarSetValue
from .nodes.Routing import MarGetValue
from .nodes.Routing import MarContextLora
from .nodes.Routing import MarContextMetadata
from .nodes.Routing import MarContextUltra
# ---------------Constants-------------------------
from .nodes.Constants import MarInteger
from .nodes.Constants import MarFloatNoDec
from .nodes.Constants import MarFloatOneDec
from .nodes.Constants import MarFloatTwoDec
from .nodes.Constants import MarEmptyVariables
from .nodes.Constants import MarGuideSize
from .nodes.Constants import MarDenoise
from .nodes.Constants import MarFeather
from .nodes.Constants import MarBBoxCropFactor
from .nodes.Constants import MarGenParamSelector
from .nodes.Constants import MarRatioCombobox
from .nodes.Constants import MarDetailerSettings
# -------------Logic--------------------------------
from .nodes.Logic import MarIsEmpty
from .nodes.Logic import MarStrIsFound
# -------------Math---------------------------------
from .nodes.Math import MarRound
# -------------Model--------------------------------
from .nodes.Model import MarCLIPSelect
from .nodes.Model import MarControlNetSelect
from .nodes.Model import MarSelectDiffusionModel
from .nodes.Model import MarTopUpscaleModelsSelector
from .nodes.Model import MarLoraSelector
from .nodes.Model import MarBBoxAndSAMModelSelector
from .nodes.Model import MarEmbeddingSelector
# -------------Debug--------------------------------
from .nodes.Debug import MarShowAny
from .nodes.Debug import MarShowAnyOneLine
from .nodes.Debug import MarDebugAssertNotEmpty
# -------------Misc---------------------------------
from .nodes.Misc import MarUMTWComboCustomPromptSelector
from .nodes.Misc import MarExtractFilenameFromPath
####################################################
# Map internal unique string IDs to Python classes
NODE_CLASS_MAPPINGS = {
    # -------------------Image--------------------------
    "MarLoadImageWithPath": MarLoadImageWithPath,
    "MarResolutionHub": MarResolutionHub,
    # -------------------Loaders------------------------
    "MarLoadCheckpointHubPro": MarLoadCheckpointHubPro,
    "MarLoadDiffusionHubPro": MarLoadDiffusionHubPro,
    "MarLoadModelHubPro": MarLoadModelHubPro,
    "MarUnloadAllModels": MarUnloadAllModels,
    "MarModelShortHashExtractor": MarModelShortHashExtractor,
    # -------------------Strings------------------------
    "MarMergeTwoStrings": MarMergeTwoStrings,
    "MarCStr": MarCStr,
    "MarStrReplaceMultiple": MarStrReplaceMultiple,
    "MarStrReplaceSingle": MarStrReplaceSingle,
    "MarTextMultilineDual": MarTextMultilineDual,
    "MarKeyValueSelector8": MarKeyValueSelector8,
    "MarKeyValueSelector16": MarKeyValueSelector16,
    "MarStrSearchValueOutput": MarStrSearchValueOutput,
    "MarStrTrimFallback": MarStrTrimFallback,
    # -------------------MetaData-----------------------
    "MarMetaDataAppend": MarMetaDataAppend,
    "MarMetaDataRemove": MarMetaDataRemove,
    "MarMetaDataExtract": MarMetaDataExtract,
    "MarMetaDataAppendSwitch": MarMetaDataAppendSwitch,
    "MarMetaDataToJSON": MarMetaDataToJSON,
    "MarMetaDataCheckKeyValue": MarMetaDataCheckKeyValue,
    "MarMetaDataExtractDetailerSettings": MarMetaDataExtractDetailerSettings,
    # -------------------Switch------------------------
    "MarIntSwitch": MarIntSwitch,
    "MarStrSwitch": MarStrSwitch,
    "MarStrMultilineSwitch": MarStrMultilineSwitch,
    "MarFloat2Switch": MarFloat2Switch,
    "MarModelSwitch": MarModelSwitch,
    # -------------------Routing-----------------------
    "MarSetValue": MarSetValue,
    "MarGetValue": MarGetValue,
    "MarContextLora": MarContextLora,
    "MarContextMetadata": MarContextMetadata,
    "MarContextUltra": MarContextUltra,
    # ---------------Constants-------------------------
    "MarInteger": MarInteger,
    "MarFloatNoDec": MarFloatNoDec,
    "MarFloatOneDec": MarFloatOneDec,
    "MarFloatTwoDec": MarFloatTwoDec,
    "MarEmptyVariables": MarEmptyVariables,
    "MarGuideSize": MarGuideSize,
    "MarDenoise": MarDenoise,
    "MarFeather": MarFeather,
    "MarBBoxCropFactor": MarBBoxCropFactor,
    "MarGenParamSelector": MarGenParamSelector,
    "MarRatioCombobox": MarRatioCombobox,
    "MarDetailerSettings": MarDetailerSettings,
    # -------------Logic--------------------------------
    "MarIsEmpty": MarIsEmpty,
    "MarStrIsFound": MarStrIsFound,
    # -------------Math---------------------------------
    "MarRound": MarRound,
    # -------------Model--------------------------------
    "MarCLIPSelect": MarCLIPSelect,
    "MarControlNetSelect": MarControlNetSelect,
    "MarSelectDiffusionModel": MarSelectDiffusionModel,
    "MarTopUpscaleModelsSelector": MarTopUpscaleModelsSelector,
    "MarLoraSelector": MarLoraSelector,
    "MarBBoxAndSAMModelSelector": MarBBoxAndSAMModelSelector,
    "MarEmbeddingSelector": MarEmbeddingSelector,
    # -------------Debug--------------------------------
    "MarShowAny": MarShowAny,
    "MarShowAnyOneLine": MarShowAnyOneLine,
    "MarDebugAssertNotEmpty": MarDebugAssertNotEmpty,
    # -------------Misc---------------------------------
    "MarUMTWComboCustomPromptSelector": MarUMTWComboCustomPromptSelector,
    "MarExtractFilenameFromPath": MarExtractFilenameFromPath,
}
####################################################
# Map internal string IDs to the friendly titles shown on the canvas
NODE_DISPLAY_NAME_MAPPINGS = {
    # -------------------Image--------------------------
    "MarLoadImageWithPath": "Load Image (With Path)",
    "MarResolutionHub": "Resolution Hub",
    # -------------------Loaders------------------------
    "MarLoadCheckpointHubPro": "Load Checkpoint Hub Pro",
    "MarLoadDiffusionHubPro": "Load Diffusion Model Hub Pro",
    "MarLoadModelHubPro": "Load Model Hub Pro",
    "MarUnloadAllModels": "Unload All Models",
    "MarModelShortHashExtractor": "Model Short Hash Extractor",
    # -------------------Strings------------------------
    "MarMergeTwoStrings": "Merge Two Strings",
    "MarCStr": "Convert to String",
    "MarStrReplaceMultiple": "String Replace (Multiple)",
    "MarStrReplaceSingle": "String Replace (Single)",
    "MarTextMultilineDual": "Text (Multiline) Dual",
    "MarKeyValueSelector8": "String Selector by Key (8 Strings)",
    "MarKeyValueSelector16": "String Selector by Key (16 Strings)",
    "MarStrSearchValueOutput": "String Search (Value Output)",
    "MarStrTrimFallback": "String Trim Fallback",
    # -------------------MetaData-----------------------
    "MarMetaDataAppend": "MetaData Append",
    "MarMetaDataRemove": "MetaData Remove",
    "MarMetaDataExtract": "MetaData Extract",
    "MarMetaDataAppendSwitch": "MetaData Append (Switch)",
    "MarMetaDataToJSON": "MetaData Convert to EXTRA_METADATA",
    "MarMetaDataCheckKeyValue": "MetaData Check Key & Value",
    "MarMetaDataExtractDetailerSettings": "MetaData Extract Detailer Settings",
    # -------------------Switch------------------------
    "MarIntSwitch": "Integer Switch",
    "MarStrSwitch": "String Switch",
    "MarStrMultilineSwitch": "String Switch (Multiline)",
    "MarFloat2Switch": "Float Switch (2 decimal)",
    "MarModelSwitch": "Model Switch",
    # -------------------Routing-----------------------
    "MarSetValue": "Set Value (Global)",
    "MarGetValue": "Get Value (Global)",
    "MarContextLora": "Context LoRAs",
    "MarContextMetadata": "Context Metadata",
    "MarContextUltra": "Context Ultra",
    # ---------------Constants-------------------------
    "MarInteger": "Integer",
    "MarFloatNoDec": "Float (No Dec)",
    "MarFloatOneDec": "Float (1 Dec)",
    "MarFloatTwoDec": "Float (2 Dec)",
    "MarEmptyVariables": "Empty",
    "MarGuideSize": "Guide Size",
    "MarDenoise": "Denoise",
    "MarFeather": "Feather Radius",
    "MarBBoxCropFactor": "BBox Crop Factor",
    "MarGenParamSelector": "Generation Parameters Hub",
    "MarRatioCombobox": "Ratio Combobox",
    "MarDetailerSettings": "Detailer Settings",
    # -------------Logic--------------------------------
    "MarIsEmpty": "Is Empty",
    "MarStrIsFound": "String Is Found",
    # -------------Math---------------------------------
    "MarRound": "Round",
    # -------------Model--------------------------------
    "MarCLIPSelect": "CLIP Select",
    "MarControlNetSelect": "ControlNet Select",
    "MarSelectDiffusionModel": "Select Diffusion Model",
    "MarTopUpscaleModelsSelector": "Top Upscale Models Selector",
    "MarLoraSelector": "LoRA Selector",
    "MarBBoxAndSAMModelSelector": "BBox and SAM Model Selector",
    "MarEmbeddingSelector": "Embedding Selector (Prompt Prefix)",
    # -------------Debug--------------------------------
    "MarShowAny": "Show Any / Debug",
    "MarShowAnyOneLine": "Show Any / Debug (compact)",
    "MarDebugAssertNotEmpty": "Debug Assert Not Empty",
    # -------------Misc---------------------------------
    "MarUMTWComboCustomPromptSelector": "UMTW Custom Prompt Selector",
    "MarExtractFilenameFromPath": "Filepath Split",
}
####################################################
# Points ComfyUI to frontend folder to load JS extensions
WEB_DIRECTORY = "./web"
####################################################
# Expose the mappings so ComfyUI can register the nodes upon server startup
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
