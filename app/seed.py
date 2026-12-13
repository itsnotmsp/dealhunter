from app import database

SAMPLES = [
    ("SAMPLE PlayStation 5 Slim", "shopee", "https://example.com/ps5", "Gaming",
     [18990, 18500, 18990, 17900, 18990]),
    ("SAMPLE Gaming Laptop", "lazada", "https://example.com/laptop", "Computers and laptops",
     [30000, 29500, 30000, 28900, 30000]),
    ("SAMPLE Wireless Mouse", "shopee", "https://example.com/mouse", "Accessories",
     [350, 340, 359, 330, 349]),
]

database.init_db()
for name, platform, url, category, prices in SAMPLES:
    pid = database.add_product(name, platform, url, category, seller="Sample Store")
    for p in prices:
        database.add_price(pid, p, reference_price=max(prices))

print("Sample data added.")