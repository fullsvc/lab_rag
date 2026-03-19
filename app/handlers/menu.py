import logging
from aiogram import Router, types, F
from app.keyboards.reply import main_menu_keyboard
from app.services.text_buttons import FAQ_BUTTON_TEXT, ABOUT_BUTTON_TEXT, LAST_BUTTON_TEXT
from aiogram.filters import Command
from app.services.utils import get_message


logging.basicConfig(level=logging.INFO)


router = Router()


@router.message(F.text == FAQ_BUTTON_TEXT)
async def on_faq_button(message: types.Message):
        await message.reply(f"Частозадаваемые вопросы", reply_markup=main_menu_keyboard)

@router.message(F.text == ABOUT_BUTTON_TEXT)
async def on_about_button(message: types.Message):
        await message.reply(f"Информация о нас", reply_markup=main_menu_keyboard)

@router.message(Command("last"))
@router.message(F.text == LAST_BUTTON_TEXT)
async def command_last(message: types.Message):
    person_tg_id = message.from_user.id
    messages = get_message(user_tg_id=person_tg_id)
    await message.reply(f"Пять твоих последних сообщений:\n\n{messages}", reply_markup=main_menu_keyboard)

