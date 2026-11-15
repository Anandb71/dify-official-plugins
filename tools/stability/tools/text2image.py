from typing import Any,Generator
from requests import post
from dify_plugin.entities.tool import ToolInvokeMessage
from tools.base import BaseStabilityAuthorization
from dify_plugin import Tool


class StableDiffusionTool(Tool, BaseStabilityAuthorization):
    """
    This class is responsible for providing the stable diffusion tool.
    """

    model_endpoint_map: dict[str, str] = {
        "sd3.5-large": "/v2beta/stable-image/generate/sd3",
        "sd3.5-medium": "/v2beta/stable-image/generate/sd3",
        "sd3.5-large-turbo": "/v2beta/stable-image/generate/sd3",
        "core": "/v2beta/stable-image/generate/core",
    }

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage,None,None]:
        """
        Invoke the tool.
        """
        payload = {
            "prompt": tool_parameters.get("prompt", ""),
            "aspect_ratio": tool_parameters.get("aspect_ratio", "16:9") or tool_parameters.get("aspect_radio", "16:9"),
            "mode": "text-to-image",
            "seed": tool_parameters.get("seed", 0),
            "output_format": "png",
        }
        model = tool_parameters.get("model", "core")
        model = {"sd3": "sd3.5-large", "sd3-turbo": "sd3.5-large-turbo"}.get(model, model)
        if model.startswith("sd3.5-"):
            payload["model"] = model
        if model != "sd3.5-large-turbo":
            payload["negative_prompt"] = tool_parameters.get("negative_prompt", "")
        response = post(
            self.get_base_url(self.runtime.credentials) + self.model_endpoint_map[model],
            headers={"accept": "image/*", **self.generate_authorization_headers(self.runtime.credentials)},
            files={key: (None, str(value)) for (key, value) in payload.items()},
            timeout=(5, 30),
        )
        if not response.status_code == 200:
            raise Exception(response.text)
        yield self.create_blob_message(
            blob=response.content, meta={"mime_type": "image/png"}
        )
