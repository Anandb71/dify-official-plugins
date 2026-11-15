import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from dify_plugin.entities.tool import ToolInvokeMessage, ToolRuntime
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
from tools.base import BaseStabilityAuthorization
from tools.text2image import StableDiffusionTool


class StabilityMigrationTests(unittest.TestCase):
    def invoke(self, model="core", base_url=None, response=None):
        tool = StableDiffusionTool(
            runtime=ToolRuntime(
                credentials={"api_key": "test-key", "base_url": base_url},
                user_id=None,
                session_id=None,
            ),
            session=Mock(),
        )
        with patch("tools.text2image.post", return_value=response or SimpleNamespace(
            status_code=200, content=b"image-bytes"
        )) as post:
            messages = list(tool._invoke({"model": model, "prompt": "a lighthouse"}))
        return messages, post.call_args

    def test_core_uses_comfy_bearer_and_returns_png_blob(self):
        messages, call = self.invoke()
        self.assertEqual(call.args[0], "https://stability.comfy.org/v2beta/stable-image/generate/core")
        self.assertEqual(call.kwargs["headers"], {"accept": "image/*", "Authorization": "Bearer test-key"})
        self.assertEqual(call.kwargs["files"]["prompt"], (None, "a lighthouse"))
        self.assertNotIn("model", call.kwargs["files"])
        self.assertEqual(messages[0].type, ToolInvokeMessage.MessageType.BLOB)
        self.assertEqual(messages[0].message.blob, b"image-bytes")
        self.assertEqual(messages[0].meta, {"mime_type": "image/png"})

    def test_sd35_models_and_saved_workflow_aliases(self):
        for model, expected in [
            ("sd3.5-large", "sd3.5-large"),
            ("sd3.5-large-turbo", "sd3.5-large-turbo"),
            ("sd3.5-medium", "sd3.5-medium"),
            ("sd3", "sd3.5-large"),
            ("sd3-turbo", "sd3.5-large-turbo"),
        ]:
            with self.subTest(model=model):
                _, call = self.invoke(model)
                self.assertEqual(call.args[0], "https://stability.comfy.org/v2beta/stable-image/generate/sd3")
                self.assertEqual(call.kwargs["files"]["model"], (None, expected))

    def test_explicit_endpoints_keep_path_and_auth(self):
        for base in ["https://api.stability.ai/", "https://images.example.test/proxy/"]:
            with self.subTest(base=base):
                _, call = self.invoke(base_url=base)
                self.assertEqual(call.args[0], base + "v2beta/stable-image/generate/core")
                self.assertEqual(call.kwargs["headers"]["Authorization"], "Bearer test-key")

    def test_comfy_and_custom_credentials_do_not_call_account(self):
        with patch("requests.get", side_effect=AssertionError("Unexpected account request")):
            for base in [None, "https://stability.comfy.org/", "https://images.example.test"]:
                self.assertTrue(BaseStabilityAuthorization().sd_validate_credentials({"api_key": "key", "base_url": base}))

    def test_missing_or_blank_key_is_rejected(self):
        for key in ["", " "]:
            with self.subTest(key=key), patch("requests.get", side_effect=AssertionError("Unexpected account request")), self.assertRaises(ToolProviderCredentialValidationError):
                BaseStabilityAuthorization().sd_validate_credentials({"api_key": key})

    def test_legacy_account_validation_is_preserved(self):
        with patch("requests.get", return_value=SimpleNamespace(ok=False)) as get:
            with self.assertRaises(ToolProviderCredentialValidationError):
                BaseStabilityAuthorization().sd_validate_credentials({"api_key": "key", "base_url": "https://api.stability.ai/"})
        self.assertEqual(get.call_args.kwargs["url"], "https://api.stability.ai/v1/user/account")

    def test_generation_authentication_errors_are_reported(self):
        with self.assertRaisesRegex(Exception, "Invalid API key"):
            self.invoke(response=SimpleNamespace(status_code=401, text="Invalid API key"))


if __name__ == "__main__":
    unittest.main()
