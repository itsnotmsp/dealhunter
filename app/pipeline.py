from app import config, database, detector


def process_price(product_id, price, reference_price=None, seller_rating=None,
                  in_stock=None, promo_type=None):
    """Score a newly seen price, store it, and save a deal if it qualifies."""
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
    return result, deal_id