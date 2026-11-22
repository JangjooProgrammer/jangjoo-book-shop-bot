
import re
from aiogram import F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import shopping_cart
from base import (
    get_cart_items,
    update_cart_quantity,
    remove_from_cart,
    save_customer_info,
    get_balance_by_user_id,
    complete_checkout,
    check_discount_code,
)

class Checkout(StatesGroup):
    receiver = State()
    phone = State()
    province = State()
    city = State()
    address = State()
    postal = State()

class DiscountState(StatesGroup):
    waiting_for_code = State()

DISCOUNT_ERRORS = {
    "not_found": "❌ کد تخفیف معتبر نیست.",
    "used": "❌ شما قبلاً از این کد تخفیف استفاده کرده‌اید.",
    "not_first_order": "❌ این کد فقط برای اولین سفارش قابل استفاده است.",
}

def cart_keyboard(items, discount_code=None):
    keyboard = InlineKeyboardBuilder()
    for book_id, title, price, stock, quantity in items:
        keyboard.button(text=f"➖ {title[:10]}", callback_data=f"cart_qty:{book_id}:{quantity-1}")
        keyboard.button(text=f"➕ {title[:10]}", callback_data=f"cart_qty:{book_id}:{quantity+1}")
        keyboard.button(text=f"❌ حذف {title[:10]}", callback_data=f"cart_remove:{book_id}")
    if discount_code:
        keyboard.button(text="🗑 حذف کد تخفیف", callback_data="discount_remove")
    else:
        keyboard.button(text="🎁 ثبت کد تخفیف", callback_data="discount_enter")
    keyboard.button(text="✅ تأیید سفارش", callback_data="checkout_start")
    keyboard.adjust(*([2, 1] * len(items)), 1, 1)
    return keyboard.as_markup()

async def get_active_discount(user_id, state):
    """Return (code, percent) of the discount saved in the FSM state; drop it if it is no longer valid."""
    if state is None:
        return None, 0
    data = await state.get_data()
    code = data.get("discount_code")
    if not code:
        return None, 0
    status, percent = check_discount_code(user_id, code)
    if status != "ok":
        await state.update_data(discount_code=None)
        return None, 0
    return code, percent

async def refresh_cart(message, user_id, edit=False, state=None):
    items = get_cart_items(user_id)
    if not items:
        text = "🛒 سبد خرید شما خالی است."
        if edit:
            await message.edit_text(text)
        else:
            await message.answer(text)
        return
    total = 0
    text = "🛒 سبد خرید شما:\n\n"
    for book_id, title, price, stock, quantity in items:
        subtotal = price * quantity
        total += subtotal
        text += f"📘 {title}\n💰 قیمت واحد: {price:,} تومان\n🔢 تعداد: {quantity}\n💵 مجموع: {subtotal:,} تومان\n\n"
    code, percent = await get_active_discount(user_id, state)
    if code:
        discount = total * percent // 100
        text += (
            f"🧾 جمع کل: {total:,} تومان\n"
            f"🎁 تخفیف {code} ({percent}٪): {discount:,} تومان\n"
            f"💳 مبلغ قابل پرداخت: {total - discount:,} تومان\n"
            f"🚚 تحویل: حضوری\n💰 پرداخت: کیف پول"
        )
    else:
        text += f"💳 مبلغ کل: {total:,} تومان\n🚚 تحویل: حضوری\n💰 پرداخت: کیف پول"
    if edit:
        await message.edit_text(text, reply_markup=cart_keyboard(items, code))
    else:
        await message.answer(text, reply_markup=cart_keyboard(items, code))

def normalize_digits(value):
    return value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))

@shopping_cart.message(F.text == "سبد خرید")
async def show_cart(message: types.Message, state: FSMContext):
    await refresh_cart(message, message.from_user.id, state=state)

@shopping_cart.callback_query(F.data.startswith("cart_qty:"))
async def change_quantity(callback: types.CallbackQuery, state: FSMContext):
    _, book_id, quantity = callback.data.split(":")
    quantity = int(quantity)
    if quantity < 1:
        await callback.answer("حداقل تعداد یک جلد است.", show_alert=True)
        return
    result = update_cart_quantity(callback.from_user.id, int(book_id), quantity)
    if result == "success":
        await callback.answer("تعداد تغییر کرد.")
        await refresh_cart(callback.message, callback.from_user.id, True, state)
    elif result == "stock_error":
        await callback.answer("موجودی کافی نیست.", show_alert=True)
    else:
        await callback.answer("کتاب پیدا نشد.", show_alert=True)

@shopping_cart.callback_query(F.data.startswith("cart_remove:"))
async def delete_cart_item(callback: types.CallbackQuery, state: FSMContext):
    book_id = int(callback.data.split(":")[1])
    if remove_from_cart(callback.from_user.id, book_id):
        await callback.answer("کتاب حذف شد.")
        await refresh_cart(callback.message, callback.from_user.id, True, state)
    else:
        await callback.answer("کتاب پیدا نشد.", show_alert=True)

@shopping_cart.callback_query(F.data == "discount_enter")
async def ask_discount_code(callback: types.CallbackQuery, state: FSMContext):
    if not get_cart_items(callback.from_user.id):
        await callback.answer("سبد خرید شما خالی است.", show_alert=True)
        return
    await state.set_state(DiscountState.waiting_for_code)
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="❌ انصراف", callback_data="discount_cancel")
    await callback.message.answer("🎁 کد تخفیف خود را ارسال کنید:", reply_markup=keyboard.as_markup())
    await callback.answer()

@shopping_cart.callback_query(F.data == "discount_cancel")
async def cancel_discount_entry(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(None)
    await callback.message.edit_text("ثبت کد تخفیف لغو شد.")
    await callback.answer()

@shopping_cart.message(DiscountState.waiting_for_code)
async def receive_discount_code(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("لطفاً کد تخفیف را به صورت متن ارسال کنید.")
        return
    code = normalize_digits(message.text).strip().upper()
    status, percent = check_discount_code(message.from_user.id, code)
    if status != "ok":
        await message.answer(DISCOUNT_ERRORS.get(status, DISCOUNT_ERRORS["not_found"]))
        return
    await state.update_data(discount_code=code)
    await state.set_state(None)
    await message.answer(f"✅ کد تخفیف {code} با {percent}٪ تخفیف ثبت شد.")
    await refresh_cart(message, message.from_user.id, state=state)

@shopping_cart.callback_query(F.data == "discount_remove")
async def remove_discount_code(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(discount_code=None)
    await callback.answer("کد تخفیف حذف شد.")
    await refresh_cart(callback.message, callback.from_user.id, True, state)

@shopping_cart.callback_query(F.data == "checkout_start")
async def checkout_start(callback: types.CallbackQuery, state: FSMContext):
    if not get_cart_items(callback.from_user.id):
        await callback.answer("سبد خرید شما خالی است.", show_alert=True)
        return
    await state.set_state(Checkout.receiver)
    await callback.message.answer("👤 لطفاً نام و نام خانوادگی گیرنده را وارد کنید:")
    await callback.answer()

@shopping_cart.message(Checkout.receiver)
async def get_receiver(message: types.Message, state: FSMContext):
    if not message.text or len(message.text.strip()) < 3:
        await message.answer("لطفاً نام و نام خانوادگی معتبر وارد کنید.")
        return
    await state.update_data(receiver=message.text.strip())
    await state.set_state(Checkout.phone)
    await message.answer("📱 شماره موبایل گیرنده را وارد کنید:")

@shopping_cart.message(Checkout.phone)
async def get_phone(message: types.Message, state: FSMContext):
    phone = normalize_digits(message.text.strip()) if message.text else ""
    if not re.fullmatch(r"09\d{9}", phone):
        await message.answer("شماره موبایل معتبر نیست. نمونه: 09123456789")
        return
    await state.update_data(phone=phone)
    await state.set_state(Checkout.province)
    await message.answer("📍 نام استان را وارد کنید:")

@shopping_cart.message(Checkout.province)
async def get_province(message: types.Message, state: FSMContext):
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("لطفاً نام استان را وارد کنید.")
        return
    await state.update_data(province=message.text.strip())
    await state.set_state(Checkout.city)
    await message.answer("🏙 نام شهر را وارد کنید:")

@shopping_cart.message(Checkout.city)
async def get_city(message: types.Message, state: FSMContext):
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("لطفاً نام شهر را وارد کنید.")
        return
    await state.update_data(city=message.text.strip())
    await state.set_state(Checkout.address)
    await message.answer("🏠 آدرس کامل شامل خیابان، کوچه و پلاک را وارد کنید:")

@shopping_cart.message(Checkout.address)
async def get_address(message: types.Message, state: FSMContext):
    if not message.text or len(message.text.strip()) < 10:
        await message.answer("لطفاً آدرس کامل‌تری وارد کنید.")
        return
    await state.update_data(address=message.text.strip())
    await state.set_state(Checkout.postal)
    await message.answer("📮 کد پستی ۱۰ رقمی را وارد کنید:")

@shopping_cart.message(Checkout.postal)
async def get_postal(message: types.Message, state: FSMContext):
    postal = normalize_digits(message.text.strip()) if message.text else ""
    if not re.fullmatch(r"\d{10}", postal):
        await message.answer("کد پستی باید دقیقاً ۱۰ رقم باشد.")
        return
    await state.update_data(postal=postal)
    data = await state.get_data()
    await state.set_state(None)
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✅ تأیید اطلاعات و ادامه", callback_data="checkout_info_confirm")
    keyboard.button(text="❌ لغو", callback_data="checkout_cancel")
    keyboard.adjust(1)
    text = (
        f"📋 بررسی اطلاعات گیرنده:\n\n"
        f"👤 نام: {data['receiver']}\n"
        f"📱 موبایل: {data['phone']}\n"
        f"📍 استان: {data['province']}\n"
        f"🏙 شهر: {data['city']}\n"
        f"🏠 آدرس: {data['address']}\n"
        f"📮 کد پستی: {data['postal']}\n\n"
        "آیا اطلاعات صحیح است؟"
    )
    await message.answer(text, reply_markup=keyboard.as_markup())

@shopping_cart.callback_query(F.data == "checkout_info_confirm")
async def confirm_customer_info(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = callback.from_user.id
    if not data.get("receiver"):
        await callback.answer("اطلاعات سفارش پیدا نشد.", show_alert=True)
        return
    items = get_cart_items(user_id)
    if not items:
        await callback.answer("سبد خرید شما خالی است.", show_alert=True)
        return

    subtotal = sum(price * quantity for _, _, price, _, quantity in items)
    code = data.get("discount_code")
    discount = 0
    if code:
        discount_status, percent = check_discount_code(user_id, code)
        if discount_status == "ok":
            discount = subtotal * percent // 100
        else:
            code = None
            await state.update_data(discount_code=None)
    total = subtotal - discount

    balance = int(normalize_digits(str(get_balance_by_user_id(user_id))))
    if balance < total:
        await callback.answer("موجودی کیف پول کافی نیست!", show_alert=True)
        await callback.message.edit_text(
            f"❌ موجودی کیف پول شما کافی نیست.\n\n"
            f"💰 مبلغ سفارش: {total:,} تومان\n"
            f"💳 موجودی کیف پول: {balance:,} تومان\n"
            f"📉 کسری موجودی: {total - balance:,} تومان\n\n"
            "لطفاً ابتدا کیف پول خود را شارژ کنید."
        )
        return

    save_customer_info(
        user_id,
        data["receiver"],
        data["phone"],
        data["province"],
        data["city"],
        data["address"],
        data["postal"]
    )
    status, paid, discount_amount = complete_checkout(user_id, code)
    if status != "success":
        await state.clear()
        if status == "stock_error":
            await callback.message.edit_text("❌ موجودی یکی از کتاب‌های سبد خرید کافی نیست. لطفاً سبد خرید را بررسی کنید.")
        elif status == "invalid_discount":
            await callback.message.edit_text("❌ کد تخفیف دیگر معتبر نیست. لطفاً سبد خرید را دوباره بررسی کنید.")
        else:
            await callback.message.edit_text("❌ ثبت سفارش انجام نشد. لطفاً دوباره تلاش کنید.")
        await callback.answer()
        return
    await state.clear()
    discount_line = f"🎁 تخفیف ({code}): {discount_amount:,} تومان\n" if discount_amount else ""
    await callback.message.edit_text(
        f"🎉 سفارش شما با موفقیت پرداخت شد!\n\n"
        f"📦 تعداد اقلام: {sum(item[4] for item in items)}\n"
        f"{discount_line}"
        f"💰 مبلغ پرداخت‌شده: {paid:,} تومان\n"
        f"💳 موجودی باقی‌مانده: {balance - paid:,} تومان\n\n"
        f"👤 گیرنده: {data['receiver']}\n"
        f"📱 موبایل: {data['phone']}\n"
        f"📍 استان: {data['province']}\n"
        f"🏙 شهر: {data['city']}\n"
        f"🏠 آدرس: {data['address']}\n"
        f"📮 کد پستی: {data['postal']}\n\n"
        "✅ پرداخت با موفقیت انجام شد."
    )
    await callback.answer("پرداخت موفق بود! 🎉")

@shopping_cart.callback_query(F.data == "checkout_cancel")
async def cancel_checkout(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("ثبت سفارش لغو شد. اطلاعات واردشده ذخیره شده‌اند.")
    await callback.answer()
