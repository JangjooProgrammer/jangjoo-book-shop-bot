from aiogram import F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import products_router
from base import (
    get_all_categories,
    get_all_books,
    get_book_by_id,
    add_to_cart
)

@products_router.message(F.text == "خرید کتاب")
async def show_categories(message: types.Message):
    categories = get_all_categories()
    if not categories:
        await message.answer(
            "در حال حاضر هیچ دسته بندی فعالی وجود ندارد."
        )
        return
    
    keyboard = InlineKeyboardBuilder()
    for category_id, category_name in categories:
        keyboard.button(
            text=category_name,
            callback_data=f"books_category:{category_id}"
        )
    keyboard.adjust(2)
    await message.answer(
        "📚 لطفاً دسته بندی موردنظر خود را انتخاب کنید:",
        reply_markup=keyboard.as_markup()
    )
    
@products_router.callback_query(
    F.data.startswith("books_category:")
)
async def show_category_books(callback: types.CallbackQuery):
    category_id = int(callback.data.split(":")[1])
    categories = dict(get_all_categories())
    category_name = categories.get(category_id)
    if category_name is None:
        await callback.answer(
            "این دسته بندی پیدا نشد.",
            show_alert=True
        )
        return

    books = get_all_books()
    selected_books = [
        book for book in books
        if book[6] == category_name and book[8] == 1
    ]

    if not selected_books:
        await callback.message.edit_text(
            f"در دسته «{category_name}» کتابی وجود ندارد."
        )
        await callback.answer()
        return

    keyboard = InlineKeyboardBuilder()

    for book in selected_books:

        book_id = book[0]
        title = book[1]
        price = book[4]
        stock = book[5]

        if stock > 0:
            button_text = f"{title} | {price:,} تومان"
        else:
            button_text = f"{title} | ناموجود"
        keyboard.button(
            text=button_text,
            callback_data=f"book_detail:{book_id}"
        )
    keyboard.button(
        text="🔙 بازگشت به دسته بندی ها",
        callback_data="back_to_categories"
    )
    keyboard.adjust(1)
    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(
        f"📚 کتاب های دسته «{category_name}»:\n\n"
        "برای مشاهده مشخصات کتاب، آن را انتخاب کنید:",
        reply_markup=keyboard.as_markup()
    )
    else:
        await callback.message.edit_text(
        f"📚 کتاب های دسته «{category_name}»:\n\n"
        "برای مشاهده مشخصات کتاب، آن را انتخاب کنید:",
        reply_markup=keyboard.as_markup()
    )
    await callback.answer()

@products_router.callback_query(
    F.data == "back_to_categories"
)
async def back_to_categories(callback: types.CallbackQuery):
    categories = get_all_categories()
    if not categories:
        await callback.message.edit_text(
            "هیچ دسته بندی فعالی وجود ندارد."
        )
        await callback.answer()
        return

    keyboard = InlineKeyboardBuilder()
    for category_id, category_name in categories:
        keyboard.button(
            text=category_name,
            callback_data=f"books_category:{category_id}"
        )
    keyboard.adjust(2)
    await callback.message.edit_text(
        "📚 لطفاً دسته بندی موردنظر خود را انتخاب کنید:",
        reply_markup=keyboard.as_markup()
    )
    await callback.answer()

def book_quantity_keyboard(
    book_id,
    category_id,
    quantity,
    stock
):
    keyboard = InlineKeyboardBuilder()
    keyboard.button(
        text="➖",
        callback_data=f"book_qty:{book_id}:{max(1, quantity - 1)}"
    )
    keyboard.button(
        text=f"{quantity} جلد",
        callback_data="quantity_display"
    )
    keyboard.button(
        text="➕",
        callback_data=f"book_qty:{book_id}:{min(stock, quantity + 1)}"
    )
    keyboard.button(
        text="🛒 افزودن به سبد خرید",
        callback_data=f"cart_add:{book_id}:{quantity}"
    )
    keyboard.button(
        text="🔙 بازگشت به کتاب ها",
        callback_data=f"books_category:{category_id}"
    )
    keyboard.adjust(3, 1, 1)
    return keyboard.as_markup()

@products_router.callback_query(
    F.data.startswith("book_detail:")
)
async def show_book_detail(callback: types.CallbackQuery):
    book_id = int(callback.data.split(":")[1])
    book = get_book_by_id(book_id)
    if book is None or book[9] != 1:
        await callback.answer(
            "این کتاب در دسترس نیست.",
            show_alert=True
        )
        return

    title = book[1]
    author = book[2]
    description = book[3] or "توضیحاتی ثبت نشده است."
    price = book[4]
    stock = book[5]
    category_id = book[6]
    cover_file_id = book[7]

    caption = f"""
📘 <b>{title}</b>
✍️ نویسنده: {author}
💰 قیمت: {price:,} تومان
📦 موجودی: {stock} جلد
📝 توضیحات:
{description}
"""
    if stock > 0:
        keyboard = book_quantity_keyboard(
            book_id,
            category_id,
            1,
            stock
        )
        caption += "\n\n🔢 تعداد موردنظر خود را انتخاب کنید:"
    else:
        keyboard_builder = InlineKeyboardBuilder()
        keyboard_builder.button(
            text="🔙 بازگشت به کتاب ها",
            callback_data=f"books_category:{category_id}"
        )
        keyboard = keyboard_builder.as_markup()
        caption += "\n\n❌ این کتاب ناموجود است."
    if cover_file_id:
        try:
            await callback.message.answer_photo(
                photo=cover_file_id,
                caption=caption,
                parse_mode="HTML",
                reply_markup=keyboard
            )
        except Exception:
            await callback.message.answer(
                caption,
                parse_mode="HTML",
                reply_markup=keyboard
            )
    else:
        await callback.message.answer(
            caption,
            parse_mode="HTML",
            reply_markup=keyboard
        )
    await callback.answer()

@products_router.callback_query(
    F.data.startswith("book_qty:")
)
async def change_book_quantity(callback: types.CallbackQuery):
    _, book_id, quantity = callback.data.split(":")
    book_id = int(book_id)
    quantity = int(quantity)
    book = get_book_by_id(book_id)
    if book is None or book[9] != 1:
        await callback.answer(
            "این کتاب در دسترس نیست.",
            show_alert=True
        )
        return

    stock = book[5]
    if stock <= 0:
        await callback.answer(
            "این کتاب ناموجود است.",
            show_alert=True
        )
        return

    quantity = max(1, min(quantity, stock))
    keyboard = book_quantity_keyboard(
        book_id,
        book[6],
        quantity,
        stock
    )
    await callback.message.edit_reply_markup(
        reply_markup=keyboard
    )
    await callback.answer(
        f"تعداد انتخاب شده: {quantity}"
    )

@products_router.callback_query(
    F.data == "quantity_display"
)
async def quantity_display(callback: types.CallbackQuery):
    await callback.answer()

@products_router.callback_query(
    F.data.startswith("cart_add:")
)
async def add_book_to_cart(callback: types.CallbackQuery):
    _, book_id, quantity = callback.data.split(":")
    book_id = int(book_id)
    quantity = int(quantity)
    result = add_to_cart(
        user_id=callback.from_user.id,
        book_id=book_id,
        quantity=quantity
    )
    if result == "success":
        await callback.answer(
            "کتاب با موفقیت به سبد خرید اضافه شد! 🛒",
            show_alert=True
        )
    elif result == "stock_error":
        await callback.answer(
            "تعداد انتخابی بیشتر از موجودی کتاب است.",
            show_alert=True
        )
    else:
        await callback.answer(
            "کتاب پیدا نشد یا غیرفعال شده است.",
            show_alert=True
        )