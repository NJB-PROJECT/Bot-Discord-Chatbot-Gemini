# Gemini 2.5 Discord Bot (Premium & Free)

Bot Discord canggih berbasis **Google Gemini 1.5** (dibranding sebagai "Gemini 2.5 Premium" untuk pengalaman pengguna) yang mendukung chat, memori percakapan, dan **generasi gambar** (/imagine). Bot ini 100% gratis jika menggunakan Free Tier API dari Google.

## Fitur Utama

*   **🤖 Multi-Model AI**:
    *   **Gemini 2.5 Flash Lite**: Cepat, ringan, hemat kuota.
    *   **Gemini 2.5 Pro Premium**: Lebih pintar, kreatif, dan nalar tinggi.
*   **🧠 Memori Jangka Panjang**: Mengingat percakapan sebelumnya di setiap channel (menggunakan database SQLite lokal).
*   **🎨 Image Generation**: Buat gambar AI gratis dengan perintah `/imagine` (Powered by Pollinations.ai).
*   **💎 Tampilan Premium**: Respon menggunakan Rich Embeds, Markdown, dan Bahasa Indonesia yang natural.
*   **🐳 Docker Ready**: Mudah di-deploy di mana saja tanpa pusing install Python manual.

## Persiapan (Wajib)

Sebelum menginstall, Anda membutuhkan dua hal:

1.  **Discord Bot Token**:
    *   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    *   Buat aplikasi baru -> Masuk ke menu **Bot** -> Klik **Reset Token** untuk dapat token.
    *   **Penting**: Di bagian "Privileged Gateway Intents", nyalakan **MESSAGE CONTENT INTENT**.

2.  **Google Gemini API Key**:
    *   Buka [Google AI Studio](https://aistudio.google.com/app/apikey).
    *   Klik "Create API Key" (Gratis).

---

## 🚀 Cara Install dengan Docker (Paling Mudah)

Metode ini sangat disarankan agar Anda tidak perlu menginstall Python di komputer/server Anda.

### 1. Download Project
Download atau Clone repository ini ke folder di komputer Anda.

### 2. Konfigurasi
Buat file bernama `.env` di dalam folder project (sejajar dengan `Dockerfile`). Isi dengan token Anda:

```env
DISCORD_TOKEN=token_discord_bot_anda_disini
GOOGLE_API_KEY=api_key_google_anda_disini
```

### 3. Jalankan dengan Docker Compose
Pastikan Docker Desktop sudah terinstall. Buka Terminal/Command Prompt di folder project, lalu ketik:

```bash
docker-compose up --build -d
```

*   `--build`: Membangun ulang container.
*   `-d`: Menjalankan di background (supaya terminal bisa ditutup).

Bot Anda sekarang sudah online! 🎉

### Perintah Docker Berguna
*   **Melihat Log (Jika ada error):** `docker-compose logs -f`
*   **Mematikan Bot:** `docker-compose down`
*   **Restart Bot:** `docker-compose restart`

---

## 🛠️ Cara Install Manual (Tanpa Docker)

Jika Anda ingin menjalankan langsung dengan Python:

1.  **Install Python 3.10+**
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Setup Environment**:
    Rename `.env.example` menjadi `.env` dan isi tokennya.
4.  **Jalankan Bot**:
    ```bash
    python src/bot.py
    ```

## Daftar Perintah (Slash Commands)

*   `/chat [pesan] [gambar]`: Ngobrol dengan AI (bisa lampirkan gambar).
*   `/imagine [prompt]`: Membuat gambar dari teks.
*   `/model`: Ganti model antara Flash Lite (Cepat) dan Pro Premium (Pintar).
*   `/reset`: Hapus ingatan AI di channel tersebut.
*   `/info`: Cek status bot.

## Struktur Folder

*   `src/`: Source code bot.
*   `data/`: Tempat database SQLite disimpan (agar memori tidak hilang saat restart).
