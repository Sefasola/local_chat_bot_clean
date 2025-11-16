from chat_history_db import ChatHistoryDB
import os

if __name__ == "__main__":
    db = ChatHistoryDB(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "chat_db"),
        user=os.getenv("DB_USER", "chat_user"),
        password=os.getenv("DB_PASSWORD", "chat_pass"),
        port=int(os.getenv("DB_PORT", "5432"))
    )
    
    chats = db.get_inactive_chats(threshold_minutes=60)
    print("İnaktif sohbetler:", chats)
    
    db.close()


