from config.config import CHUNK_SEPARATOR, CHUNK_SIZE



def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    separator: str | None = CHUNK_SEPARATOR,
) -> list[dict]:
    """
    Разбивает текст на чанки.
    
    :params:
        :text: исходный текст (или содержимое файла)
        :chunk_size: максимальный размер чанка в символах
        :separator: разделитель (абзац "\\n\\n", предложение ". "; None — только по размеру)
    :return: список словарей с ключами text, chunk_id для каждого чанка
    """
    if not text or not text.strip():
        return "Не найден текст для поиска"

    parts = text.split(separator)
    chunks: list[dict] = []
    current: list[str] = []
    current_len = 0

    for part in parts:
        part = part.strip()
        if not part:
            continue
        # Длина части с учётом разделителя при склейке (между current и part будет separator)
        part_len = len(part) + (len(separator) if current else 0)
        if current and (current_len + part_len <= chunk_size):
            current.append(part)
            current_len += part_len
        else:
            if current:
                chunk_text_val = separator.join(current).strip()
                if chunk_text_val:
                    chunks.append({
                        "text": chunk_text_val,
                        "chunk_id": len(chunks) + 1,
                    })
                current = []
                current_len = 0
            if len(part) > chunk_size:
                # Крупная часть — режем по размеру (граница по символам)
                for i in range(0, len(part), chunk_size):
                    sub = part[i : i + chunk_size]
                    if sub.strip():
                        chunks.append({
                            "text": sub.strip(),
                            "chunk_id": len(chunks) + 1,
                        })
            else:
                current = [part]
                current_len = len(part)

    if current:
        chunk_text_val = separator.join(current).strip()
        if chunk_text_val:
            chunks.append({
                "text": chunk_text_val,
                "chunk_id": len(chunks) + 1,
            })

    return chunks

def chunk_file(
    path: str,
    chunk_size: int = CHUNK_SIZE,
    separator: str | None = CHUNK_SEPARATOR,
    encoding: str = "utf-8",
) -> list[dict]:
    """
    Читает файл и разбивает его на чанки.
    :params:
        :path: путь к файлу
        :chunk_size: максимальный размер чанка
        :separator: разделитель
        :encoding: кодировка файла
    :return: список чанков с text и chunk_id
    """
    try:
        with open(path, encoding=encoding) as f:
            text = f.read()
        return chunk_text(text=text, chunk_size=chunk_size, separator=separator)
    except FileNotFoundError as e:
        return f"Проверьте путь к файлу {e}"