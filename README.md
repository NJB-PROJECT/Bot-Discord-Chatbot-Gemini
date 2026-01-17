# Discord Gemini 2.5 Premium Bot (Docker Ready)

Bot Discord canggih yang menggunakan model AI terbaru dari Google (Gemini 1.5 Flash & Pro) yang dibranding sebagai **Gemini 2.5 Premium**. Bot ini memiliki fitur memori percakapan, pembuatan gambar (Image Generation), dan respon yang kaya (Rich Embeds).

Project ini didesain untuk dijalankan menggunakan **Docker**, sehingga Anda tidak perlu repot dengan hosting berbayar (bisa dijalankan di laptop/PC sendiri atau VPS gratis).

## ✨ Fitur Utama

*   **Dual Model AI:**
    *   ⚡ **Gemini 2.5 Flash Lite:** Cepat, hemat resource, cocok untuk percakapan santai.
    *   🧠 **Gemini 2.5 Pro (Premium):** Lebih pintar, analisis mendalam, cocok untuk coding atau tugas berat.
*   **Persistent Memory:** Bot mengingat percakapan Anda (disimpan di database SQLite lokal).
*   **Image Generation:** Fitur `/imagine` untuk membuat gambar secara gratis (Powered by Pollinations.ai).
*   **Multimodal:** Kirim gambar ke bot, dan bot bisa melihat/menganalisis gambar tersebut.
*   **Rich UI:** Respon menggunakan Discord Embeds yang rapi dengan warna dinamis.
*   **Dockerized:** Siap deploy dengan satu perintah.

## 🚀 Cara Install (Docker)

Pastikan Anda sudah menginstall **Docker** dan **Docker Compose** di komputer Anda.

### 1. Clone/Download Project ini
Download semua file project ini ke dalam satu folder.

### 2. Konfigurasi Environment (`.env`)
Buat file bernama `.env` di folder utama (sejajar dengan `docker-compose.yml`), lalu isi dengan:

```env
# Token Bot Discord Anda (Dapatkan di Discord Developer Portal)
DISCORD_TOKEN=masukkan_token_discord_disini

# API Key Google Gemini (Dapatkan di aistudio.google.com - Gratis)
GOOGLE_API_KEY=masukkan_google_api_key_disini

# Folder Data (Biarkan default untuk Docker)
DATA_DIR=/app/data
```

### 3. Jalankan dengan Docker
Buka terminal/CMD di folder project, lalu jalankan:

```bash
docker-compose up -d --build
```

Bot akan berjalan di background. Untuk melihat logs (memastikan tidak ada error):

```bash
docker-compose logs -f
```

## 🎮 Cara Menggunakan

### Command List
*   `/chat [message] [image]`: Chat dengan AI. Bisa lampirkan gambar.
*   `/model`: Ganti model antara **Flash Lite** (Cepat) atau **Pro** (Pintar).
*   `/imagine [prompt]`: Buat gambar AI (contoh: `/imagine prompt: kucing terbang cyberpunk`).
*   `/reset`: Hapus memori percakapan di channel saat ini.
*   `/info`: Cek status bot.

## 🛠️ Struktur Folder
*   `src/`: Source code python.
*   `data/`: Database percakapan akan muncul di sini (jangan dihapus agar bot tidak lupa).
*   `docker-compose.yml`: Konfigurasi container.

## 💡 Catatan
*   Bot ini menggunakan API Gratis (Gemini Free Tier & Pollinations).
*   Jika bot tidak merespon, cek logs Docker.
*   Memori tersimpan per-channel.

Selamat menikmati bot premium gratisan Anda! 🚀
