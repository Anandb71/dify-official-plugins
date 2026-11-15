import requests

from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class BaseStabilityAuthorization:
    def get_base_url(self, credentials: dict) -> str:
        return (credentials.get("base_url") or "https://stability.comfy.org").rstrip("/")

    def sd_validate_credentials(self, credentials: dict):
        """
        This method is responsible for validating the credentials.
        """
        api_key = credentials.get("api_key", "")
        if not api_key.strip():
            raise ToolProviderCredentialValidationError("API key is required.")

        # Comfy has no account endpoint. Authentication is checked on generation.
        if self.get_base_url(credentials) != "https://api.stability.ai":
            return True

        response = requests.get(
            url="https://api.stability.ai/v1/user/account",
            headers=self.generate_authorization_headers(credentials),
            timeout=(5, 30),
        )

        if not response.ok:
            raise ToolProviderCredentialValidationError("Invalid API key.")

        return True

    def generate_authorization_headers(self, credentials: dict) -> dict[str, str]:
        """
        This method is responsible for generating the authorization headers.
        """
        return {"Authorization": f'Bearer {credentials.get("api_key", "")}'}
