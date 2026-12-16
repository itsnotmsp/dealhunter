import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "dealhunter.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    platform     TEXT NOT NULL,
    url          TEXT NOT NULL UNIQUE,
    category     TEXT,
    seller       TEXT,
    image_url    TEXT,
    created_at   TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS price_history (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id       INTEGER NOT NULL REFERENCES products(id),
    price            REAL NOT NULL,
    reference_price  REAL,
    recorded_at      TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS deals (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id        INTEGER NOT NULL REFERENCES products(id),
    previous_price    REAL,
    current_price     REAL NOT NULL,
    discount_percent  REAL,
    deal_score        INTEGER,
    promotion_type    TEXT,
    detected_at       TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS monitoring (
    product_id    INTEGER PRIMARY KEY REFERENCES products(id),
    status        TEXT DEFAULT 'active',
    last_checked  TEXT
);

CREATE TABLE IF NOT EXISTS notifications (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    deal_id   INTEGER NOT NULL REFERENCES deals(id),
    status    TEXT DEFAULT 'pending',
    sent_at   TEXT
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def add_product(name, platform, url, category=None, seller=None, image_url=None):
    """Add a product (or return the existing one with the same URL)."""
    conn = get_connection()
    conn.execute(
        "INSERT OR IGNORE INTO products (name, platform, url, category, seller, image_url) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (name, platform, url, category, seller, image_url),
    )
    row = conn.execute("SELECT id FROM products WHERE url = ?", (url,)).fetchone()
    conn.execute(
        "INSERT OR IGNORE INTO monitoring (product_id, status) VALUES (?, 'active')",
        (row["id"],),
    )
    conn.commit()
    conn.close()
    return row["id"]


def add_price(product_id, price, reference_price=None):
    conn = get_connection()
    conn.execute(
        "INSERT INTO price_history (product_id, price, reference_price) VALUES (?, ?, ?)",
        (product_id, price, reference_price),
    )
    conn.commit()
    conn.close()


def get_products_with_stats():
    """Each product with its latest, lowest, average and highest recorded price."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT p.id, p.name, p.platform, p.category,
               (SELECT price FROM price_history
                 WHERE product_id = p.id ORDER BY id DESC LIMIT 1) AS latest_price,
               MIN(h.price) AS lowest_price,
               ROUND(AVG(h.price), 2) AS average_price,
               MAX(h.price) AS highest_price,
               COUNT(h.id) AS price_records
        FROM products p
        LEFT JOIN price_history h ON h.product_id = p.id
        GROUP BY p.id
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
   

def get_price_history(product_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT price FROM price_history WHERE product_id = ? ORDER BY id",
        (product_id,),
    ).fetchall()
    conn.close()
    return [r["price"] for r in rows]
def add_deal(product_id, previous_price, current_price,
             discount_percent, deal_score, promo_type):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO deals (product_id, previous_price, current_price, "
        "discount_percent, deal_score, promotion_type) VALUES (?, ?, ?, ?, ?, ?)",
        (product_id, previous_price, current_price,
         discount_percent, deal_score, promo_type),
    )
    conn.commit()
    deal_id = cur.lastrowid
    conn.close()
    return deal_id


def recent_deal_exists(product_id, current_price):
    """True if the same product+price was already saved as a deal in the last 24h."""
    conn = get_connection()
    row = conn.execute(
        "SELECT 1 FROM deals WHERE product_id = ? AND current_price = ? "
        "AND detected_at > datetime('now', '-1 day')",
        (product_id, current_price),
    ).fetchone()
    conn.close()
    return row is not None
def get_product(product_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def add_notification(deal_id, status):
    conn = get_connection()
    conn.execute(
        "INSERT INTO notifications (deal_id, status, sent_at) "
        "VALUES (?, ?, CASE WHEN ? = 'sent' THEN CURRENT_TIMESTAMP END)",
        (deal_id, status, status),
    )
    conn.commit()
    conn.close()