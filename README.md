# Lokal Chat Bot (PostgreSQL + OpenAI-Compatible LLM)

Bu proje, mevcut Telegram tabanlı yapıyı terminal tabanlı hale getirir ve sohbet geçmişini PostgreSQL veritabanında saklar.  
Mesajlar önce iş alanına göre sınıflandırılır, sonra ilgili kategoriye özel cevaplar üretilir.  
Varsayılan kurulumda LLM olarak Ollama üzerinden `llama3.2` kullanılır; OpenAI uyumlu başka endpoint’ler ile de çalışacak şekilde tasarlanmıştır.

---

## 1. Özellikler

- Terminal tabanlı etkileşim (`LocalChatService`)
- Mesaj geçmişi PostgreSQL üzerinde kalıcı olarak saklanır (`chat_history` tablosu)
- İki aşamalı LLM akışı (`MessageService`):
  - KATEGORI_SINIFLANDIRICI_PROMPT ile kategorilendirme
  - CATEGORY_QA_PROMPTS ile kategoriye özel yanıt üretimi
- “devam_sorusu” tipinde geçmiş soru-cevap bağlamını kullanma
- Inactivity monitor:
  - Son mesaj asistan tarafından gönderildiyse
  - Kullanıcı 60 dakika cevap vermezse
  - Otomatik hatırlatma mesajı üretir ve `reminder_status` tablosuna işler
- OpenAI-compatible endpoint desteği:
  - Varsayılan: Ollama (`http://localhost:11434/v1`, `llama3.2`)
  - İstenirse `.env` üzerinden OpenAI veya başka bir uyumlu servis ile değiştirilebilir

---

## 2. Proje Yapısı

```text
local_chat_bot/
  main.py
  local_chat.py
  messageservice.py
  chat_history_db.py
  sysprompts.py
  README.md
  .env.example
