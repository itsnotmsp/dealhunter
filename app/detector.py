from statistics import median

# Score weights (total 100)
W_DISCOUNT = 25      # discount vs. advertised reference price
W_HISTORY = 30       # drop vs. the product's own price history
W_AVAILABILITY = 10
W_SELLER = 10
W_CAMPAIGN = 10
W_CONFIDENCE = 15

CAMPAIGN_POINTS = {"flash_sale": 10, "campaign": 8, "voucher": 6}


def discount_percent(reference_price, current_price):
    if not reference_price or reference_price <= 0:
        return 0.0
    return round((reference_price - current_price) / reference_price * 100, 1)


def label_for(score):
    if score >= 90:
        return "Extreme Deal"
    if score >= 75:
        return "Excellent Deal"
    if score >= 60:
        return "Good Deal"
    if score >= 40:
        return "Moderate Deal"
    return "Low Priority"


def score_deal(current_price, reference_price=None, history=None,
               seller_rating=None, in_stock=None, promo_type=None):
    """
    Returns a dict with score (0-100), label, discount, flags.
    Missing data gets a neutral score, never an invented value.
    """
    history = history or []
    flags = []

    # 1. Discount vs. reference price (capped at 90%)
    disc = discount_percent(reference_price, current_price)
    discount_pts = min(disc, 90) / 90 * W_DISCOUNT

    # 2. Drop vs. historical typical price (median)
    history_drop = 0.0
    if len(history) >= 3:
        typical = median(history)
        history_drop = max(0.0, (typical - current_price) / typical * 100)
        history_pts = min(history_drop, 90) / 90 * W_HISTORY
        if current_price < typical * 0.05:
            flags.append("price is under 5% of normal - verify it is real "
                         "(wrong variant, pricing error, or fake listing)")
    else:
        history_pts = W_HISTORY / 3
        flags.append("not enough price history")

    # 3. Availability
    if in_stock is True:
        avail_pts = W_AVAILABILITY
    elif in_stock is False:
        avail_pts = 0
        flags.append("out of stock")
    else:
        avail_pts = W_AVAILABILITY / 2

    # 4. Seller reliability (rating 0-5)
    if seller_rating is None:
        seller_pts = W_SELLER / 2
    else:
        seller_pts = max(0, min(seller_rating, 5)) / 5 * W_SELLER

    # 5. Campaign type
    campaign_pts = CAMPAIGN_POINTS.get(promo_type, 3)

    # 6. Data confidence
    confidence_pts = W_CONFIDENCE
    if len(history) < 3:
        confidence_pts -= 6
    if not reference_price:
        confidence_pts -= 4
    elif history and reference_price > max(history) * 1.5:
        confidence_pts -= 5
        flags.append("reference price is much higher than any recorded price")
    confidence_pts = max(0, confidence_pts)

    score = round(discount_pts + history_pts + avail_pts
                  + seller_pts + campaign_pts + confidence_pts)
    score = max(0, min(100, score))
    if in_stock is False:
        score = min(score, 59)

    return {
        "score": score,
        "label": label_for(score),
        "discount_percent": disc,
        "history_drop_percent": round(history_drop, 1),
        "flags": flags,
    }