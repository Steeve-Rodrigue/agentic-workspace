from mcp.server.fastmcp import FastMCP

mcp = FastMCP("shop")

ORDERS = {"A100": "shipped", "A101": "being prepared"}
PRICES = {"keyboard": 49, "mouse": 19}


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Get the status of an order from its id, for example A100."""
    return ORDERS.get(order_id, f"No order with id {order_id}")


@mcp.tool()
def get_price(product: str) -> str:
    """Get the price of a product in euros."""
    price = PRICES.get(product.lower())
    return f"{price} euros" if price is not None else f"Unknown product: {product}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
