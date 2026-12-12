import os
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class Order(StatesGroup):
    service = State()
    detail = State()
    budget = State()
    deadline = State()
    contact = State()
    confirm = State()


SERVICES = ["🌐 Сайт / лендинг", "🤖 Telegram-бот", "🎨 Дизайн", "💬 Другое"]
BUDGETS = ["до 5 000 ₽", "5 000 – 15 000 ₽", "15 000 – 40 000 ₽", "обсудим лично"]
DEADLINES = ["срочно (1–3 дня)", "неделя", "2 недели", "не горит"]


def kb(options):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=o)] for o in options],
        resize_keyboard=True,
    )


def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛒 Сделать заказ")],
            [KeyboardButton(text="💼 Услуги"), KeyboardButton(text="💰 Цены")],
            [KeyboardButton(text="❓ Частые вопросы")],
        ],
        resize_keyboard=True,
    )


SERVICES_TEXT = (
    "💼 <b>Услуги</b>\n\n"
    "🌐 <b>Сайт / лендинг</b> — от 15 000 ₽, 5–7 дней\n"
    "🤖 <b>Telegram-бот</b> — от 8 000 ₽, 3–5 дней\n"
    "🎨 <b>Дизайн</b> (логотип, стиль, обложки) — от 3 000 ₽, 1–3 дня\n\n"
    "Все проекты сдаются под ключ, неделя бесплатных правок."
)

PRICES_TEXT = (
    "💰 <b>Цены</b>\n\n"
    "🌐 Лендинг / сайт-визитка — <b>от 15 000 ₽</b>\n"
    "🤖 Telegram-бот под ключ — <b>от 8 000 ₽</b>\n"
    "🎨 Логотип + фирстиль — <b>от 3 000 ₽</b>\n\n"
    "Точную цену назову после короткого брифа — она фиксируется до начала работы."
)

FAQ_TEXT = (
    "❓ <b>Частые вопросы</b>\n\n"
    "<b>Как проходит работа?</b>\n"
    "Вы оставляете заявку → я задаю пару вопросов → фиксируем цену и срок → делаю и показываю результат → сдача + неделя правок.\n\n"
    "<b>Что нужно от меня?</b>\n"
    "Просто описание задачи и, по возможности, примеры того, что нравится.\n\n"
    "<b>Как оплачивать?</b>\n"
    "50% предоплата, 50% после сдачи."
)


@dp.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Я помощник студии AI.dev. Делаю сайты, Telegram-ботов и дизайн.\n"
        "Выбери пункт меню 👇",
        reply_markup=main_menu(),
    )


@dp.message(F.text == "💼 Услуги")
async def show_services(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(SERVICES_TEXT, reply_markup=main_menu())


@dp.message(F.text == "💰 Цены")
async def show_prices(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(PRICES_TEXT, reply_markup=main_menu())


@dp.message(F.text == "❓ Частые вопросы")
async def show_faq(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(FAQ_TEXT, reply_markup=main_menu())


@dp.message(F.text == "🛒 Сделать заказ")
async def start_order(message: Message, state: FSMContext):
    await state.set_state(Order.service)
    await message.answer(
        "Отлично! Давай оформим заявку.\n\n<b>Шаг 1 из 5.</b> Что нужно сделать?",
        reply_markup=kb(SERVICES),
    )


@dp.message(Order.service)
async def ask_detail(message: Message, state: FSMContext):
    await state.update_data(service=message.text)
    await state.set_state(Order.detail)
    await message.answer(
        "<b>Шаг 2 из 5.</b> Опиши задачу в свободной форме:\n"
        "что за бизнес/проект и что нужно получить.",
        reply_markup=ReplyKeyboardRemove(),
    )


@dp.message(Order.detail)
async def ask_budget(message: Message, state: FSMContext):
    await state.update_data(detail=message.text)
    await state.set_state(Order.budget)
    await message.answer("<b>Шаг 3 из 5.</b> Какой бюджет?", reply_markup=kb(BUDGETS))


@dp.message(Order.budget)
async def ask_deadline(message: Message, state: FSMContext):
    await state.update_data(budget=message.text)
    await state.set_state(Order.deadline)
    await message.answer("<b>Шаг 4 из 5.</b> Когда нужен результат?", reply_markup=kb(DEADLINES))


@dp.message(Order.deadline)
async def ask_contact(message: Message, state: FSMContext):
    await state.update_data(deadline=message.text)
    await state.set_state(Order.contact)
    await message.answer(
        "<b>Шаг 5 из 5.</b> Оставь контакт для связи: @username или телефон.",
        reply_markup=ReplyKeyboardRemove(),
    )


@dp.message(Order.contact)
async def confirm_order(message: Message, state: FSMContext):
    await state.update_data(contact=message.text)
    data = await state.get_data()
    await state.set_state(Order.confirm)
    await message.answer(
        "Проверь заявку:\n\n"
        f"🛒 <b>Услуга:</b> {data['service']}\n"
        f"📝 <b>Задача:</b> {data['detail']}\n"
        f"💰 <b>Бюджет:</b> {data['budget']}\n"
        f"⏰ <b>Срок:</b> {data['deadline']}\n"
        f"📞 <b>Контакт:</b> {message.text}\n\n"
        "Всё верно? Напиши <b>Да</b> — отправлю заявку, или <b>Нет</b> — начнём заново."
    )


@dp.message(Order.confirm, F.text.lower() == "да")
async def send_order(message: Message, state: FSMContext):
    data = await state.get_data()
    user = message.from_user
    await state.clear()
    await message.answer(
        "✅ Заявка отправлена! Я свяжусь с вами в ближайшее время.",
        reply_markup=main_menu(),
    )
    await bot.send_message(
        ADMIN_ID,
        "🆕 <b>Новая заявка!</b>\n\n"
        f"🛒 Услуга: {data['service']}\n"
        f"📝 Задача: {data['detail']}\n"
        f"💰 Бюджет: {data['budget']}\n"
        f"⏰ Срок: {data['deadline']}\n"
        f"📞 Контакт: {data['contact']}\n\n"
        f"👤 От: {user.full_name} "
        f"(@{user.username}, id <code>{user.id}</code>)",
    )


@dp.message(Order.confirm, F.text.lower() == "нет")
async def restart_order(message: Message, state: FSMContext):
    await state.set_state(Order.service)
    await message.answer(
        "Хорошо, начнём заново.\n\n<b>Шаг 1 из 5.</b> Что нужно сделать?",
        reply_markup=kb(SERVICES),
    )


@dp.message(Order.confirm)
async def confirm_hint(message: Message):
    await message.answer("Напиши <b>Да</b> или <b>Нет</b>.")


@dp.message()
async def fallback(message: Message, state: FSMContext):
    current = await state.get_state()
    if current is None:
        await message.answer(
            "Не понял 🙈 Выбери пункт меню или напиши «🛒 Сделать заказ».",
            reply_markup=main_menu(),
        )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
