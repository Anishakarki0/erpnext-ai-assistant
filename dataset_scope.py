class DatasetScopeError(ValueError):
    pass


def validate_dataset_scope(orders):
    if not orders:
        return {
            "company": None,
            "currency": None,
            "scope_verified": False,
        }

    has_scope = any(
        "company" in order or "currency" in order
        for order in orders
    )

    if not has_scope:
        return {
            "company": None,
            "currency": None,
            "scope_verified": False,
        }

    companies = set()
    currencies = set()

    for order in orders:
        company = order.get("company")
        currency = order.get("currency")

        if not isinstance(company, str) or not company.strip():
            raise DatasetScopeError(
                "Every scoped order must have a valid company."
            )

        if not isinstance(currency, str):
            raise DatasetScopeError(
                "Every scoped order must have a valid currency."
            )

        currency = currency.strip().upper()

        if (
            len(currency) != 3
            or not currency.isascii()
            or not currency.isalpha()
        ):
            raise DatasetScopeError(
                "Invalid currency code."
            )

        companies.add(company.strip())
        currencies.add(currency)

    if len(companies) != 1:
        raise DatasetScopeError(
            "Orders from different companies cannot be combined."
        )

    if len(currencies) != 1:
        raise DatasetScopeError(
            "Orders with different currencies cannot be combined."
        )

    return {
        "company": next(iter(companies)),
        "currency": next(iter(currencies)),
        "scope_verified": True,
    }
