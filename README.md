# 📚 Jangjoo Book Shop Bot

**English** · [فارسی](README.fa.md)

A Telegram book store bot with a **shopping cart**, a **wallet**, and an **admin panel**. This is a personal project, built to show off Telegram bot development skills.

🤖 **Try the bot:** @Jangjoo_Book_bot

## ✨ Features

### For users

* Browse books by category and view details for each book
* Shopping cart: increase and decrease quantities (checked against stock) and remove items
* Promo codes at checkout: `WELCOME20` grants a 20% discount on the first order, single-use per user
* Recipient checkout flow (name, phone number, province, city, address, and 10-digit postal code) with validation and a final review step
* Order payment directly from the wallet: balance deduction, stock decrease, and cart clearing all happen in a **single database transaction**
* Wallet: select preset or custom top-up amounts, upload payment receipts, and await admin approval
* View account details, help, and customer support

### For admins

* Add books (title, author, description, price, inventory stock, existing or new category, cover photo, and final confirmation)
* Approve or reject wallet top-up payment receipts
* User statistics and registered user list
* Broadcast announcements to all users (text, photo, and video)

## 🛠 Tech stack

Python • aiogram 3 • SQLite • FSM • asyncio • python-dotenv

## 📁 Project structure

| File | Responsibility |
|-|-|
|`main.py`|Bot entry point and `/start` command handler|
|`config.py`|Configuration from `.env`, bot setup, and router registration|
|`database.py`|Creates SQLite tables (including orders and discount codes) and registers admin account|
|`base.py`|Database helper functions, keyboard builders, and atomic cart checkout|
|`products.py`|Categories and book catalog display|
|`shoppingcart.py`|Shopping cart management and order placement flow|
|`balance.py`|Wallet management and receipt approval|
|`manager.py`|Admin panel and adding new books|
|`account.py`|User profile and account information display|
|`help.py` and `support.py`|Help guides and support contacts|

## 🎁 Discount codes

Discount codes are stored in the `discount_codes` table, and successful orders are logged in `orders`. Code validation, discount application, wallet balance deduction, and order creation are executed in the same database transaction—preventing double spending even under concurrent requests. To add a new promo code:

```sql
INSERT INTO discount_codes (code, percent, first_order_only) VALUES ('SPRING10', 10, 0);
```

Setting `first_order_only` to `1` restricts the promo code exclusively to a user's first order.

## 💳 About payments

Order payments are drawn directly from the user's **in-app wallet**, while wallet top-ups are handled via **card-to-card transfer** subject to manual admin approval. While there is currently no direct online payment gateway integration, the codebase is modular and can easily be extended to support payment gateways like Zarinpal.

## 🚀 Running the bot

The project is developed with Python 3.11.

```bash
git clone https://github.com/JangjooProgrammer/jangjoo-book-shop-bot.git
cd jangjoo-book-shop-bot

python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example`, rename it to `.env`, then fill in your values:

```env
BOT_TOKEN=bot token from BotFather
ADMIN_ID=admin's numeric Telegram ID
ADMIN_USERNAME=admin username
PAYMENT_CARDS=card numbers, comma separated
CARD_OWNER=name on the card
SUPPORT_USERNAME=support username
SUPPORT_EMAIL=support email
```

```bash
python main.py
```

Database tables and the admin account are created automatically on the first run. After launching, use the admin account and click "اضافه کردن کتاب به فروشگاه" to add categories and books.

## 🔒 Security notes

* `.env`, the database file (`case.db`), and log files are never committed to git.
* Sensitive credentials (tokens, card numbers, and admin IDs) are strictly loaded from `.env`.

---
Built by [Hassan Kambakhsh](https://github.com/JangjooProgrammer) at [Jangjoo Labs](https://t.me/JangjooLabs) — one practical AI build every week, taught in Persian on [YouTube](https://www.youtube.com/@JangjooLabs).


