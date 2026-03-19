import logging

from app.db.session import SessionLocal
from app.models.users import User
from app.models.messages import Message

def check_user(user_data) -> None:
    """Проверяет наличие пользователя в БД и создает его, если отсутствует
        :params:
            user_data: словарь с данными пользователя
                person_tg_id: telegram id пользователя
                person_name: имя пользователя
                person_city: городом проживания
    """
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(tg_id=user_data["person_tg_id"]).first()

        if user:
            """ Update User"""
            if user.name != user_data["person_name"]:
                user.name = user_data["person_name"] 
            if user.city != user_data["person_city"]:
                user.city = user_data["person_city"] 
            session.commit()
            session.refresh(user)

        else:
            new_user = User(
                tg_id=user_data["person_tg_id"],
                name=user_data["person_name"],
                city=user_data["person_city"]
            )

            session.add(new_user)
            session.commit()

            session.refresh(new_user)

    except Exception as error:
        logging.warning("При проверке данных пользователя возникла ошибка: {error}")

    finally:
        session.close()


def add_message_to_db(message_data) -> None:
    """Добавляет сообщения пользователя в БД. При отсутствии пользователя создает его в БД
        :params:
            message_data: словарь с данными о сообщении
                person_tg_id: telegram id пользователя
                person_message: текст сообщения
    """
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(tg_id=message_data["person_tg_id"]).first()

        if user:
            """ Add Message"""
            new_message = Message(
                user_id=user.id,
                text=message_data["person_message"]
            )
            session.add(new_message)
            session.commit()
            session.refresh(new_message)

        else:
            """ Add User"""
            new_user = User(tg_id=message_data["person_tg_id"])

            session.add(new_user)
            session.commit()
            session.refresh(new_user)

            """ Add Message"""
            new_message = Message(
                user_id=user.id,
                text=message_data["person_message"]
            )

            session.add(new_message)
            session.commit()
            session.refresh(new_message)

    except Exception as error:
        logging.warning("Возникла ошибка при сохранении сообщения пользователя в БД: {error}")    

    finally:
        session.close()


def get_message(user_tg_id) -> list:
    """Получает последние сообщения пользователя
        :params:
            user_tg_id: Telegram ID пользователя
    """
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(tg_id=user_tg_id).first()

        if user:
            user_id = user.id
            messages = session.query(Message).filter_by(user_id=user_id).order_by(Message.created_at.desc()).limit(5)
            msg_list = "\n".join([msg.text for msg in messages] if messages else "Ты не написал еще ни одного сообщения")
            
        else:
            msg_list = "Ты не написал еще ни одного сообщения"
    
    except Exception as error:
        msg_list = f"Возникла непредвиденная ошибка при запросе истории сообщений: {error}"

    finally:
        session.close()

    return msg_list


    
    
    