"""Central privacy policy for external AI requests."""

from enum import Enum
from types import MappingProxyType


class PrivacyPolicyError(ValueError):
    """Raised when an external AI request violates privacy policy."""


class DataSource(str, Enum):
    DEMO = "demo"
    CSV = "csv"
    ERPNEXT = "erpnext"
    UNKNOWN = "unknown"


APPROVED_DEMO_QUESTIONS = MappingProxyType({
    "sales": "Analyze sales",
    "overview": "Analyze my business",
    "delivery": "Analyze pending deliveries",
    "customers": "Analyze customer performance",
    "health": "Assess business health",
    "recommendations": "Provide business recommendations",
})


_DEMO_ORDERS = (
    ("DEMO-0001", "Customer A", 12000, "Completed"),
    ("DEMO-0002", "Customer B", 25000, "To Deliver"),
    ("DEMO-0003", "Customer A", 15000, "Completed"),
    ("DEMO-0004", "Customer C", 10000, "To Deliver"),
)


def get_demo_orders():
    """Return fresh synthetic records independent of external files."""

    return [
        {
            "name": name,
            "customer": customer,
            "grand_total": amount,
            "status": status,
        }
        for name, customer, amount, status in _DEMO_ORDERS
    ]


def require_external_ai_permission(source):
    """Deny external AI access unless demo mode is explicit."""

    if source is not DataSource.DEMO:
        raise PrivacyPolicyError(
            "External AI is restricted to synthetic demonstration data."
        )


def get_approved_demo_question(question_id):
    """Resolve a fixed question without forwarding arbitrary user text."""

    if not isinstance(question_id, str):
        raise PrivacyPolicyError("Invalid demonstration question.")

    if question_id not in APPROVED_DEMO_QUESTIONS:
        raise PrivacyPolicyError(
            "External AI requires an approved demonstration question."
        )

    return APPROVED_DEMO_QUESTIONS[question_id]


def prepare_external_demo_request(source, question_id):
    """Build a safe request using only fixed synthetic inputs."""

    require_external_ai_permission(source)

    return (
        get_approved_demo_question(question_id),
        get_demo_orders(),
    )


def validate_external_prompt(prompt):
    """Allow only prompts reconstructed from trusted demo inputs."""

    from ai_engine import build_ai_prompt

    if type(prompt) is not dict:
        raise PrivacyPolicyError(
            "External AI request blocked by privacy policy."
        )

    if set(prompt) != {"instructions", "input"}:
        raise PrivacyPolicyError(
            "External AI request blocked by privacy policy."
        )

    if any(type(value) is not str for value in prompt.values()):
        raise PrivacyPolicyError(
            "External AI request blocked by privacy policy."
        )

    for question_id in APPROVED_DEMO_QUESTIONS:
        question, orders = prepare_external_demo_request(
            DataSource.DEMO, question_id
        )

        approved = build_ai_prompt(question, orders)

        if prompt == approved:
            return approved

    raise PrivacyPolicyError(
        "External AI request blocked by privacy policy."
    )
