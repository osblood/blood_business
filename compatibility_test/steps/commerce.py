def steps(c):
    c("commerce_ping")
    p = c("commerce_product_save", data={"sku": " basic ", "name": "Basic", "price": ["eur", 12500000], "kind": "service", "status": "active", "provider": "manual"})
    c("commerce_product_save", data={"sku": "BASIC", "name": "Again", "price": ["eur", 1], "kind": "service", "status": "active"})
    c("commerce_product_save", data={"sku": "  ", "name": "None", "price": ["eur", 1], "kind": "service", "status": "active"})
    if p:
        c("commerce_product_save", data={**p, "name": "Basic plan"})
    c("commerce_product_set", data={"sku": "x", "name": "X", "price": ["eur", 1], "kind": "service", "status": "active"})
    c("commerce_product_list_full")
    for s in ("basic", "BASIC", "", "none"):
        c("product_quote", sku=s)
    c("commerce_sales")


def demo(c):
    for p in c("commerce_product_list_full"):
        c("product_quote", sku=p["sku"])
    c("commerce_sales")
