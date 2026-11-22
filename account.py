from aiogram import F, types
from config import account_router
from base import get_user_by_user_id

@account_router.message(F.text.startswith("حساب کاربری من 🔗"))
async def show_user_info(message: types.Message):
    user = get_user_by_user_id(message.from_user.id)

    if not user:
        await message.answer("حساب کاربری شما پیدا نشد.")
        return

    if user[3] == 1:
        await message.answer("شما مدیر ربات هستید. 👨‍💻")
        return

    balance = f"{user[4]:,}"
  
    mess = f"""<b>Rocket</b>
📘 اطلاعات حساب شما:

💬 نام کاربری تلگرام: @{user[1] if user[1] else 'ندارد'}
📲 شناسه کاربری: {user[0]}
💲 اعتبار در دسترس: {balance} تومان

~~~~~~~~~~~~~~~~~~~~

(برای افزایش موجودی از طریق منوی کیف پول اقدام کنید 💵)
"""
    await message.answer(mess, parse_mode="HTML")