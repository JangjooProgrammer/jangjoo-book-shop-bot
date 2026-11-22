from aiogram import types, filters
from config import dp, main_bot, main_router
from base import (
    manager_menu,
    user_menu,
    get_user_by_user_id,
    insertinto_accounts,
    create_book_tables
)
import logging
import asyncio, database, manager, balance, support, help, account, products, shoppingcart

logging.basicConfig(filename='main.log',level=logging. INFO, filemode='a',
format= '%(asctime)s - %(name)s - %(levelname)s - %(message)s')

@main_router.message(filters.CommandStart())
async def start_with_login(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    user = get_user_by_user_id(user_id)
    if user is None:
        insertinto_accounts((
            user_id,
            username,
            first_name,
            0,
            0
        ))

        user = get_user_by_user_id(user_id)
    if user[3] == 1:
        await message.reply(
            text="به پنل مدیریت ربات فروشگاه کتاب جنگجو خوش آمدید. شما ادمین هستید.",
            reply_markup=manager_menu()
        )
    else:
        name = (
            f'<a href="tg://user?id={user_id}">'
            f'{first_name or "کاربر عزیز"}'
            f'</a>'
        )

        text = f"""سلام {name} 👋
به «کتاب جنگجو» خوش آمدید 📚
کتاب‌هایی برای یادگیری، رشد و ساختن آینده‌ای بهتر.
🎁 اولین سفارش با کد WELCOME20، ۲۰٪ تخفیف دارد.
از دکمه‌های زیر شروع کنید 👇"""
        await message.reply(
            text=text,
            reply_markup=user_menu(),
            parse_mode="HTML"
        )

async def main():
    create_book_tables()
    await dp.start_polling(main_bot)

if __name__ == "__main__":
    asyncio.run(main())
