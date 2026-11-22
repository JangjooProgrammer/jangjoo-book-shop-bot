from aiogram import Router, F, types, Bot
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from config import manager_router, main_bot
from base import (
    get_all_factors,
    get_all_users,
    get_user_count,
    inline_url_maker,
    inline_query_maker,
    get_user_by_user_id,
    insert_book,
    get_all_categories,
    add_category
)
import sqlite3
import asyncio
import logging
import os
import datetime
import config
        
class BroadcastState(StatesGroup):
    waiting_for_message = State()


def is_admin(user_id: int) -> bool:
    user = get_user_by_user_id(user_id)
    return bool(user) and user[3] == 1

    
class AddBookState(StatesGroup):
    waiting_for_title = State()
    waiting_for_author = State()
    waiting_for_description = State()
    waiting_for_price = State()
    waiting_for_stock = State()
    waiting_for_category = State()
    waiting_for_new_category = State()
    waiting_for_cover = State()
    waiting_for_confirmation = State()

@manager_router.message(F.text.startswith("ارسال پیام همگانی"))
async def ask_broadcast_message(message: types.Message, state: FSMContext):
    if is_admin(message.from_user.id):
        await message.answer("✍️ لطفاً متن/عکس/ویدیو پیام خود را ارسال کنید.")
        await state.set_state(BroadcastState.waiting_for_message)

@manager_router.message(BroadcastState.waiting_for_message)
async def send_broadcast(message: types.Message, state: FSMContext, bot):
    await message.reply("پیام شما در صف ارسال قرار گرفت...")
    users = get_all_users()
    success, failed = 0, 0

    for user in users:
        user_id = user[0]
        try:
            if message.text:
                await main_bot.send_message(chat_id=user_id, text=message.text)
            elif message.photo:
                await main_bot.send_photo(chat_id=user_id, photo=message.photo[-1].file_id, caption=message.caption)
            elif message.video:
                await main_bot.send_video(chat_id=user_id, video=message.video.file_id, caption=message.caption)
            success += 1
            await asyncio.sleep(0.05)
        except Exception as e:
            logging.warning("Broadcast to %s failed: %s", user_id, e)
            failed += 1
            continue

    await message.answer(f"✅ پیام همگانی ارسال شد.\n\nموفق: {success} ||| ناموفق: {failed}")
    await state.clear()

@manager_router.message(F.text.startswith("آمار ربات"))
async def send_stats(message: types.Message):
    if is_admin(message.from_user.id):
        users = get_user_count()

        text = f"👥 تعداد کل کاربران: {users}\n\n"

        await message.answer(text)

@manager_router.message(F.text.startswith("لیست کاربران"))
async def list_users(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    users = get_all_users()
    if not users:
        await main_bot.send_message(chat_id= message.from_user.id, text= "کاربری ثبت نشده است❌")
        return

    for i in users:
        await main_bot.send_message(
            chat_id=message.from_user.id,
            text=f"""👤 نام کاربر: {i[2] or "ندارد"}
🆔 آیدی کاربر: {i[0]}
🎖 یوزرنیم کاربر: {i[1] or "ندارد"}
💰 موجودی کاربر: {i[4]} تومان"""
        )
        await asyncio.sleep(0.1)


@manager_router.message(F.text.startswith("فاکتور های کاربران"))
async def list_factors(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    factors = get_all_factors()
    if not factors:
        await main_bot.send_message(chat_id= message.from_user.id, text= "فاکتوری ثبت نشده است❌")
        return

    for i in factors:
        await main_bot.send_message(chat_id= message.from_user.id, text= f"""🆔کد فاکتور: {i[0]}
🎖یوزرنیم کاربر: {i[1] if i[1] is not None else "ندارد"}
💰مبلغ: {i[2]} تومان
🗓تاریخ ایجاد: {i[3]}
📦سرویس: {i[4]}
📋وضعیت: {i[6]}""")

        await asyncio.sleep(0.1)


@manager_router.message(F.text == "اضافه کردن کتاب به فروشگاه")
async def add_book(message: types.Message, state: FSMContext):

    user = get_user_by_user_id(message.from_user.id)

    if user is None or user[3] != 1:
        return
    await state.clear()
    await message.answer(
        "📚 افزودن کتاب جدید به فروشگاه\n\n"
        "لطفاً نام کتاب را وارد کنید:"
    )
    await state.set_state(AddBookState.waiting_for_title)

@manager_router.message(AddBookState.waiting_for_title)
async def get_book_title(message: types.Message, state: FSMContext):

    if not message.text or not message.text.strip():
        await message.answer("❌ لطفاً عنوان کتاب را به‌صورت متن ارسال کنید.")
        return

    await state.update_data(title=message.text.strip())

    await message.answer("✍️ نام نویسنده کتاب را وارد کنید:")

    await state.set_state(AddBookState.waiting_for_author)


@manager_router.message(AddBookState.waiting_for_author)
async def get_book_author(message: types.Message, state: FSMContext):

    if not message.text or not message.text.strip():
        await message.answer("❌ لطفاً نام نویسنده را وارد کنید.")
        return

    await state.update_data(author=message.text.strip())

    await message.answer("📝 توضیحات کتاب را وارد کنید:")

    await state.set_state(AddBookState.waiting_for_description)


@manager_router.message(AddBookState.waiting_for_description)
async def get_book_description(message: types.Message, state: FSMContext):

    if not message.text or not message.text.strip():
        await message.answer("❌ لطفاً توضیحات کتاب را وارد کنید.")
        return

    await state.update_data(description=message.text.strip())

    await message.answer("💰 قیمت کتاب را به تومان وارد کنید:")

    await state.set_state(AddBookState.waiting_for_price)


@manager_router.message(AddBookState.waiting_for_price)
async def get_book_price(message: types.Message, state: FSMContext):

    if not message.text or not message.text.isdigit():
        await message.answer("❌ قیمت باید یک عدد صحیح مثبت باشد.")
        return

    price = int(message.text)

    if price <= 0:
        await message.answer("❌ قیمت باید بیشتر از صفر باشد.")
        return

    await state.update_data(price=price)

    await message.answer("📦 تعداد موجودی کتاب در انبار را وارد کنید:")

    await state.set_state(AddBookState.waiting_for_stock)


@manager_router.message(AddBookState.waiting_for_stock)
async def get_book_stock(message: types.Message, state: FSMContext):

    if not message.text or not message.text.isdigit():
        await message.answer("❌ موجودی باید یک عدد صحیح وارد شود.")
        return

    stock = int(message.text)

    if stock < 0:
        await message.answer("❌ موجودی نمی‌تواند منفی باشد.")
        return

    await state.update_data(stock=stock)

    categories = get_all_categories()

    if categories:
        keyboard = types.InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    types.InlineKeyboardButton(
                        text=category[1],
                        callback_data=f"category_{category[0]}"
                    )
                ]
                for category in categories
            ] + [
                [
                    types.InlineKeyboardButton(
                        text="➕ ایجاد دسته‌بندی جدید",
                        callback_data="new_category"
                    )
                ]
            ]
        )

        await message.answer(
            "📂 دسته‌بندی کتاب را انتخاب کنید:",
            reply_markup=keyboard
        )

    else:
        await message.answer(
            "📂 هنوز دسته‌بندی‌ای ایجاد نشده است.\n"
            "لطفاً نام دسته‌بندی جدید را وارد کنید:"
        )

        await state.set_state(AddBookState.waiting_for_new_category)
        return

    await state.set_state(AddBookState.waiting_for_category)


@manager_router.callback_query(
    AddBookState.waiting_for_category,
    F.data.startswith("category_")
)
async def select_category(callback: types.CallbackQuery, state: FSMContext):

    user = get_user_by_user_id(callback.from_user.id)

    if user is None or user[3] != 1:
        await callback.answer("شما اجازه انجام این عملیات را ندارید.", show_alert=True)
        return

    category_id = int(callback.data.split("_")[1])

    categories = get_all_categories()

    if not any(category[0] == category_id for category in categories):
        await callback.answer("این دسته‌بندی دیگر فعال نیست.", show_alert=True)
        return

    await state.update_data(category_id=category_id)

    await callback.answer("دسته‌بندی انتخاب شد.")

    await callback.message.edit_reply_markup(reply_markup=None)

    await callback.message.answer(
        "🖼 حالا تصویر جلد کتاب را ارسال کنید:"
    )

    await state.set_state(AddBookState.waiting_for_cover)


@manager_router.callback_query(
    AddBookState.waiting_for_category,
    F.data == "new_category"
)
async def create_new_category(callback: types.CallbackQuery, state: FSMContext):

    user = get_user_by_user_id(callback.from_user.id)

    if user is None or user[3] != 1:
        await callback.answer("دسترسی غیرمجاز است.", show_alert=True)
        return

    await callback.answer()

    await callback.message.edit_reply_markup(reply_markup=None)

    await callback.message.answer(
        "✍️ نام دسته‌بندی جدید را وارد کنید:"
    )

    await state.set_state(AddBookState.waiting_for_new_category)


@manager_router.message(AddBookState.waiting_for_new_category)
async def save_new_category(message: types.Message, state: FSMContext):

    user = get_user_by_user_id(message.from_user.id)

    if user is None or user[3] != 1:
        return

    if not message.text or not message.text.strip():
        await message.answer("❌ نام دسته‌بندی معتبر نیست.")
        return

    category_name = message.text.strip()

    category_id = add_category(category_name)

    if category_id is None:
        await message.answer(
            "❌ این دسته‌بندی قبلاً وجود دارد.\n"
            "لطفاً نام دیگری انتخاب کنید:"
        )
        return

    await state.update_data(category_id=category_id)

    await message.answer(
        f"✅ دسته‌بندی «{category_name}» ایجاد شد.\n\n"
        "🖼 حالا تصویر جلد کتاب را ارسال کنید:"
    )

    await state.set_state(AddBookState.waiting_for_cover)


@manager_router.message(AddBookState.waiting_for_cover)
async def get_book_cover(message: types.Message, state: FSMContext):

    user = get_user_by_user_id(message.from_user.id)

    if user is None or user[3] != 1:
        return

    if not message.photo:
        await message.answer(
            "❌ لطفاً تصویر جلد کتاب را به‌صورت عکس ارسال کنید."
        )
        return

    cover_file_id = message.photo[-1].file_id

    await state.update_data(cover_file_id=cover_file_id)

    data = await state.get_data()

    categories = get_all_categories()
    category_name = next(
        (name for category_id, name in categories
         if category_id == data["category_id"]),
        "نامشخص"
    )

    await message.answer_photo(
        photo=cover_file_id,
        caption=f"📚 تصویر جلد: {data['title']}"
    )

    preview_text = f"""📋 پیش‌نمایش کتاب جدید

📖 عنوان: {data['title']}
✍️ نویسنده: {data['author']}
📝 توضیحات: {data['description']}
💰 قیمت: {data['price']:,} تومان
📦 موجودی: {data['stock']}
📂 دسته‌بندی: {category_name}

آیا اطلاعات کتاب صحیح است؟"""

    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(
                    text="✅ تأیید و ثبت کتاب",
                    callback_data="confirm_book"
                )
            ],
            [
                types.InlineKeyboardButton(
                    text="❌ لغو عملیات",
                    callback_data="cancel_book"
                )
            ]
        ]
    )

    await message.answer(
        preview_text,
        reply_markup=keyboard
    )

    await state.set_state(
        AddBookState.waiting_for_confirmation
    )
    

@manager_router.callback_query(
    AddBookState.waiting_for_confirmation,
    F.data == "confirm_book"
)
async def confirm_book(callback: types.CallbackQuery, state: FSMContext):

    user = get_user_by_user_id(callback.from_user.id)

    if user is None or user[3] != 1:
        await callback.answer("دسترسی غیرمجاز است.", show_alert=True)
        return

    data = await state.get_data()

    try:
        book_id = insert_book((
            data["title"],
            data["author"],
            data["description"],
            data["price"],
            data["stock"],
            data["category_id"],
            data["cover_file_id"]
        ))

        await callback.message.edit_reply_markup(
            reply_markup=None
        )

        await callback.message.answer(
            f"✅ کتاب با موفقیت ثبت شد!\n\n"
            f"📚 عنوان: {data['title']}\n"
            f"🆔 شناسه کتاب: {book_id}"
        )

        await callback.answer("کتاب ثبت شد.")

        await state.clear()

    except Exception as e:
        await callback.answer(
            "❌ هنگام ثبت کتاب خطایی رخ داد.",
            show_alert=True
        )
        print("Book insert error:", e)


@manager_router.callback_query(
    AddBookState.waiting_for_confirmation,
    F.data == "cancel_book"
)
async def cancel_book(callback: types.CallbackQuery, state: FSMContext):

    user = get_user_by_user_id(callback.from_user.id)

    if user is None or user[3] != 1:
        await callback.answer("دسترسی غیرمجاز است.", show_alert=True)
        return

    await state.clear()

    await callback.message.edit_reply_markup(
        reply_markup=None
    )

    await callback.message.answer(
        "❌ عملیات افزودن کتاب لغو شد."
    )

    await callback.answer()
