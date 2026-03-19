from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.llm.utils import ask, askdoc
from app.llm.vector_search import search


router = Router()


@router.message(Command("askdoc"))
async def ask_handler(message: Message) -> None:
    text = message.text.replace("/askdoc", "").strip()

    if not text:
        await message.answer("Задай вопрос для поиска по дукументам в формате '/askdoc <вопрос>'?")
        return

    await message.answer(f"Готовлю ответ на вопрос «{text}»...")
    chunks, no_answer = search(query=text)
    if no_answer:
        print("Нет релевантного ответа (низкий score или пусто).")

    answer = await askdoc(chunks=chunks, question=text)
    await message.answer(str(answer))

@router.message(Command("ask"))
async def ask_handler(message: Message) -> None:
    text = message.text.replace("/ask", "").strip()

    if not text:
        await message.answer("Задай вопрос ИИ в формате '/ask <вопрос>'?")
        return

    await message.answer(f"Готовлю ответ на вопрос «{text}»...")

    answer = await ask(text)
    await message.answer(answer)
