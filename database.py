import sqlite3
from base import insertinto_accounts
from config import ADMIN_ID, ADMIN_USERNAME


conn = sqlite3.connect("case.db")
cu = conn.cursor()

cu.execute ("""
    CREATE TABLE IF NOT EXISTS accounts(
        id INTEGER PRIMARY KEY,
        username VARCHAR(55),
        first_name VARCHAR(55),
        admin INTEGER,
        balance INTEGER DEFAULT 0
    )
""")

cu.execute("""
    CREATE TABLE IF NOT EXISTS factors(
        id TEXT PRIMARY KEY,
        username VARCHAR(55),
        price INTEGER,
        time TEXT,
        service TEXT,
        baseinfo TEXT,
        status TEXT
    )
""")


cu.execute ("""
            CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    is_active INTEGER DEFAULT 1
    )
""")

cu.execute("""
           CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    description TEXT,
    price INTEGER NOT NULL CHECK (price >= 0),
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    category_id INTEGER NOT NULL,
    cover_file_id TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    is_active INTEGER DEFAULT 1,

    FOREIGN KEY (category_id)
        REFERENCES categories(id)
        ON DELETE RESTRICT
    )
""")

cu.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES accounts(id)
        )
    """)

cu.execute("""
        CREATE TABLE IF NOT EXISTS cart_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cart_id INTEGER NOT NULL,
            book_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0),
            FOREIGN KEY (cart_id) REFERENCES cart(id)
                ON DELETE CASCADE,
            FOREIGN KEY (book_id) REFERENCES books(id)
                ON DELETE CASCADE,
            UNIQUE(cart_id, book_id)
        )
""")

cu.execute("""
        CREATE TABLE IF NOT EXISTS customer_info (
            user_id INTEGER PRIMARY KEY,
            receiver TEXT NOT NULL,
            phone TEXT NOT NULL,
            province TEXT NOT NULL,
            city TEXT NOT NULL,
            address TEXT NOT NULL,
            postal TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES accounts(id)
        )
""")

cu.execute("""
        CREATE TABLE IF NOT EXISTS discount_codes (
            code TEXT PRIMARY KEY,
            percent INTEGER NOT NULL CHECK (percent BETWEEN 1 AND 100),
            first_order_only INTEGER NOT NULL DEFAULT 0,
            is_active INTEGER NOT NULL DEFAULT 1
        )
""")

cu.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subtotal INTEGER NOT NULL,
            discount_code TEXT,
            discount_amount INTEGER NOT NULL DEFAULT 0,
            total INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES accounts(id)
        )
""")

# A discount code can be used only once per user (also enforced by the database)
cu.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_orders_user_code
        ON orders (user_id, discount_code)
        WHERE discount_code IS NOT NULL
""")

# Default welcome code: 20% off, first order only
cu.execute("INSERT OR IGNORE INTO discount_codes (code, percent, first_order_only) VALUES ('WELCOME20', 20, 1)")

conn.commit()
conn.close()

insertinto_accounts((ADMIN_ID, ADMIN_USERNAME, "Admin", 1, 0))