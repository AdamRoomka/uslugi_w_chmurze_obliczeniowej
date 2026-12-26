import uuid

STOCK = {"SKU-A": 5, "SKU-B": 2}


def request_id(value):
    if not isinstance(value, str):
        raise ValueError("requestId musi być UUID")
    try:
        normalized = str(uuid.UUID(value))
    except ValueError:
        raise ValueError("requestId musi być UUID") from None
    if value.lower() != normalized:
        raise ValueError("requestId musi być UUID w formacie z myślnikami")
    return normalized


def order(value):
    if not isinstance(value, dict):
        raise ValueError("payload musi być obiektem")
    sku, quantity = value.get("sku"), value.get("quantity")
    if not isinstance(sku, str) or not sku.strip():
        raise ValueError("sku musi być niepustym tekstem")
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("quantity musi być dodatnią liczbą całkowitą")
    return {"sku": sku, "quantity": quantity}


def decide(payload):
    stock = STOCK.get(payload["sku"])
    if stock is None:
        return {"decision": "REJECTED", "reason": "UNKNOWN_SKU"}
    if payload["quantity"] > stock:
        return {"decision": "REJECTED", "reason": "OUT_OF_STOCK"}
    return {"decision": "APPROVED", "reason": "IN_STOCK"}
