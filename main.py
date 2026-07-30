import asyncio
import json
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
import os

# === НАСТРОЙКИ ===
BOT_TOKEN = "8675200611:AAGwomTbH3_UJ9uqwSMf8nMQgzL0ucLoUtI"
CHAT_LINK = "https://t.me/+sYPwYJ11CEc1OTky"
PASS_SCORE = 8
TOTAL_QUESTIONS = 10

# ⚠️ ВАШ TELEGRAM ID (для уведомлений)
ADMIN_ID = 820678695

# === ТЕОРИЯ ПО НАПРАВЛЕНИЯМ ===
THEORY = {
    "мебель": {
        "name": "🪑 Фотофиксация мебели",
        "text": (
            "📖 ТЕОРИЯ: Фотофиксация мебели\n\n"
            "1️⃣ Ориентация — ТОЛЬКО горизонтальная (альбомная)\n"
            "2️⃣ Фокус чёткий — видны ножки, сиденья, спинки\n"
            "3️⃣ В кадре НЕ должно быть гостей и личных вещей\n"
            "4️⃣ Каждую группу снимать под углом 45°\n"
            "5️⃣ Все стулья в группе должны быть видны (не перекрывать друг друга)\n"
            "6️⃣ Длинные ряды (20+) делить на 2–3 кадра с перекрытием\n"
            "7️⃣ Обязательно снять общий план зоны с двух противоположных точек"
        )
    },
    "кейтеринг": {
        "name": "🍽️ Фотофиксация кейтеринга",
        "text": (
            "📖 ТЕОРИЯ: Фотофиксация кейтеринга\n\n"
            "1️⃣ Ориентация — ТОЛЬКО горизонтальная\n"
            "2️⃣ Фокус чёткий — читаемые блюда и маркировка\n"
            "3️⃣ Освещение достаточное — без тёмных теней\n"
            "4️⃣ 4 этапа: приёмка → размещение → раздача → потребление\n"
            "5️⃣ Приёмка — снять маркировку и упаковку\n"
            "6️⃣ Размещение — общий план линии раздачи + крупно каждую зону\n"
            "7️⃣ Раздача — участники наполняют тарелки\n"
            "8️⃣ Потребление — участники едят за столами с заполненными тарелками"
        )
    },
    "звук_свет": {
        "name": "🔊 Фотофиксация звука/света",
        "text": (
            "📖 ТЕОРИЯ: Фотофиксация звукового и светового оборудования\n\n"
            "1️⃣ Ориентация — ТОЛЬКО горизонтальная\n"
            "2️⃣ Фокус чёткий — читаемые надписи на корпусе\n"
            "3️⃣ Освещение достаточное — видны кнопки и разъёмы\n"
            "4️⃣ 4 этапа: общий вид → серийный номер → коммутация → контекст\n"
            "5️⃣ Общий вид — марка и модель (60–70% кадра)\n"
            "6️⃣ Серийный номер (S/N) — крупным планом, чётко\n"
            "7️⃣ Коммутация — видны подключения и индикаторы\n"
            "8️⃣ Для микшеров — снимать сверху-под углом, видны фейдеры"
        )
    },
    "декор": {
        "name": "🎨 Фотофиксация декора",
        "text": (
            "📖 ТЕОРИЯ: Фотофиксация декора\n\n"
            "1️⃣ Ориентация — ТОЛЬКО горизонтальная\n"
            "2️⃣ Снимать с двух противоположных точек (вход и глубина)\n"
            "3️⃣ Упаковка — общий план + маркировка крупно\n"
            "4️⃣ Распаковка — последовательно: закрыто → открыто → элемент\n"
            "5️⃣ Монтаж — в кадре ОБЯЗАТЕЛЬНО люди, выполняющие работу\n"
            "6️⃣ Снимать процесс: сверление, подъём, выравнивание, закручивание\n"
            "7️⃣ Промежуточные этапы — после каждого логического завершения"
        )
    },
    "мастер_класс": {
        "name": "🛠️ Фотофиксация мастер-классов",
        "text": (
            "📖 ТЕОРИЯ: Фотофиксация мастер-класса\n\n"
            "1️⃣ Ориентация — ТОЛЬКО горизонтальная\n"
            "2️⃣ Фокус чёткий — читаемая маркировка, видимое количество\n"
            "3️⃣ 4 этапа: маркировка → разложенный материал → процесс → качество\n"
            "4️⃣ Маркировка — артикул, штрихкод каждого типа материала\n"
            "5️⃣ Разложенный материал — общий план, видно количество\n"
            "6️⃣ Процесс — руки участников и мастера в работе с материалами\n"
            "7️⃣ Мастер (ведущий) — 3 кадра: до, во время, после"
        )
    },
    "ведущие": {
        "name": "🎤 Фотофиксация ведущих/артистов",
        "text": (
            "📖 ТЕОРИЯ: Фотофиксация ведущих, артистов, диджеев\n\n"
            "1️⃣ Ориентация — ТОЛЬКО горизонтальная\n"
            "2️⃣ Фокус чёткий — лицо узнаваемо\n"
            "3️⃣ 3 кадра за смену: до, во время, после\n"
            "4️⃣ ДО — подготовка: лицо узнаваемо, локация, без гостей\n"
            "5️⃣ ВО ВРЕМЯ — активная фаза: взаимодействие с аудиторией\n"
            "6️⃣ ПОСЛЕ — завершение: лицо узнаваемо, локация\n"
            "7️⃣ Для диджеев — крупно руки на пульте, видны индикаторы"
        )
    }
}

# === ЗАГРУЗКА ВОПРОСОВ ===
with open("questions.json", "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

# === ЛОГИРОВАНИЕ ===
logging.basicConfig(level=logging.INFO)

# === ИНИЦИАЛИЗАЦИЯ ===
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# === СОСТОЯНИЯ ===
class UserState(StatesGroup):
    choosing_direction = State()
    viewing_theory = State()
    answering = State()

# === КЛАВИАТУРЫ ===
def main_menu():
    buttons = [
        [KeyboardButton(text="🔄 Выбрать направление")],
        [KeyboardButton(text="📋 Условия работы")]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

def directions_keyboard():
    buttons = [
        [KeyboardButton(text="🪑 Мебель")],
        [KeyboardButton(text="🍽️ Кейтеринг")],
        [KeyboardButton(text="🔊 Звук/свет")],
        [KeyboardButton(text="🎨 Декор")],
        [KeyboardButton(text="🛠️ Мастер-класс")],
        [KeyboardButton(text="🎤 Ведущие/артисты")],
        [KeyboardButton(text="◀️ В главное меню")]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

def theory_menu(direction):
    buttons = [
        [KeyboardButton(text="📖 Повторить теорию")],
        [KeyboardButton(text="🚀 Начать тест")],
        [KeyboardButton(text="◀️ Выбрать другое направление")]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

def test_menu():
    buttons = [
        [KeyboardButton(text="📖 Повторить теорию")],
        [KeyboardButton(text="◀️ Выбрать другое направление")]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

# === ОТПРАВКА УВЕДОМЛЕНИЯ АДМИНУ ===
async def send_notification(user, direction, correct, total, passed):
    direction_name = THEORY[direction]["name"]
    status = "✅ ПРОШЁЛ" if passed else "❌ НЕ ПРОШЁЛ"
    
    text = (
        f"📊 **Новый результат теста!**\n\n"
        f"👤 **Пользователь:** {user.first_name}\n"
        f"🆔 **Username:** @{user.username or 'не указан'}\n"
        f"🆔 **ID:** `{user.id}`\n"
        f"📂 **Направление:** {direction_name}\n"
        f"📝 **Результат:** {correct}/{total}\n"
        f"📌 **Статус:** {status}"
    )
    
    try:
        await bot.send_message(chat_id=ADMIN_ID, text=text, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"Не удалось отправить уведомление: {e}")

# === КОМАНДА /START ===
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    user_name = message.from_user.first_name
    welcome_text = (
        f"👋 Привет, {user_name}!\n\n"
        "Добро пожаловать в бот для фотофиксаторов.\n\n"
        "📌 Что нужно сделать:\n"
        "1. Выбери направление\n"
        "2. Изучи краткую теорию\n"
        "3. Пройди тест из 10 вопросов\n"
        "4. Получи ссылку на общий чат\n\n"
        "Для успешного прохождения нужно ответить правильно на 8 вопросов."
    )
    await message.answer(welcome_text, reply_markup=main_menu())

# === УСЛОВИЯ РАБОТЫ ===
@dp.message(F.text == "📋 Условия работы")
async def show_conditions(message: types.Message):
    conditions = (
        "📋 **Условия работы фотофиксатора:**\n\n"
        "✅ Фиксация объектов по заданному маршруту\n"
        "✅ Ежедневный отчет в общий чат\n"
        "✅ Использование приложения для геолокации\n"
        "✅ Обработка фото в течение 2 часов\n"
        "✅ Соблюдение сроков сдачи материалов\n\n"
        "📌 После ознакомления перейди в 'Выбрать направление'"
    )
    await message.answer(conditions, parse_mode="Markdown")

# === ВЫБОР НАПРАВЛЕНИЯ ===
@dp.message(F.text == "🔄 Выбрать направление")
async def choose_direction(message: types.Message, state: FSMContext):
    await state.set_state(UserState.choosing_direction)
    await state.update_data(direction=None)
    
    text = "📌 Выбери направление, по которому хочешь пройти обучение и тест:"
    await message.answer(text, reply_markup=directions_keyboard())

# === ОБРАБОТКА ВЫБОРА НАПРАВЛЕНИЯ ===
@dp.message(UserState.choosing_direction, F.text.in_(["🪑 Мебель", "🍽️ Кейтеринг", "🔊 Звук/свет", "🎨 Декор", "🛠️ Мастер-класс", "🎤 Ведущие/артисты"]))
async def direction_selected(message: types.Message, state: FSMContext):
    direction_map = {
        "🪑 Мебель": "мебель",
        "🍽️ Кейтеринг": "кейтеринг",
        "🔊 Звук/свет": "звук_свет",
        "🎨 Декор": "декор",
        "🛠️ Мастер-класс": "мастер_класс",
        "🎤 Ведущие/артисты": "ведущие"
    }
    
    direction_key = direction_map[message.text]
    await state.update_data(direction=direction_key)
    await state.set_state(UserState.viewing_theory)
    
    theory_text = THEORY[direction_key]["text"]
    
    await message.answer(
        f"📚 Ты выбрал: {THEORY[direction_key]['name']}\n\n"
        f"{theory_text}\n\n"
        "✅ Внимательно изучи теорию, затем нажми '🚀 Начать тест'",
        reply_markup=theory_menu(direction_key)
    )

# === ПОВТОРИТЬ ТЕОРИЮ ===
@dp.message(F.text == "📖 Повторить теорию")
async def repeat_theory(message: types.Message, state: FSMContext):
    data = await state.get_data()
    direction = data.get("direction")
    
    if not direction or direction not in THEORY:
        await message.answer("⚠️ Сначала выбери направление в главном меню.")
        return
    
    theory_text = THEORY[direction]["text"]
    await message.answer(
        f"📖 Повтор теории:\n\n{theory_text}\n\n"
        "✅ После повторения нажми '🚀 Начать тест'",
        reply_markup=theory_menu(direction)
    )

# === СТАРТ ТЕСТА ===
@dp.message(F.text == "🚀 Начать тест")
async def start_test(message: types.Message, state: FSMContext):
    data = await state.get_data()
    direction = data.get("direction")
    
    if not direction or direction not in QUESTIONS:
        await message.answer("⚠️ Сначала выбери направление в главном меню.")
        return
    
    await state.set_state(UserState.answering)
    await state.update_data(current=0, correct=0)
    
    await message.answer(
        f"🧠 Начинаем тест по направлению: {THEORY[direction]['name']}\n"
        "Внимательно читай вопросы и выбирай ответ кнопками.\n\n"
        "❗ Вопрос №1:",
        reply_markup=test_menu()
    )
    await send_question(message, state)

async def send_question(message: types.Message, state: FSMContext):
    data_state = await state.get_data()
    current = data_state.get("current", 0)
    direction = data_state.get("direction")
    
    questions = QUESTIONS[direction]
    
    if current >= len(questions):
        await finish_test(message, state)
        return
    
    question_data = questions[current]
    text = f"{current + 1}. {question_data['text']}"
    
    buttons = [
        [InlineKeyboardButton(text=opt, callback_data=f"ans_{current}_{i}")]
        for i, opt in enumerate(question_data["options"])
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await message.answer(text, reply_markup=keyboard)

# === ОБРАБОТКА ОТВЕТОВ ===
@dp.callback_query(F.data.startswith("ans_"))
async def handle_answer(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    
    _, question_idx, answer_idx = callback.data.split("_")
    question_idx = int(question_idx)
    answer_idx = int(answer_idx)
    
    data_state = await state.get_data()
    current = data_state.get("current", 0)
    correct = data_state.get("correct", 0)
    direction = data_state.get("direction")
    
    if question_idx != current:
        await callback.message.answer("⏳ Ответь на текущий вопрос!")
        return
    
    questions = QUESTIONS[direction]
    question_data = questions[question_idx]
    is_correct = (answer_idx == question_data["correct"])
    
    if is_correct:
        correct += 1
        await callback.message.answer("✅ Правильно!")
    else:
        await callback.message.answer(f"❌ Неправильно. Правильный ответ: {question_data['options'][question_data['correct']]}")
    
    new_current = current + 1
    await state.update_data(current=new_current, correct=correct)
    
    if new_current >= len(questions):
        await finish_test(callback.message, state)
    else:
        await send_question(callback.message, state)

# === ФИНИШ ТЕСТА ===
async def finish_test(message: types.Message, state: FSMContext):
    data_state = await state.get_data()
    correct = data_state.get("correct", 0)
    direction = data_state.get("direction")
    total = len(QUESTIONS[direction])
    
    # Логируем в файл
    user_info = f"{message.from_user.id} | @{message.from_user.username or 'нет'} | {message.from_user.first_name}"
    log_entry = f"{datetime.now()} | {user_info} | {direction} | {correct}/{total}\n"
    with open("results.log", "a", encoding="utf-8") as log:
        log.write(log_entry)
    
    # Отправляем уведомление админу (ВАМ!)
    passed = correct >= PASS_SCORE
    await send_notification(message.from_user, direction, correct, total, passed)
    
    await state.set_state(UserState.choosing_direction)
    
    if passed:
        result_text = (
            f"🎉 Поздравляю!\n\n"
            f"Ты ответил правильно на {correct} из {total} вопросов.\n"
            f"Ты успешно прошел тест! 🥳\n\n"
            f"📌 Вступай в общий чат по ссылке:\n{CHAT_LINK}\n\n"
            f"Бот уже будет ждать тебя там!"
        )
        await message.answer(result_text, reply_markup=main_menu())
    else:
        result_text = (
            f"😔 К сожалению, ты ответил правильно на {correct} из {total}.\n"
            f"Для прохождения нужно {PASS_SCORE} правильных ответов.\n\n"
            f"📖 Повтори теорию и попробуй еще раз!"
        )
        await message.answer(result_text, reply_markup=test_menu())

# === ВЫБОР ДРУГОГО НАПРАВЛЕНИЯ ===
@dp.message(F.text == "◀️ Выбрать другое направление")
async def choose_another(message: types.Message, state: FSMContext):
    await state.set_state(UserState.choosing_direction)
    await state.update_data(direction=None)
    
    text = "📌 Выбери другое направление:"
    await message.answer(text, reply_markup=directions_keyboard())

# === В ГЛАВНОЕ МЕНЮ ===
@dp.message(F.text == "◀️ В главное меню")
async def back_to_main(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("🔙 Возврат в главное меню", reply_markup=main_menu())

# === ЗАПУСК ===
async def main():
    print("🤖 Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())