from .nodes.gemma_to_qwen_adapter_apply import GemmaToQwenAdapterApply
from .nodes.random_number_plus import RandomNumberPlus
from .nodes.random_number_plus_x import RandomNumberPlusX
from .nodes.save_image_plus import SaveImagePlus
from .nodes.save_text_plus import SaveTextPlus
from .nodes.save_video_plus import SaveVideoPlus
from .nodes.z_simple_anthropic_agent import ZSimpleAnthropicAgent
from .nodes.z_simple_openai_agent import ZSimpleOpenAIAgent
from .nodes.zimage_turbo_progressive import ZImageTurboProgressive
from .nodes.z_image_upscale_plus import ZImageUpscalePlus
from .nodes.ltx_video_turbo_progressive import ZLTXVideoTurboProgressive
from .nodes.prompt_enhance_plus import PromptEnhancePlus
from .nodes.train_gemma_qwen_adapter import TrainGemmaToQwenAdapter
from .nodes.z_advanced_progressive_sampler import ZAdvancedProgressiveSampler

NODE_CLASS_MAPPINGS = {
    "RandomNumberPlus": RandomNumberPlus,
    "RandomNumberPlusX": RandomNumberPlusX,
    "SaveImagePlus": SaveImagePlus,
    "SaveTextPlus": SaveTextPlus,
    "SaveVideoPlus": SaveVideoPlus,
    "ZImageTurboProgressive": ZImageTurboProgressive,
    "ZImageUpscalePlus": ZImageUpscalePlus,
    "ZSimpleAnthropicAgent": ZSimpleAnthropicAgent,
    "ZSimpleOpenAIAgent": ZSimpleOpenAIAgent,
    "ZLTXVideoTurboProgressive": ZLTXVideoTurboProgressive,
    "PromptEnhancePlus": PromptEnhancePlus,
    "TrainGemmaToQwenAdapter": TrainGemmaToQwenAdapter,
    "GemmaToQwenAdapterApply": GemmaToQwenAdapterApply,
    "ZAdvancedProgressiveSampler": ZAdvancedProgressiveSampler,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RandomNumberPlus": "Random Number Plus",
    "RandomNumberPlusX": "Random Number Plus X",
    "SaveImagePlus": "Save Image Plus",
    "SaveTextPlus": "Save Text Plus",
    "SaveVideoPlus": "Save Video Plus",
    "ZImageTurboProgressive": "Z-Image Turbo Progressive",
    "ZImageUpscalePlus": "Z-Image Upscale Plus",
    "ZSimpleAnthropicAgent": "ZSimple Anthropic Agent",
    "ZSimpleOpenAIAgent": "ZSimple OpenAI Agent",
    "ZLTXVideoTurboProgressive": "Z-LTX Video Turbo Progressive",
    "PromptEnhancePlus": "Prompt Enhance Plus",
    "TrainGemmaToQwenAdapter": "Train Gemma→Qwen Adapter (Z-Image)",
    "GemmaToQwenAdapterApply": "Apply Gemma→Qwen Adapter (Z-Image)",
    "ZAdvancedProgressiveSampler": "Z-Image Advanced Progressive Sampler",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]