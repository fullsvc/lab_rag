import logging

from aiogram import Router, types, F

from app.keyboards.reply import main_menu_keyboard
from app.services.utils import add_message_to_db


logging.basicConfig(level=logging.INFO)

router = Router()


@router.message(F.text)
async def echo(message: types.Message):

    message_data = {
            "person_tg_id": message.from_user.id,
            "person_message": message.text
            
    }
    
    add_message_to_db(message_data=message_data)
    await message.reply(f"Ты написал {message.text}", reply_markup=main_menu_keyboard)

