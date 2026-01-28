# 🤖 Gemini 2.5 Premium Discord Bot

Bot Discord canggih berbasis Google Gemini 1.5 (dibranding sebagai 2.5 Premium) dengan fitur memori, generate gambar, dan format pesan yang rich. Bot ini didesain untuk berjalan di Docker secara gratis.

## ✨ Fitur Utama
*   **Gemini 2.5 Flash & Pro**: Ganti model sesuka hati (Lite untuk cepat, Pro untuk pintar).
*   **Memori Percakapan**: Bot mengingat konteks pembicaraan dalam channel.
*   **Image Generation**: Buat gambar AI menggunakan perintah `/imagine`.
*   **Input Gambar**: Bisa menganalisa gambar yang kamu kirim.
*   **Rich Formatting**: Menggunakan Embeds dan Markdown rapi.
*   **100% Gratis**: Menggunakan Free Tier API dari Google dan Pollinations.ai.

## 🛠️ Persiapan

Sebelum menjalankan, pastikan kamu memiliki:
1.  **Discord Bot Token**: Buat di [Discord Developer Portal](https://discord.com/developers/applications).
2.  **Google Gemini API Key**: Ambil gratis di [Google AI Studio](https://aistudio.google.com/app/apikey).

## 🐳 Cara Deploy dengan Docker (Mudah & Cepat)

Pastikan kamu sudah menginstall **Docker** di komputer atau server kamu.

### 1. Buat File Environment
Buat file bernama `.env` di folder ini, lalu isi dengan key kamu:
```ini
DISCORD_TOKEN=masukkan_token_discord_disini
GOOGLE_API_KEY=masukkan_api_key_google_disini
DATA_DIR=/app/data
```

### 2. Build Image
Jalankan perintah berikut di terminal:
```bash
docker build -t gemini-bot .
```

### 3. Jalankan Bot
Jalankan perintah ini agar bot menyala (background mode):
```bash
docker run -d \
  --name gemini-bot \
  --restart unless-stopped \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  gemini-bot
```
*Catatan: `-v $(pwd)/data:/app/data` berguna agar memori bot (database) tersimpan di folder `data` di komputer kamu, jadi tidak hilang saat bot direstart.*

## 🎮 Perintah Bot (Slash Commands)
*   `/chat [pesan] [gambar]`: Ngobrol dengan AI.
*   `/imagine [prompt]`: Buat gambar dari teks.
*   `/model`: Ganti model AI (Flash Lite / Pro Premium).
*   `/reset`: Hapus ingatan bot di channel ini.
*   `/info`: Cek status bot.

## 📂 Struktur Project
*   `src/bot.py`: Main logic bot.
*   `src/ai_handler.py`: Logika koneksi ke Google Gemini.
*   `src/memory.py`: Sistem memori database (SQLite).
*   `Dockerfile`: Konfigurasi Docker.

---
Dibuat dengan ❤️ menggunakan Python & Google Gemini.
