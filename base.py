from aiogram import types

def manager_menu():
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="اضافه کردن کتاب به فروشگاه")],
            [types.KeyboardButton(text="آمار ربات 📊"), types.KeyboardButton(text="ارسال پیام همگانی 📢")],
            [types.KeyboardButton(text="لیست کاربران 👥"), types.KeyboardButton(text="فاکتور های کاربران 📄")]
        ],
        resize_keyboard=True
    )
    return keyboard


def user_menu():
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="پشتیبانی 📞"), types.KeyboardButton(text="خرید کتاب")],
            [types.KeyboardButton(text="سبد خرید"), types.KeyboardButton(text="حساب کاربری من 🔗")],
            [types.KeyboardButton(text="آموزش استفاده از ربات"), types.KeyboardButton(text="کیف پول 💵")],
        ],
        resize_keyboard=True
    )
    return keyboard

def get_user_by_user_id(user_id: int):
    import sqlite3

    conn = sqlite3.connect("case.db")
    cu = conn.cursor()

    cu.execute(
        "SELECT * FROM accounts WHERE id = ?",
        (user_id,)
    )

    result = cu.fetchone()

    conn.close()
    return result


def inline_url_maker(list1, list2):
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=name, url=callback)]
        for name, callback in zip(list1, list2)
    ])
    return keyboard

def inline_query_maker(list1, list2):
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=name, callback_data=callback)]
        for name, callback in zip(list1, list2)
    ])
    return keyboard

def insertinto_accounts(data: tuple):
    import sqlite3

    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("""
        INSERT OR IGNORE INTO accounts
        (id, username, first_name, admin, balance)
        VALUES (?, ?, ?, ?, ?)
    """, data)

    db.commit()
    db.close()
    
def get_all_users():
    import sqlite3

    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("SELECT * FROM accounts")
    result = cu.fetchall()

    db.close()
    return result


def get_user_count():
    import sqlite3

    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("SELECT COUNT(*) FROM accounts")
    result = cu.fetchone()[0]

    db.close()
    return result


def insert_factor(data: tuple):
    import sqlite3

    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute(
        "INSERT INTO factors (id, username, price, time, service, baseinfo, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
        data
    )

    db.commit()
    db.close()

def get_all_factors():
    import sqlite3

    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("SELECT * FROM factors")
    result = cu.fetchall()

    db.close()
    return result

def get_factor_by_id(id: int):
    import sqlite3

    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("SELECT * FROM factors WHERE id = ?", (id,))
    result = cu.fetchone()

    db.close()
    return result


import sqlite3


def create_book_tables():
    db = sqlite3.connect("case.db")
    db.execute("PRAGMA foreign_keys = ON")

    cu = db.cursor()

    cu.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE,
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
            cover_file_id TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1,

            FOREIGN KEY (category_id)
                REFERENCES categories(id)
                ON DELETE RESTRICT
        )
    """)

    db.commit()
    db.close()


def add_category(name: str):
    db = sqlite3.connect("case.db")
    cu = db.cursor()

    try:
        cu.execute(
            "INSERT INTO categories (name) VALUES (?)",
            (name.strip(),)
        )
        db.commit()
        return cu.lastrowid

    except sqlite3.IntegrityError:
        return None

    finally:
        db.close()


def get_all_categories():
    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("""
        SELECT id, name
        FROM categories
        WHERE is_active = 1
        ORDER BY name
    """)

    result = cu.fetchall()
    db.close()

    return result


def insert_book(data: tuple):
    db = sqlite3.connect("case.db")
    db.execute("PRAGMA foreign_keys = ON")

    cu = db.cursor()

    cu.execute("""
        INSERT INTO books (
            title,
            author,
            description,
            price,
            stock,
            category_id,
            cover_file_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data)

    db.commit()

    book_id = cu.lastrowid

    db.close()

    return book_id


def get_all_books():
    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("""
        SELECT
            books.id,
            books.title,
            books.author,
            books.description,
            books.price,
            books.stock,
            categories.name,
            books.cover_file_id,
            books.is_active
        FROM books
        JOIN categories
        ON books.category_id = categories.id
        ORDER BY books.id DESC
    """)

    result = cu.fetchall()
    db.close()

    return result


def get_book_by_id(book_id: int):
    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute("""
        SELECT *
        FROM books
        WHERE id = ?
    """, (book_id,))

    result = cu.fetchone()
    db.close()

    return result

def update_user_balance(user_id: int, new_balance: int):
    import sqlite3

    conn = sqlite3.connect("case.db")
    cu = conn.cursor()

    cu.execute(
        "UPDATE accounts SET balance = ? WHERE id = ?",
        (new_balance, user_id)
    )

    conn.commit()
    conn.close()


def get_balance_by_user_id(user_id: int) -> int:
    import sqlite3

    db = sqlite3.connect("case.db")
    cu = db.cursor()

    cu.execute(
        "SELECT balance FROM accounts WHERE id = ?",
        (user_id,)
    )

    result = cu.fetchone()

    db.close()
    return result[0] if result else 0


def separate_by_commas(number_str: str) -> str:
    if not number_str.isdigit():
        if number_str.startswith("-"):
            number_str = number_str.split("-")[1]
            return "-" + "{:,}".format(int(number_str))

    return "{:,}".format(int(number_str))

def get_admin_id():
    import sqlite3
    conn = sqlite3.connect("case.db")
    cu = conn.cursor()
    cu.execute("SELECT id FROM accounts WHERE admin = 1")
    result = cu.fetchone()

    conn.close()
    return result

def add_to_cart(user_id: int, book_id: int, quantity: int):
    import sqlite3
    db = sqlite3.connect("case.db")
    db.execute("PRAGMA foreign_keys = ON")
    cu = db.cursor()
    try:
        cu.execute("""
            SELECT stock, is_active
            FROM books
            WHERE id = ?
        """, (book_id,))

        book = cu.fetchone()

        if not book or book[1] != 1:
            return "not_found"
        if quantity <= 0 or quantity > book[0]:
            return "stock_error"

        cu.execute("""
            INSERT OR IGNORE INTO cart (user_id)
            VALUES (?)
        """, (user_id,))

        cu.execute(
            "SELECT id FROM cart WHERE user_id = ?",
            (user_id,)
        )
        cart_id = cu.fetchone()[0]

        cu.execute("""
            SELECT quantity
            FROM cart_items
            WHERE cart_id = ? AND book_id = ?
        """, (cart_id, book_id))
        existing = cu.fetchone()
        new_quantity = quantity

        if existing:
            new_quantity += existing[0]

        if new_quantity > book[0]:
            return "stock_error"

        cu.execute("""
            INSERT INTO cart_items (cart_id, book_id, quantity)
            VALUES (?, ?, ?)
            ON CONFLICT(cart_id, book_id)
            DO UPDATE SET quantity = excluded.quantity
        """, (cart_id, book_id, new_quantity))

        db.commit()
        return "success"

    finally:
        db.close()


def get_cart_items(user_id: int):
    db = sqlite3.connect("case.db")
    cu = db.cursor()
    cu.execute("""
        SELECT books.id, books.title, books.price, books.stock, cart_items.quantity
        FROM cart
        JOIN cart_items ON cart.id = cart_items.cart_id
        JOIN books ON books.id = cart_items.book_id
        WHERE cart.user_id = ? AND books.is_active = 1
        ORDER BY cart_items.id DESC
    """, (user_id,))
    result = cu.fetchall()
    db.close()
    return result


def update_cart_quantity(user_id: int, book_id: int, quantity: int):
    db = sqlite3.connect("case.db")
    cu = db.cursor()
    try:
        cu.execute("""
            SELECT books.stock, books.is_active
            FROM cart
            JOIN cart_items ON cart.id = cart_items.cart_id
            JOIN books ON books.id = cart_items.book_id
            WHERE cart.user_id = ? AND books.id = ?
        """, (user_id, book_id))
        book = cu.fetchone()
        if not book or book[1] != 1:
            return "not_found"
        if quantity <= 0:
            return "invalid_quantity"
        if quantity > book[0]:
            return "stock_error"
        cu.execute("""
            UPDATE cart_items SET quantity = ?
            WHERE book_id = ?
            AND cart_id = (SELECT id FROM cart WHERE user_id = ?)
        """, (quantity, book_id, user_id))
        db.commit()
        return "success" if cu.rowcount else "not_found"
    finally:
        db.close()


def remove_from_cart(user_id: int, book_id: int):
    db = sqlite3.connect("case.db")
    cu = db.cursor()
    cu.execute("""
        DELETE FROM cart_items
        WHERE book_id = ?
        AND cart_id = (SELECT id FROM cart WHERE user_id = ?)
    """, (book_id, user_id))
    db.commit()
    deleted = cu.rowcount
    db.close()
    return deleted > 0


def save_customer_info(user_id, receiver, phone, province, city, address, postal):
    db = sqlite3.connect("case.db")
    cu = db.cursor()
    cu.execute("""
        INSERT INTO customer_info (user_id, receiver, phone, province, city, address, postal)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
        receiver=excluded.receiver,
        phone=excluded.phone,
        province=excluded.province,
        city=excluded.city,
        address=excluded.address,
        postal=excluded.postal
    """, (user_id, receiver, phone, province, city, address, postal))
    db.commit()
    db.close()

def get_customer_info(user_id):
    db = sqlite3.connect("case.db")
    cu = db.cursor()
    cu.execute("SELECT receiver, phone, province, city, address, postal FROM customer_info WHERE user_id = ?", (user_id,))
    result = cu.fetchone()
    db.close()
    return result


def _discount_status(cu, user_id: int, code: str):
    """Check a discount code for a user. Returns (status, percent).

    status is "ok", "not_found", "used" or "not_first_order".
    """
    code = (code or "").strip().upper()
    cu.execute(
        "SELECT percent, first_order_only FROM discount_codes WHERE code = ? AND is_active = 1",
        (code,)
    )
    row = cu.fetchone()
    if not row:
        return "not_found", 0
    percent, first_order_only = row

    cu.execute("SELECT 1 FROM orders WHERE user_id = ? AND discount_code = ? LIMIT 1", (user_id, code))
    if cu.fetchone():
        return "used", 0

    if first_order_only:
        cu.execute("SELECT 1 FROM orders WHERE user_id = ? LIMIT 1", (user_id,))
        if cu.fetchone():
            return "not_first_order", 0

    return "ok", percent


def check_discount_code(user_id: int, code: str):
    db = sqlite3.connect("case.db")
    try:
        return _discount_status(db.cursor(), user_id, code)
    finally:
        db.close()


def complete_checkout(user_id: int, discount_code: str = None):
    """Pay for the user's cart from the wallet in one atomic transaction.

    Checks stock, discount code and balance, deducts the stock and the balance,
    saves the order and empties the cart.
    Returns (status, payable_total, discount_amount) where status is one of
    "success", "empty", "stock_error", "invalid_discount" or "low_balance".
    """
    db = sqlite3.connect("case.db")
    cu = db.cursor()
    try:
        cu.execute("BEGIN IMMEDIATE")

        cu.execute("""
            SELECT books.id, books.price, books.stock, cart_items.quantity, cart.id
            FROM cart
            JOIN cart_items ON cart.id = cart_items.cart_id
            JOIN books ON books.id = cart_items.book_id
            WHERE cart.user_id = ? AND books.is_active = 1
        """, (user_id,))
        items = cu.fetchall()

        if not items:
            db.rollback()
            return "empty", 0, 0

        for _, _, stock, quantity, _ in items:
            if quantity > stock:
                db.rollback()
                return "stock_error", 0, 0

        subtotal = sum(price * quantity for _, price, _, quantity, _ in items)

        code = None
        discount = 0
        if discount_code:
            code = discount_code.strip().upper()
            status, percent = _discount_status(cu, user_id, code)
            if status != "ok":
                db.rollback()
                return "invalid_discount", 0, 0
            discount = subtotal * percent // 100

        total = subtotal - discount

        cu.execute("SELECT balance FROM accounts WHERE id = ?", (user_id,))
        row = cu.fetchone()
        balance = int(row[0]) if row else 0
        if balance < total:
            db.rollback()
            return "low_balance", total, discount

        for book_id, _, _, quantity, _ in items:
            cu.execute(
                "UPDATE books SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (quantity, book_id, quantity)
            )
            if cu.rowcount != 1:
                db.rollback()
                return "stock_error", 0, 0

        cu.execute("UPDATE accounts SET balance = ? WHERE id = ?", (balance - total, user_id))
        cu.execute(
            "INSERT INTO orders (user_id, subtotal, discount_code, discount_amount, total) VALUES (?, ?, ?, ?, ?)",
            (user_id, subtotal, code, discount, total)
        )
        cu.execute("DELETE FROM cart_items WHERE cart_id = ?", (items[0][4],))

        db.commit()
        return "success", total, discount
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
