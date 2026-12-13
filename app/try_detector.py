from app import database, detector

history = database.get_price_history(1)   # sample PS5
print("PS5 history:", history)

tests = [
    ("Normal price", 18990, None, None, None),
    ("Small sale", 17500, None, True, None),
    ("Big sale", 9000, "Good Seller", True, "campaign"),
    ("Extreme price", 242, "Good Seller", True, "flash_sale"),
    ("Extreme but sold out", 242, "Good Seller", False, "flash_sale"),
]

for name, price, _, stock, promo in tests:
    result = detector.score_deal(
        current_price=price,
        reference_price=18990,
        history=history,
        seller_rating=4.8,
        in_stock=stock,
        promo_type=promo,
    )
    print(f"\n{name}: ฿{price}")
    print(f"  Score: {result['score']} ({result['label']})")
    print(f"  Discount: {result['discount_percent']}%")
    for flag in result["flags"]:
        print(f"  FLAG: {flag}")