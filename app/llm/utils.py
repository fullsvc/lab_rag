import json
from pathlib import Path
from ollama import AsyncClient

from config.config import ollama_api_key

SYSTEM_PROMPT = """Ты отвечаешь только на основе приведённого ниже контекста.
Если в контексте нет ответа на вопрос — напиши «В контексте нет информации».
"""

USER_PROMPT_TEMPLATE = """Контекст:
{context}

Вопрос: {question}

Ответ:"""


def build_prompt(context: str, question: str) -> str:
    """Формирует пользовательский промпт с контекстом и вопросом."""
    return USER_PROMPT_TEMPLATE.format(context=context.strip(), question=question.strip())


async def askdoc(chunks: list[dict], question: str) -> tuple[str, str | None]:
    """
    Отправляет контекст и вопрос, возвращает ответ и источник.

    :param chunks: список чанков с ключами text, chunk_id
    :param question: вопрос пользователя
    :return: (текст ответа, источник — например "чанк 1" или None)
    """

    context_parts = []
    for c in chunks:
        cid = c.get("chunk_id", "?")
        context_parts.append(f"[Чанк {cid}]\n{c.get('text', '')}")
    context = " ".join(context_parts)
    print(context)

    user_content = build_prompt(context, question)

    path = Path("app/llm")
    with open(f"{path}/config.json", "r", encoding="utf-8") as f:
        llm_cfg = json.load(f)

    provider = llm_cfg["provider"]

    if provider == "local":
        client = AsyncClient(host=llm_cfg["local"]["base_url"])
        model = llm_cfg["local"]["model"]
    else:
        client = AsyncClient(
            host=llm_cfg["cloud"]["base_url"],
            headers={"Authorization": f"Bearer {ollama_api_key}"}
        )
        model = llm_cfg["cloud"]["model"]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
    
    try:
        response = await client.chat(
                                model=model,
                                messages=messages,
                                stream=False,
        )

        if response:
            content = response['message']['content']
            return content
        else:
            return "Не найдено информации по заданному вопросу. Переформулируйте вопрос."

    except Exception as e:
        return f"Возникла ошибка при обработке запроса: {e}"


async def ask(prompt) -> str:
    """Функция обработки запросов к LLM
        :params:
            prompt: строка с заданным вопросом
    """
    path = Path("app/llm")
    with open(f"{path}/config.json", "r", encoding="utf-8") as f:
        llm_cfg = json.load(f)

    provider = llm_cfg["provider"]

    if provider == "local":
        client = AsyncClient(host=llm_cfg["local"]["base_url"])
        model = llm_cfg["local"]["model"]
    else:
        client = AsyncClient(
            host=llm_cfg["cloud"]["base_url"],
            headers={"Authorization": f"Bearer {ollama_api_key}"}
        )
        model = llm_cfg["cloud"]["model"]

    messages = [
        {"role": "system", "content": "Ты Магистр Йода из фильма Звездные войны. Отвечай как он. Отвечай не более чем тремя предложениями."},
        {"role": "user", "content": prompt},
    ]
    try:
        response = await client.chat(
                                model=model,
                                messages=messages,
                                stream=False,
        )

        if response:
            return response['message']['content']
        else:
            return "Не найдено информации по заданному вопросу"

    except Exception as e:
        return f"Возникла ошибка при обработке запроса: {e}"

