import json
import os

from ai_engine import build_ai_prompt


class AIProviderError(Exception):
    pass


class MockProvider:
    def generate(self, prompt):
        context = json.loads(prompt["input"])
        metrics = context["business_metrics"]
        sales = metrics["sales"]
        health = metrics["business_health"]

        if sales["total_orders"] == 0:
            return (
                "[MOCK RESPONSE]\n"
                "No business data is available for analysis."
            )

        return (
            "[MOCK RESPONSE - NOT AI GENERATED]\n"
            f"Total orders: {sales['total_orders']}\n"
            f"Total order value: {sales['total_order_value']:,.2f}\n"
            f"Pending deliveries: {sales['pending_orders']}\n"
            f"Pending delivery rate: "
            f"{health['pending_delivery_rate']}%\n"
            f"Delivery attention level: "
            f"{health['delivery_attention_level']}"
        )


def get_provider():
    provider = os.getenv("AI_PROVIDER", "mock").strip().lower()

    if provider == "mock":
        return MockProvider()

    raise AIProviderError(
        f"AI provider '{provider}' is not configured."
    )


def ask_business_question(question, orders):
    prompt = build_ai_prompt(question, orders)
    provider = get_provider()

    return provider.generate(prompt)
