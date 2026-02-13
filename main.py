import asyncio
import logging
from datetime import datetime  # ЭТА СТРОКА ВАЖНА!
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

from api_token import API_TOKEN, ADMINS
import helper
import keyboards
# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# ========== СОСТОЯНИЯ FSM ==========

class AdminStates(StatesGroup):
    """Состояния для админ-панели"""
    add_sponsor_name = State()
    add_sponsor_url = State()
    remove_sponsor = State()
    broadcast_content = State()
    broadcast_caption = State()
    broadcast_button_text = State()
    broadcast_button_url = State()
    broadcast_confirm = State()

class BroadcastData:
    """Класс для хранения данных рассылки"""
    def __init__(self):
        self.type = None
        self.content = None
        self.caption = ""
        self.button_text = None
        self.button_url = None

# ========== ПРОВЕРКА ПОДПИСКИ ==========

async def check_user_subscription(user_id: int) -> bool:
    """Проверка подписки пользователя на спонсоров"""
    sponsors = helper.get_sponsors()
    if not sponsors:
        return True
    
    for sponsor in sponsors:
        url = sponsor.get('url', '')
        username = helper.extract_username(url)
        if not username:
            continue
        
        try:
            chat = await bot.get_chat(f"@{username}")
            member = await bot.get_chat_member(chat.id, user_id)
            if member.status in ['left', 'kicked']:
                return False
        except Exception as e:
            logger.error(f"Ошибка проверки подписки: {e}")
            return False
    
    return True

# ========== КОМАНДА СТАРТ ==========

@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Обработка команды /start"""
    user = message.from_user
    helper.add_user(user.id, user.username or "", user.first_name or "")
    
    sponsors = helper.get_sponsors()
    
    if sponsors:
        text = f"🌟 Добро пожаловать, {user.first_name}!\n\nДля доступа к боту необходимо подписаться на наших спонсоров:"
        await message.answer(text, reply_markup=keyboards.sponsors_inline_keyboard(sponsors))
    else:
        await message.answer("🎯 Главное меню", reply_markup=keyboards.user_menu())

# ========== ПРОВЕРКА ПОДПИСКИ (CALLBACK) ==========

@dp.callback_query(F.data == "check_subscription")
async def callback_check_subscription(call: CallbackQuery):
    """Проверка подписки через callback"""
    await call.answer()
    
    is_subscribed = await check_user_subscription(call.from_user.id)
    
    if is_subscribed:
        await call.message.edit_text("✅ Подписка подтверждена! Добро пожаловать в главное меню.")
        await call.message.answer("🎯 Главное меню", reply_markup=keyboards.user_menu())
    else:
        sponsors = helper.get_sponsors()
        await call.message.edit_text(
            "❌ Вы не подписались на всех спонсоров! Подпишитесь и нажмите кнопку снова:",
            reply_markup=keyboards.sponsors_inline_keyboard(sponsors)
        )

# ========== ОБРАБОТКА СООБЩЕНИЙ ПОЛЬЗОВАТЕЛЯ ==========

@dp.message(F.text == "📚 О боте")
async def about_bot(message: Message):
    """Информация о боте"""
    is_subscribed = await check_user_subscription(message.from_user.id)
    if not is_subscribed:
        sponsors = helper.get_sponsors()
        await message.answer(
            "❌ Для доступа к функциям бота необходимо подписаться на спонсоров!",
            reply_markup=keyboards.sponsors_inline_keyboard(sponsors)
        )
        return
    
    text = (
        "ℹ️ <b>О боте</b>\n\n"
        "Этот бот создан для помощи в обучении. Здесь вы найдете:\n"
        "• Полезные материалы\n"
        "• ИИ ассистента\n"
        "• Информацию от спонсоров\n\n"
        "Разработчик: @fahim_x7"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=keyboards.user_menu())

@dp.message(F.text == "🤖 ИИ ассистент")
async def ai_assistant(message: Message):
    """ИИ ассистент с категориями вопросов"""
    is_subscribed = await check_user_subscription(message.from_user.id)
    if not is_subscribed:
        sponsors = helper.get_sponsors()
        await message.answer(
            "❌ Для доступа к функциям бота необходимо подписаться на спонсоров!",
            reply_markup=keyboards.sponsors_inline_keyboard(sponsors)
        )
        return
    
    text = (
        "🤖 <b>ИИ АССИСТЕНТ</b>\n\n"
        
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📚 <b>ОБУЧЕНИЕ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        
        "❓ <b>Категории материалов:</b>\n"
        "   • 💊 Медицина - анатомия, болезни, лекарства\n"
        "   • 💻 Программирование - Python, JS, алгоритмы\n"
        "   • ⚽ Спорт - тренировки, питание, мотивация\n"
        "   • 🌍 Языки - английский, немецкий, французский\n"
        "   • 🧠 Психология - саморазвитие, отношения\n"
        "   • 💼 Бизнес - стартапы, маркетинг\n\n"
        

        
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "👥 <b>СПОНСОРЫ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        "❓ <b>Зачем подписываться?</b>\n"
        "   Спонсоры поддерживают проект и помогают ему развиваться. Подписка занимает 1 минуту, а вы получаете:\n"
        "   • Доступ ко всем материалам\n"
        "   • Еженедельные обновления\n"
        "   • Эксклюзивный контент\n\n"
        
        "❓ <b>Не работает проверка подписки?</b>\n"
        "   • Убедитесь что подписались на ВСЕХ спонсоров\n"
        "   • Нажмите кнопку «Проверить подписку»\n"
        "   • Если не помогает - напишите админу\n\n"
        
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🆘 <b>ПОМОЩЬ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        "❓ <b>Бот не отвечает?</b>\n"
        "   • Перезапустите бота командой /start\n"
        "   • Проверьте интернет-соединение\n"
        "   • Подождите несколько минут\n\n"
        
        "❓ <b>Нашли ошибку?</b>\n"
        "   Сообщите администратору: @fahim_x7\n\n"
        
        "❓ <b>Хотите предложить идею?</b>\n"
        "   Пишите: @fahim_x7\n\n"
        
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📢 <b>НОВОСТИ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        "✅ Добавлено 50+ материалов по Python\n"
        "✅ Скоро: видео-уроки от экспертов\n"
        "✅ Акция: приведи друга - получи бонус\n"
        "✅ Новые спонсоры - больше контента!\n\n"
        
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "💡 <i>Хотите видеть больше вопросов?\n"
        "Напишите нам!</i>"
    )
    
    await message.answer(text, parse_mode="HTML", reply_markup=keyboards.user_menu())

@dp.message(F.text == "📢 Наши спонсоры")
async def show_sponsors(message: Message):
    """Показать список спонсоров"""
    sponsors = helper.get_sponsors()
    if sponsors:
        text = "🌟 <b>Наши спонсоры</b>\n\nПоддержите наших спонсоров - подпишитесь на их каналы:"
        await message.answer(text, parse_mode="HTML", reply_markup=keyboards.sponsors_inline_keyboard(sponsors))
    else:
        await message.answer("Пока нет спонсоров 🙁", reply_markup=keyboards.user_menu())

# ========== АДМИН ПАНЕЛЬ ==========

@dp.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    """Вход в админ-панель"""
    if message.from_user.id not in ADMINS:
        await message.answer("⛔ У вас нет прав администратора!")
        return
    
    await state.clear()
    await message.answer(
        "👑 <b>АДМИН ПАНЕЛЬ</b>\n\nВыберите действие:",
        parse_mode="HTML",
        reply_markup=keyboards.admin_menu()
    )

# ========== ДОБАВЛЕНИЕ СПОНСОРА ==========

@dp.message(F.text == "➕ ДОБАВИТЬ СПОНСОРА")
async def add_sponsor_start(message: Message, state: FSMContext):
    """Начало добавления спонсора"""
    if message.from_user.id not in ADMINS:
        return
    
    await state.set_state(AdminStates.add_sponsor_name)
    await message.answer(
        "✏️ Введите <b>НАЗВАНИЕ</b> спонсора (например: 'Мой канал'):",
        parse_mode="HTML",
        reply_markup=keyboards.cancel_keyboard()
    )

@dp.message(AdminStates.add_sponsor_name)
async def add_sponsor_name(message: Message, state: FSMContext):
    """Получение названия спонсора"""
    if message.text == "🔙 ОТМЕНА":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    await state.update_data(sponsor_name=message.text)
    await state.set_state(AdminStates.add_sponsor_url)
    await message.answer(
        "📎 Отправьте <b>ССЫЛКУ</b> на канал:\n(например: https://t.me/username или @username)",
        parse_mode="HTML",
        reply_markup=keyboards.cancel_keyboard()
    )

@dp.message(AdminStates.add_sponsor_url)
async def add_sponsor_url(message: Message, state: FSMContext):
    """Получение ссылки спонсора"""
    if message.text == "🔙 ОТМЕНА":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    data = await state.get_data()
    name = data.get('sponsor_name', 'Спонсор')
    
    if not helper.is_valid_telegram_url(message.text):
        await message.answer(
            "❌ <b>Некорректная ссылка!</b>\n\n"
            "Примеры правильных ссылок:\n"
            "• https://t.me/username\n"
            "• @username\n"
            "• просто username",
            parse_mode="HTML",
            reply_markup=keyboards.cancel_keyboard()
        )
        return
    
    url = helper.format_sponsor_url(message.text)
    
    if helper.add_sponsor(name, url):
        await message.answer(
            f"✅ <b>Спонсор успешно добавлен!</b>\n\n"
            f"Название: {name}\n"
            f"Ссылка: {url}",
            parse_mode="HTML",
            reply_markup=keyboards.admin_menu()
        )
    else:
        await message.answer(
            "❌ <b>Ошибка!</b>\nВозможно такой спонсор уже существует.",
            parse_mode="HTML",
            reply_markup=keyboards.admin_menu()
        )
    
    await state.clear()

# ========== УДАЛЕНИЕ СПОНСОРА ==========

@dp.message(F.text == "❌ УДАЛИТЬ СПОНСОРА")
async def remove_sponsor_start(message: Message, state: FSMContext):
    """Начало удаления спонсора"""
    if message.from_user.id not in ADMINS:
        return
    
    sponsors = helper.get_sponsors()
    if not sponsors:
        await message.answer("📭 Список спонсоров пуст!", reply_markup=keyboards.admin_menu())
        return
    
    await state.set_state(AdminStates.remove_sponsor)
    await message.answer(
        "🗑 Выберите спонсора для удаления:",
        reply_markup=keyboards.sponsors_list_keyboard(sponsors)
    )

@dp.message(AdminStates.remove_sponsor)
async def remove_sponsor_process(message: Message, state: FSMContext):
    """Удаление спонсора"""
    if message.text == "🔙 ОТМЕНА":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    sponsor_name = message.text.replace("❌ ", "")
    
    if helper.remove_sponsor_by_name(sponsor_name):
        await message.answer(
            f"✅ <b>Спонсор '{sponsor_name}' успешно удален!</b>",
            parse_mode="HTML",
            reply_markup=keyboards.admin_menu()
        )
    else:
        await message.answer(
            "❌ Ошибка при удалении спонсора!",
            reply_markup=keyboards.admin_menu()
        )
    
    await state.clear()

# ========== СОЗДАНИЕ РАССЫЛКИ ==========

@dp.message(F.text == "📢 СОЗДАТЬ РАССЫЛКУ")
async def broadcast_start(message: Message, state: FSMContext):
    """Начало создания рассылки"""
    if message.from_user.id not in ADMINS:
        return
    
    broadcast = BroadcastData()
    await state.update_data(broadcast=broadcast)
    await state.set_state(AdminStates.broadcast_content)
    
    await message.answer(
        "📝 Отправьте <b>содержимое</b> для рассылки:\n"
        "(текст, фото, видео, документ или голосовое)",
        parse_mode="HTML",
        reply_markup=keyboards.cancel_keyboard()
    )

@dp.message(AdminStates.broadcast_content)
async def broadcast_content(message: Message, state: FSMContext):
    """Получение контента для рассылки"""
    if message.text == "🔙 ОТМЕНА":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    data = await state.get_data()
    broadcast = data.get('broadcast', BroadcastData())
    
    # Определяем тип контента
    if message.photo:
        broadcast.type = 'photo'
        broadcast.content = message.photo[-1].file_id
        broadcast.caption = message.caption or ""
    elif message.video:
        broadcast.type = 'video'
        broadcast.content = message.video.file_id
        broadcast.caption = message.caption or ""
    elif message.document:
        broadcast.type = 'document'
        broadcast.content = message.document.file_id
        broadcast.caption = message.caption or ""
    elif message.voice:
        broadcast.type = 'voice'
        broadcast.content = message.voice.file_id
        broadcast.caption = message.caption or ""
    elif message.text:
        broadcast.type = 'text'
        broadcast.content = message.text
        broadcast.caption = ""
    else:
        await message.answer(
            "❌ Неподдерживаемый тип контента!",
            reply_markup=keyboards.cancel_keyboard()
        )
        return
    
    await state.update_data(broadcast=broadcast)
    await state.set_state(AdminStates.broadcast_caption)
    
    await message.answer(
        "📝 Теперь отправьте <b>ОПИСАНИЕ</b> для рассылки\n(или отправьте 'пропустить'):",
        parse_mode="HTML",
        reply_markup=keyboards.cancel_keyboard()
    )

@dp.message(AdminStates.broadcast_caption)
async def broadcast_caption(message: Message, state: FSMContext):
    """Получение описания рассылки"""
    if message.text == "🔙 ОТМЕНА":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    data = await state.get_data()
    broadcast = data.get('broadcast', BroadcastData())
    
    if message.text.lower() != "пропустить":
        broadcast.caption = message.text
    
    await state.update_data(broadcast=broadcast)
    await state.set_state(AdminStates.broadcast_button_text)
    
    await message.answer(
        "🔘 Хотите добавить <b>КНОПКУ</b> с ссылкой?\n"
        "Введите текст для кнопки (или 'пропустить'):",
        parse_mode="HTML",
        reply_markup=keyboards.cancel_keyboard()
    )

@dp.message(AdminStates.broadcast_button_text)
async def broadcast_button_text(message: Message, state: FSMContext):
    """Получение текста кнопки"""
    if message.text == "🔙 ОТМЕНА":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    data = await state.get_data()
    broadcast = data.get('broadcast', BroadcastData())
    
    if message.text.lower() != "пропустить":
        broadcast.button_text = message.text
        await state.update_data(broadcast=broadcast)
        await state.set_state(AdminStates.broadcast_button_url)
        await message.answer(
            "🔗 Введите <b>ССЫЛКУ</b> для кнопки:",
            parse_mode="HTML",
            reply_markup=keyboards.cancel_keyboard()
        )
    else:
        await show_broadcast_preview(message, state)

@dp.message(AdminStates.broadcast_button_url)
async def broadcast_button_url(message: Message, state: FSMContext):
    """Получение ссылки для кнопки"""
    if message.text == "🔙 ОТМЕНА":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    data = await state.get_data()
    broadcast = data.get('broadcast', BroadcastData())
    broadcast.button_url = message.text
    
    await state.update_data(broadcast=broadcast)
    await show_broadcast_preview(message, state)

async def show_broadcast_preview(message: Message, state: FSMContext):
    """Показать предпросмотр рассылки"""
    data = await state.get_data()
    broadcast = data.get('broadcast', BroadcastData())
    
    preview_text = "📋 <b>ПРЕДПРОСМОТР РАССЫЛКИ</b>\n\n"
    preview_text += f"Тип: <b>{broadcast.type}</b>\n"
    
    if broadcast.caption:
        preview_text += f"Описание: {broadcast.caption}\n"
    
    # ИНФОРМАЦИЯ О КНОПКЕ
    if broadcast.button_text and broadcast.button_url:
        preview_text += f"\n🔘 <b>Кнопка:</b> {broadcast.button_text}\n"
        preview_text += f"🔗 <b>Ссылка:</b> {broadcast.button_url}\n"
    else:
        preview_text += f"\n🔘 <b>Кнопка:</b> не добавлена\n"
    
    preview_text += f"\n👥 Будет отправлено <b>{helper.count_users()}</b> пользователям"
    
    await state.set_state(AdminStates.broadcast_confirm)
    await message.answer(
        preview_text,
        parse_mode="HTML",
        reply_markup=keyboards.broadcast_confirm_keyboard()
    )

@dp.message(Command("testbutton"))
async def test_button(message: Message):
    """Тестовая команда для проверки кнопки"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    # Создаем кнопку
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔗 ТЕСТОВАЯ КНОПКА", url="https://t.me/telegram")]
        ]
    )
    
    # Отправляем сообщение с кнопкой
    await message.answer(
        "Это тестовое сообщение с кнопкой!\n\nЕсли вы видите кнопку ниже - всё работает ✅",
        reply_markup=keyboard
    )
    
    
def create_broadcast_keyboard(button_text: str = None, button_url: str = None):
    """Создание клавиатуры для рассылки с кнопкой"""
    if not button_text or not button_url:
        return None
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=button_text, url=button_url)]
        ]
    )
    return keyboard

@dp.message(AdminStates.broadcast_confirm)
async def broadcast_confirm(message: Message, state: FSMContext):
    """Подтверждение отправки рассылки"""
    if message.text == "❌ ОТМЕНИТЬ":
        await state.clear()
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=keyboards.admin_menu())
        return
    
    if message.text == "✅ ОТПРАВИТЬ РАССЫЛКУ":
        data = await state.get_data()
        broadcast = data.get('broadcast', BroadcastData())
        users = helper.get_user_ids()
        
        sent = 0
        failed = 0
        
        # СОЗДАЕМ КНОПКУ если есть текст и ссылка
        reply_markup = None
        if broadcast.button_text and broadcast.button_url:
            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            # Создаем клавиатуру с одной кнопкой
            keyboard = [
                [InlineKeyboardButton(text=broadcast.button_text, url=broadcast.button_url)]
            ]
            reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard)
            
            # Логируем для отладки
            logger.info(f"Создана кнопка: {broadcast.button_text} - {broadcast.button_url}")
        
        # Отправляем каждому пользователю
        for user_id in users:
            try:
                if broadcast.type == 'text':
                    await bot.send_message(
                        chat_id=user_id,
                        text=broadcast.content,
                        parse_mode="HTML",
                        reply_markup=reply_markup  # Кнопка добавляется сюда
                    )
                elif broadcast.type == 'photo':
                    await bot.send_photo(
                        chat_id=user_id,
                        photo=broadcast.content,
                        caption=broadcast.caption,
                        parse_mode="HTML",
                        reply_markup=reply_markup  # Кнопка добавляется сюда
                    )
                elif broadcast.type == 'video':
                    await bot.send_video(
                        chat_id=user_id,
                        video=broadcast.content,
                        caption=broadcast.caption,
                        parse_mode="HTML",
                        reply_markup=reply_markup  # Кнопка добавляется сюда
                    )
                elif broadcast.type == 'document':
                    await bot.send_document(
                        chat_id=user_id,
                        document=broadcast.content,
                        caption=broadcast.caption,
                        parse_mode="HTML",
                        reply_markup=reply_markup  # Кнопка добавляется сюда
                    )
                elif broadcast.type == 'voice':
                    await bot.send_voice(
                        chat_id=user_id,
                        voice=broadcast.content,
                        caption=broadcast.caption,
                        parse_mode="HTML",
                        reply_markup=reply_markup  # Кнопка добавляется сюда
                    )
                sent += 1
                logger.info(f"Отправлено пользователю {user_id}")
            except Exception as e:
                logger.error(f"Ошибка отправки пользователю {user_id}: {e}")
                failed += 1
        
        # Сохраняем рассылку в историю
        broadcast_dict = {
            'type': broadcast.type,
            'content': broadcast.content,
            'caption': broadcast.caption,
            'button_text': broadcast.button_text,
            'button_url': broadcast.button_url,
            'sent_count': sent,
            'failed_count': failed,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        helper.save_broadcast(broadcast_dict)
        
        # Отправляем отчет админу
        report = f"✅ <b>Рассылка завершена!</b>\n\n"
        report += f"📨 Отправлено: <b>{sent}</b>\n"
        report += f"❌ Ошибок: <b>{failed}</b>\n"
        
        if broadcast.button_text:
            report += f"\n🔘 <b>Кнопка:</b> {broadcast.button_text}\n"
            report += f"🔗 <b>Ссылка:</b> {broadcast.button_url}"
        else:
            report += f"\n🔘 <b>Кнопка:</b> не добавлена"
        
        await message.answer(
            report,
            parse_mode="HTML",
            reply_markup=keyboards.admin_menu()
        )
        
        await state.clear()

# ========== СТАТИСТИКА ==========

@dp.message(F.text == "📊 СТАТИСТИКА")
async def show_statistics(message: Message):
    """Показать статистику бота"""
    if message.from_user.id not in ADMINS:
        return
    
    stats = helper.get_statistics()
    
    stat_text = (
        "📊 <b>СТАТИСТИКА БОТА</b>\n\n"
        f"👥 Пользователей: <b>{stats['users_count']}</b>\n"
        f"🌟 Спонсоров: <b>{stats['sponsors_count']}</b>\n"
        f"📢 Рассылок: <b>{stats['broadcasts_count']}</b>\n\n"
    )
    
    if stats['sponsors_list']:
        stat_text += "📋 <b>Список спонсоров:</b>\n"
        for s in stats['sponsors_list']:
            stat_text += f"• {s}\n"
    
    if stats['users_list']:
        stat_text += "\n📋 <b>Последние пользователи:</b>\n"
        for u in stats['users_list'][-5:]:  # Показываем последних 5
            stat_text += f"• {u}\n"
    
    await message.answer(stat_text, parse_mode="HTML", reply_markup=keyboards.admin_menu())

# ========== ВЫХОД ИЗ АДМИНКИ ==========

@dp.message(F.text == "🚪 ВЫЙТИ ИЗ АДМИНКИ")
async def exit_admin(message: Message, state: FSMContext):
    """Выход из админ-панели"""
    if message.from_user.id not in ADMINS:
        return
    
    await state.clear()
    await message.answer(
        "👋 Вы вышли из админ-панели. Возврат в пользовательское меню.",
        reply_markup=keyboards.user_menu()
    )

# ========== ОБРАБОТКА НЕИЗВЕСТНЫХ КОМАНД ==========

@dp.message()
async def unknown_message(message: Message):
    """Обработка неизвестных команд"""
    is_subscribed = await check_user_subscription(message.from_user.id)
    if not is_subscribed:
        sponsors = helper.get_sponsors()
        await message.answer(
            "❌ Для доступа к функциям бота необходимо подписаться на спонсоров!",
            reply_markup=keyboards.sponsors_inline_keyboard(sponsors)
        )
    else:
        await message.answer(
            "Я вас не понимаю. Используйте кнопки меню!",
            reply_markup=keyboards.user_menu()
        )

# ========== ЗАПУСК БОТА ==========

async def main():
    """Главная функция запуска бота"""
    logger.info("🚀 Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())