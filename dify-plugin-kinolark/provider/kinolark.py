from __future__ import annotations

from typing import Any

import requests
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

DEFAULT_API_BASE = "https://api.kinolark.com"
USER_AGENT = "Dify-Plugin-Kinolark/0.1.0"


class KinolarkProvider(ToolProvider):
    """Official Dify Tool Provider for Kinolark AI Video & Image APIs."""

    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("api_key") or "").strip()
        if not api_key:
            raise ToolProviderCredentialValidationError(
                "Kinolark API key is required. Get yours at https://kinolark.com."
            )

        api_base = str(credentials.get("api_base") or DEFAULT_API_BASE).strip().rstrip("/")
        if not api_base.startswith(("https://", "http://")):
            raise ToolProviderCredentialValidationError(
                "API Base URL must start with https:// or http://."
            )

        headers = {
            "Authorization": f"Bearer {api_key}",
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        }

        try:
            account_resp = requests.get(
                f"{api_base}/v1/account",
                headers=headers,
                timeout=15,
            )
            if account_resp.status_code in (401, 403):
                raise ToolProviderCredentialValidationError(
                    "Invalid Kinolark API key. Create or verify your key (kl_...) at https://kinolark.com."
                )
            if account_resp.status_code == 404:
                models_resp = requests.get(
                    f"{api_base}/v1/models",
                    headers=headers,
                    timeout=15,
                )
                if not models_resp.ok:
                    raise ToolProviderCredentialValidationError(
                        f"Kinolark endpoint validation failed (HTTP {models_resp.status_code})."
                    )
                return
            if not account_resp.ok:
                raise ToolProviderCredentialValidationError(
                    f"Kinolark credential check returned HTTP {account_resp.status_code}: "
                    f"{(account_resp.text or '')[:240]}"
                )
        except requests.RequestException as exc:
            raise ToolProviderCredentialValidationError(
                f"Failed to connect to Kinolark API ({api_base}): {exc}"
            ) from exc
