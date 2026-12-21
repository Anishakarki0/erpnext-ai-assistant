import os
import unittest
from unittest.mock import patch, Mock

import requests

from erpnext_connector import (
    ERPNextConnector,
    ERPNextConnectorError
)


class TestERPNextConnector(unittest.TestCase):

    def setUp(self):
        self.config = {
            "ERPNEXT_BASE_URL": "https://erp.example.com",
            "ERPNEXT_API_KEY": "dummy-test-key",
            "ERPNEXT_API_SECRET": "dummy-test-secret"
        }

        env_patch = patch.dict(
            os.environ, self.config, clear=True
        )
        env_patch.start()
        self.addCleanup(env_patch.stop)

        request_patch = patch(
            "erpnext_connector.requests.get"
        )
        self.mock_get = request_patch.start()
        self.addCleanup(request_patch.stop)

    def set_response(self, status, payload):
        response = Mock()
        response.status_code = status
        response.json.return_value = payload
        self.mock_get.return_value = response
        return response

    def test_valid_configuration(self):
        connector = ERPNextConnector()
        self.assertEqual(
            connector.base_url,
            "https://erp.example.com"
        )
        self.mock_get.assert_not_called()

    def test_missing_site_url(self):
        os.environ["ERPNEXT_BASE_URL"] = ""
        with self.assertRaisesRegex(
            ERPNextConnectorError, "ERPNEXT_BASE_URL"
        ):
            ERPNextConnector()

    def test_missing_api_key(self):
        os.environ["ERPNEXT_API_KEY"] = ""
        with self.assertRaisesRegex(
            ERPNextConnectorError, "ERPNEXT_API_KEY"
        ):
            ERPNextConnector()

    def test_missing_api_secret(self):
        os.environ["ERPNEXT_API_SECRET"] = ""
        with self.assertRaisesRegex(
            ERPNextConnectorError, "ERPNEXT_API_SECRET"
        ):
            ERPNextConnector()

    def test_invalid_site_urls(self):
        invalid_urls = [
            "http://erp.example.com",
            "https://",
            "https://erp.example.com/api",
            "https://erp.example.com?test=1",
            "https://erp.example.com#fragment",
            "https://user:pass@erp.example.com"
        ]

        for url in invalid_urls:
            with self.subTest(url=url):
                os.environ["ERPNEXT_BASE_URL"] = url

                with self.assertRaisesRegex(
                    ERPNextConnectorError, "HTTPS"
                ):
                    ERPNextConnector()

        self.mock_get.assert_not_called()

    def test_unauthorized_endpoint(self):
        connector = ERPNextConnector()

        with self.assertRaisesRegex(
            ERPNextConnectorError, "not permitted"
        ):
            connector._get("/api/resource/User")

        self.mock_get.assert_not_called()

    def test_successful_authentication(self):
        self.set_response(
            200, {"message": "demo@example.com"}
        )

        result = ERPNextConnector().check_connection()

        self.assertEqual(result, {
            "connected": True,
            "user": "demo@example.com"
        })

    def test_secure_request_settings(self):
        self.set_response(
            200, {"message": "demo@example.com"}
        )

        ERPNextConnector().check_connection()

        self.mock_get.assert_called_once_with(
            "https://erp.example.com"
            "/api/method/frappe.auth.get_logged_user",
            headers={
                "Authorization":
                    "token dummy-test-key:dummy-test-secret",
                "Accept": "application/json"
            },
            params=None,
            timeout=(5, 30),
            verify=True,
            allow_redirects=False
        )

    def test_authentication_and_permission_errors(self):
        for status in (401, 403):
            with self.subTest(status=status):
                self.set_response(status, {})

                with self.assertRaisesRegex(
                    ERPNextConnectorError,
                    "authentication or permission denied"
                ):
                    ERPNextConnector().check_connection()

    def test_server_failure(self):
        self.set_response(500, {})

        with self.assertRaisesRegex(
            ERPNextConnectorError, "HTTP 500"
        ):
            ERPNextConnector().check_connection()

    def test_redirect_rejected(self):
        self.set_response(302, {})

        with self.assertRaisesRegex(
            ERPNextConnectorError, "HTTP 302"
        ):
            ERPNextConnector().check_connection()

    def test_invalid_authenticated_user(self):
        for user in ("Guest", "", None, 123):
            with self.subTest(user=user):
                self.set_response(
                    200, {"message": user}
                )

                with self.assertRaisesRegex(
                    ERPNextConnectorError,
                    "could not be verified"
                ):
                    ERPNextConnector().check_connection()

    def test_invalid_response_structure(self):
        self.set_response(200, [])

        with self.assertRaisesRegex(
            ERPNextConnectorError,
            "Invalid ERPNext response structure"
        ):
            ERPNextConnector().check_connection()

    def test_invalid_json(self):
        response = requests.Response()
        response.status_code = 200
        response._content = b"Invalid JSON response"
        response.encoding = "utf-8"

        self.mock_get.return_value = response

        with self.assertRaisesRegex(
            ERPNextConnectorError, "invalid JSON"
        ):
            ERPNextConnector().check_connection()

    def test_timeout(self):
        self.mock_get.side_effect = (
            requests.exceptions.Timeout()
        )

        with self.assertRaisesRegex(
            ERPNextConnectorError, "timed out"
        ):
            ERPNextConnector().check_connection()

    def test_connection_failure(self):
        self.mock_get.side_effect = (
            requests.exceptions.ConnectionError()
        )

        with self.assertRaisesRegex(
            ERPNextConnectorError, "connection failed"
        ):
            ERPNextConnector().check_connection()


if __name__ == "__main__":
    unittest.main()
