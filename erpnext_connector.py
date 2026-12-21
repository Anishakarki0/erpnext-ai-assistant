import os
from urllib.parse import urlsplit

import requests


class ERPNextConnectorError(Exception):
    pass


class ERPNextConnector:
    def __init__(self):
        self.base_url = os.getenv(
            "ERPNEXT_BASE_URL", ""
        ).strip().rstrip("/")

        self.api_key = os.getenv(
            "ERPNEXT_API_KEY", ""
        ).strip()

        self.api_secret = os.getenv(
            "ERPNEXT_API_SECRET", ""
        ).strip()

        if not self.base_url:
            raise ERPNextConnectorError(
                "ERPNEXT_BASE_URL is not configured."
            )

        parsed = urlsplit(self.base_url)

        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
            or parsed.path
        ):
            raise ERPNextConnectorError(
                "ERPNext requires a valid HTTPS site URL."
            )

        if not self.api_key:
            raise ERPNextConnectorError(
                "ERPNEXT_API_KEY is not configured."
            )

        if not self.api_secret:
            raise ERPNextConnectorError(
                "ERPNEXT_API_SECRET is not configured."
            )

    def _get(self, endpoint, params=None):
        allowed_endpoints = {
            "/api/method/frappe.auth.get_logged_user",
            "/api/resource/Sales Order"
        }

        if endpoint not in allowed_endpoints:
            raise ERPNextConnectorError(
                "ERPNext endpoint is not permitted."
            )

        headers = {
            "Authorization": (
                f"token {self.api_key}:{self.api_secret}"
            ),
            "Accept": "application/json"
        }

        try:
            response = requests.get(
                self.base_url + endpoint,
                headers=headers,
                params=params,
                timeout=(5, 30),
                verify=True,
                allow_redirects=False
            )

            if response.status_code in (401, 403):
                raise ERPNextConnectorError(
                    "ERPNext authentication or permission denied."
                )

            if response.status_code != 200:
                raise ERPNextConnectorError(
                    f"ERPNext returned HTTP {response.status_code}."
                )

            payload = response.json()

            if not isinstance(payload, dict):
                raise ERPNextConnectorError(
                    "Invalid ERPNext response structure."
                )

            return payload

        except ERPNextConnectorError:
            raise

        except requests.exceptions.Timeout:
            raise ERPNextConnectorError(
                "ERPNext request timed out."
            ) from None

        except requests.exceptions.JSONDecodeError:
            raise ERPNextConnectorError(
                "ERPNext returned invalid JSON."
            ) from None

        except requests.exceptions.RequestException:
            raise ERPNextConnectorError(
                "ERPNext connection failed."
            ) from None

        except ValueError:
            raise ERPNextConnectorError(
                "ERPNext returned invalid JSON."
            ) from None

    def check_connection(self):
        payload = self._get(
            "/api/method/frappe.auth.get_logged_user"
        )

        user = payload.get("message")

        if (
            not isinstance(user, str)
            or not user.strip()
            or user.strip().lower() == "guest"
        ):
            raise ERPNextConnectorError(
                "ERPNext authenticated user could not be verified."
            )

        return {
            "connected": True,
            "user": user
        }
