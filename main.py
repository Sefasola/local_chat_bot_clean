import os
from messageservice import MessageService
from chat_history_db import ChatHistoryDB
from local_chat import LocalChatService

if __name__ == "__main__":
    msg_service = MessageService(
        base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
        api_key=os.getenv("LLM_API_KEY", "ollama")
    )

    db = ChatHistoryDB(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "chat_db"),
        user=os.getenv("DB_USER", "chat_user"),
        password=os.getenv("DB_PASSWORD", "chat_pass"),
        port=int(os.getenv("DB_PORT", "5432"))
    )

    chat = LocalChatService(
        message_service=msg_service,
        db=db,
        chat_id=os.getenv("CHAT_ID", "local_user_1")
    )

    try:
        chat.chat_loop()
    finally:
        db.close()
        print("\n✅ Veritabanı bağlantısı kapatıldı.")
