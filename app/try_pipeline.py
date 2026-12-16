from app import pipeline

for attempt in (1, 2):
    result, deal_id = pipeline.process_price(
        product_id=1, price=250, reference_price=18990,
        seller_rating=4.8, in_stock=True, promo_type="flash_sale",
    )
    print(f"Attempt {attempt}: score={result['score']}, deal_id={deal_id}")