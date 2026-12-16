from app import config, database, detector, telegram_bot

AVAILABILITY_TEXT = {True: "In stock", False: "Out of stock"}


def process_price(product_id, price, reference_price=None, seller_rating=None,
                  in_stock=None, promo_type=None):
    """Score a newly seen price, store it, save a deal, and send an alert."""
    history = database.get_price_history(product_id)  # history BEFORE this price
    previous_price = history[-1] if history else None

    result = detector.score_deal(
        current_price=price,
        reference_price=reference_price,
        history=history,
        seller_rating=seller_rating,
        in_stock=in_stock,
        promo_type=promo_type,
    )

    database.add_price(product_id, price, reference_price)

    deal_id = None
    if (result["score"] >= config.MIN_DEAL_SCORE
            and not database.recent_deal_exists(product_id, price)):
        deal_id = database.add_deal(
            product_id, previous_price, price,
            result["discount_percent"], result["score"], promo_type,
        )

        if result["score"] >= config.MIN_ALERT_SCORE:
            product = database.get_product(product_id)
            try:
                telegram_bot.send_deal_alert(
                    name=product["name"],
                    platform=product["platform"],
                    current_price=price,
                    reference_price=reference_price,
                    discount=result["discount_percent"],
                    score=result["score"],
                    label=result["label"],
                    url=product["url"],
                    seller=product["seller"],
                    promo_type=promo_type,
                    availability=AVAILABILITY_TEXT.get(in_stock),
                    flags=result["flags"],
                )
                database.add_notification(deal_id, "sent")
            except Exception as error:
                print(f"Telegram alert failed: {error}")
                database.add_notification(deal_id, "failed")

    return result, deal_id