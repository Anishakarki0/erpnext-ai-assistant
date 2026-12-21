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


    def get_sales_orders(
        self, company, currency, from_date, to_date,
        page_size=100
    ):
        """Retrieve validated, submitted Sales Orders."""
        import json
        import math
        from datetime import date

        if not isinstance(company, str) or not company.strip():
            raise ERPNextConnectorError("Company is required.")

        if (
            not isinstance(currency, str)
            or len(currency) != 3
            or not currency.isascii()
            or not currency.isalpha()
        ):
            raise ERPNextConnectorError("Invalid currency code.")

        company = company.strip()
        currency = currency.upper()

        try:
            start = date.fromisoformat(from_date)
            end = date.fromisoformat(to_date)
        except (ValueError, TypeError):
            raise ERPNextConnectorError(
                "Dates must use YYYY-MM-DD format."
            ) from None

        if (
            start.isoformat() != from_date
            or end.isoformat() != to_date
        ):
            raise ERPNextConnectorError(
                "Dates must use YYYY-MM-DD format."
            )

        if start > end:
            raise ERPNextConnectorError("Invalid date range.")

        if type(page_size) is not int or not 1 <= page_size <= 500:
            raise ERPNextConnectorError("Invalid page size.")

        fields = [
            "name", "customer", "grand_total", "status",
            "company", "currency", "transaction_date",
            "docstatus"
        ]

        filters = [
            ["company", "=", company],
            ["currency", "=", currency],
            ["docstatus", "=", 1],
            ["transaction_date", ">=", start.isoformat()],
            ["transaction_date", "<=", end.isoformat()]
        ]

        orders = []
        seen = set()

        for page in range(100):
            payload = self._get(
                "/api/resource/Sales Order",
                params={
                    "fields": json.dumps(fields),
                    "filters": json.dumps(filters),
                    "order_by": "name asc",
                    "limit_start": page * page_size,
                    "limit_page_length": page_size
                }
            )

            rows = payload.get("data")

            if not isinstance(rows, list) or len(rows) > page_size:
                raise ERPNextConnectorError(
                    "Invalid Sales Order response."
                )

            for row in rows:
                if not isinstance(row, dict):
                    raise ERPNextConnectorError(
                        "Invalid Sales Order record."
                    )

                for field in (
                    "name", "customer", "status",
                    "transaction_date"
                ):
                    value = row.get(field)

                    if not isinstance(value, str) or not value.strip():
                        raise ERPNextConnectorError(
                            "Missing or invalid Sales Order field."
                        )

                if (
                    row.get("company") != company
                    or row.get("currency") != currency
                    or type(row.get("docstatus")) is not int
                    or row["docstatus"] != 1
                    or row["status"].strip().lower()
                    in ("draft", "cancelled", "canceled")
                ):
                    raise ERPNextConnectorError(
                        "Sales Order outside requested scope."
                    )

                try:
                    order_date = date.fromisoformat(
                        row["transaction_date"]
                    )
                except (ValueError, TypeError):
                    raise ERPNextConnectorError(
                        "Invalid Sales Order date."
                    ) from None

                if not start <= order_date <= end:
                    raise ERPNextConnectorError(
                        "Sales Order outside requested date range."
                    )

                try:
                    raw_amount = row.get("grand_total")

                    if isinstance(raw_amount, bool):
                        raise ValueError

                    amount = float(raw_amount)

                except (ValueError, TypeError, OverflowError):
                    raise ERPNextConnectorError(
                        "Invalid Sales Order amount."
                    ) from None

                if not math.isfinite(amount) or amount < 0:
                    raise ERPNextConnectorError(
                        "Invalid Sales Order amount."
                    )

                name = row["name"]

                if name in seen:
                    raise ERPNextConnectorError(
                        "Duplicate Sales Order detected."
                    )

                seen.add(name)

                orders.append({
                    "name": name,
                    "customer": row["customer"],
                    "grand_total": amount,
                    "status": row["status"],
                    "company": company,
                    "currency": currency,
                    "transaction_date": order_date.isoformat()
                })

            if len(rows) < page_size:
                return orders

        raise ERPNextConnectorError(
            "Sales Order pagination limit reached."
        )
