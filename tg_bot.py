import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBAPP_URL = os.environ["WEBAPP_URL"]

dp = Dispatcher()


def inline_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Открыть приложение",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ]
    )


def reply_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Меню"), KeyboardButton(text="О боте")],
            [KeyboardButton(text="Приложение", web_app=WebAppInfo(url=WEBAPP_URL))],
        ],
        resize_keyboard=True,
    )


@dp.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Готово. Выбери раздел в меню или открой приложение.",
        reply_markup=reply_menu(),
    )
    await message.answer("Быстрый запуск:", reply_markup=inline_menu())


@dp.message(lambda m: m.text == "Меню")
async def on_menu(message: Message) -> None:
    await message.answer("Главное меню:", reply_markup=inline_menu())


@dp.message(lambda m: m.text == "О боте")
async def on_about(message: Message) -> None:
    await message.answer("Личный бот и Mini App с проверкой сессии.")


async def main() -> None:
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())