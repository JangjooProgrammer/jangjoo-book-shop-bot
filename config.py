import os

from dotenv import load_dotenv
from aiogram import Bot, Router, Dispatcher

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "")
PAYMENT_CARDS = [c.strip() for c in os.getenv("PAYMENT_CARDS", "").split(",") if c.strip()]
CARD_OWNER = os.getenv("CARD_OWNER", "")
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "")
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Create a .env file (see .env.example).")

main_bot = Bot(BOT_TOKEN)

dp = Dispatcher()

main_router = Router(name= "main_router")
account_router = Router(name= "account_router")
help_router = Router(name= "help_router")
support_router = Router(name= "support_router")
manager_router = Router(name= "manager_router")
balance_router = Router(name= "balance_router")
products_router = Router(name= "products_router")
shopping_cart = Router(name= "shopping_cart")

dp.include_router(main_router)
dp.include_router(account_router)
dp.include_router(help_router)
dp.include_router(support_router)
dp.include_router(manager_router)
dp.include_router(balance_router)
dp.include_router(products_router)
dp.include_router(shopping_cart)