import time
import threading
from datetime import datetime
from typing import List

from messageservice import MessageService
from chat_history_db import ChatHistoryDB
from sysprompts import KATEGORI_SINIFLANDIRICI_PROMPT, CATEGORY_QA_PROMPTS


class LocalChatService:
    def __init__(self, message_service: MessageService, db: ChatHistoryDB, chat_id: str = "local_user"):
        self.msg_service = message_service
        self.db = db
        self.chat_id = chat_id
        self.running = True

    def start_inactivity_monitor(self):
        def monitor():
            while self.running:
                time.sleep(300)
                try:
                    inactive_chats = self.db.get_inactive_chats(threshold_minutes=60)
                    for cid in inactive_chats:
                        self.send_reminder(cid)
                        self.db.mark_reminder_sent(cid)
                except Exception as e:
                    print(f"\n[InactivityMonitor] Hata: {e}")
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
        print("⏰ Inactivity monitor çalışıyor (5 dakikada bir kontrol)")

    def send_reminder(self, chat_id: str):
        reminder_text = "👋 Merhaba! 1 saatten fazla süredir yanıt bekliyorum. Yardımcı olabileceğim başka bir şey var mı?"
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"\n[SİSTEM - {timestamp}] {chat_id} için hatırlatma: {reminder_text}")
        self.db.save_message(chat_id, 'assistant', reminder_text)

    def chat_loop(self):
        print("=" * 60)
        print("💬 Yerel Sohbet Başlatıldı")
        print("Çıkmak için 'quit' veya 'exit' veya 'çıkış' yazın")
        print("=" * 60)

        self.start_inactivity_monitor()

        while self.running:
            try:
                user_input = input("\n👤 Sen: ").strip()

                if user_input.lower() in ["quit", "exit", "çıkış"]:
                    print("\n👋 Görüşmek üzere!")
                    self.running = False
                    break

                if not user_input:
                    continue

                self.db.save_message(self.chat_id, "user", user_input)

                raw_history = self.db.get_recent_messages(self.chat_id, limit=2)
                history_texts: List[str] = [m["content"] for m in raw_history]

                reply = self.msg_service.process(
                    KATEGORI_SINIFLANDIRICI_PROMPT,
                    CATEGORY_QA_PROMPTS,
                    user_input,
                    history=history_texts
                )

                self.db.save_message(self.chat_id, "assistant", reply)

                print(f"\n🤖 Asistan: {reply}")

            except KeyboardInterrupt:
                print("\n\n👋 Görüşmek üzere!")
                self.running = False
                break
            except Exception as e:
                print(f"\n❌ Hata: {e}")
