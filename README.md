# 🤖 Gemini 2.5 Discord Chatbot (Premium & Free)

Bot Discord canggih berbasis Google Gemini yang "dikemas" sebagai versi 2.5 dengan fitur Premium namun 100% Gratis. Mendukung percakapan natural, ingatan jangka panjang (memori), analisis gambar, dan generasi gambar.

## ✨ Fitur Utama

- **🧠 Multi-Model AI:**
  - **Gemini 2.5 Flash Lite:** Cepat, responsif, dan hemat sumber daya.
  - **Gemini 2.5 Premium Pro:** Lebih pintar, kreatif, dan mendalam.
- **🖼️ Image Generation:** Perintah `/imagine` untuk membuat gambar AI gratis berkualitas tinggi.
- **👀 Vision Capabilities:** Kirim gambar ke chat, dan AI bisa melihat serta menganalisanya.
- **💾 Long-term Memory:** Bot mengingat percakapan sebelumnya (disimpan di database SQLite lokal).
- **🐳 Docker Ready:** Siap deploy dimanapun dengan Docker (tanpa hosting berbayar, bisa di laptop sendiri).
- **🇮🇩 Bahasa Indonesia:** Dikonfigurasi khusus untuk merespons dalam Bahasa Indonesia yang luwes dan kaya.

## 🛠️ Persiapan (Prerequisites)

Sebelum menjalankan bot, Anda memerlukan dua hal (gratis):

1.  **Discord Bot Token:**
    - Buka [Discord Developer Portal](https://discord.com/developers/applications).
    - Buat aplikasi baru -> Bot -> Reset Token.
    - Pastikan mengaktifkan **Message Content Intent** di bagian settings Bot.
2.  **Google Gemini API Key:**
    - Buka [Google AI Studio](https://aistudio.google.com/app/apikey).
    - Buat API Key baru (Gratis).

## 🚀 Cara Menjalankan dengan Docker (Paling Mudah)

Anda tidak perlu menginstal Python jika menggunakan Docker.

1.  **Clone atau Download kode ini.**
2.  **Buat file `.env`**:
    Salin `.env.example` menjadi `.env` dan isi token Anda:
    ```bash
    cp .env.example .env
    # Edit file .env dan isi DISCORD_TOKEN serta GOOGLE_API_KEY
    ```
    Isi file `.env`:
    ```env
    DISCORD_TOKEN=token_discord_anda_disini
    GOOGLE_API_KEY=api_key_google_anda_disini
    ```
3.  **Jalankan Bot**:
    Buka terminal di folder project, lalu ketik:
    ```bash
    docker-compose up -d --build
    ```

Bot akan berjalan di background.

### Perintah Docker Lainnya
- **Melihat Log:** `docker-compose logs -f`
- **Mematikan Bot:** `docker-compose down`

## 🎮 Perintah Bot (Slash Commands)

- `/chat [pesan] [gambar]`: Ngobrol dengan AI. Bisa lampirkan gambar untuk dianalisa.
- `/imagine [prompt]`: Membuat gambar dari teks.
- `/model`: Ganti model antara Flash Lite (Cepat) atau Premium Pro (Pintar).
- `/reset`: Menghapus ingatan bot di channel tersebut.
- `/info`: Melihat status bot.

## 📂 Struktur File

- `src/bot.py`: Kode utama bot Discord.
- `src/ai_handler.py`: Logika interaksi dengan Google Gemini.
- `src/memory.py`: Sistem database SQLite.
- `data/`: Folder dimana database disimpan (dimount oleh Docker).

---
*Dibuat dengan ❤️ untuk komunitas Discord Indonesia.*
