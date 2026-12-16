from app import config, telegram_bot

if not config.TELEGRAM_CHAT_ID:
    chat_id = telegram_bot.find_chat_id()
    print("Your chat ID is:", chat_id)
    print("Add this line to .env, then run this script again:")
    print(f"TELEGRAM_CHAT_ID={chat_id}")
else:
    telegram_bot.send_deal_alert(
        name="TEST - PlayStation 5 Slim (sample, not a real listing)",
        platform="Shopee Thailand",
        current_price=242,
        reference_price=18990,
        discount=98.7,
        score=96,
        label="Extreme Deal",
        url="https://example.com",
        seller="Example Store",
        flags=["TEST MESSAGE - verify real deals before buying"],
    )
    print("Alert sent. Check Telegram.")