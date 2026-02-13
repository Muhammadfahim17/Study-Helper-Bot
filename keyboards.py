from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

# ========== КЛАВИАТУРЫ ДЛЯ ПОЛЬЗОВАТЕЛЯ ==========

def user_menu():
    """Главное меню пользователя"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="📚 О боте"))
    builder.add(KeyboardButton(text="🤖 ИИ ассистент"))
    builder.add(KeyboardButton(text="📢 Наши спонсоры"))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

# ========== КЛАВИАТУРЫ ДЛЯ АДМИНА ==========

def admin_menu():
    """Главное меню администратора"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="➕ ДОБАВИТЬ СПОНСОРА"))
    builder.add(KeyboardButton(text="❌ УДАЛИТЬ СПОНСОРА"))
    builder.add(KeyboardButton(text="📢 СОЗДАТЬ РАССЫЛКУ"))
    builder.add(KeyboardButton(text="📊 СТАТИСТИКА"))
    builder.add(KeyboardButton(text="🚪 ВЫЙТИ ИЗ АДМИНКИ"))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def cancel_keyboard():
    """Клавиатура с кнопкой отмены"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="🔙 ОТМЕНА"))
    return builder.as_markup(resize_keyboard=True)

def back_keyboard():
    """Клавиатура с кнопкой назад"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="🔙 НАЗАД"))
    return builder.as_markup(resize_keyboard=True)

def broadcast_confirm_keyboard():
    """Клавиатура подтверждения рассылки"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="✅ ОТПРАВИТЬ РАССЫЛКУ"))
    builder.add(KeyboardButton(text="❌ ОТМЕНИТЬ"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

def sponsors_list_keyboard(sponsors):
    """Клавиатура со списком спонсоров для удаления"""
    builder = ReplyKeyboardBuilder()
    for sponsor in sponsors:
        builder.add(KeyboardButton(text=f"❌ {sponsor['name']}"))
    builder.add(KeyboardButton(text="🔙 ОТМЕНА"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

# ========== INLINE КЛАВИАТУРЫ ==========

def sponsors_inline_keyboard(sponsors):
    """Inline клавиатура со спонсорами"""
    builder = InlineKeyboardBuilder()
    for sponsor in sponsors:
        builder.add(InlineKeyboardButton(
            text=f"🌟 {sponsor['name']}",
            url=sponsor['url']
        ))
    builder.add(InlineKeyboardButton(
        text="✅ Я ПОДПИСАЛСЯ",
        callback_data="check_subscription"
    ))
    builder.adjust(1)
    return builder.as_markup()

def broadcast_preview_keyboard():
    """Inline клавиатура для предпросмотра рассылки"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="📋 ПОКАЗАТЬ ПРЕДПРОСМОТР",
        callback_data="show_broadcast_preview"
    ))
    return builder.as_markup()


def test_button_keyboard():
    """Тестовая клавиатура с кнопкой"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔗 Перейти по ссылке", url="https://t.me/username")]
        ]
    )
    return keyboard