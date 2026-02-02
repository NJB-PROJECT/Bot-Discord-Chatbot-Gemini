# Discord Gemini 2.5 Premium Bot

Chatbot Discord canggih yang ditenagai oleh Google Gemini 1.5 Flash dan Pro (dibranding sebagai Gemini 2.5), dengan fitur memori persisten, analisis gambar, dan pembuatan gambar (Image Generation). 100% Gratis dan mendukung Docker.

## Fitur Utama

-   **Multi-Model Premium**:
    -   **Gemini 2.5 Flash Lite**: Cepat, hemat, dan responsif.
    -   **Gemini 2.5 Pro Premium**: Lebih cerdas, powerful, dan kreatif.
-   **Memori Percakapan**: Bot mengingat percakapan anda (menggunakan database SQLite lokal).
-   **Respon Kaya (Rich)**: Format Markdown yang rapi dan Discord Embeds berwarna (Emas untuk Pro, Biru untuk Flash).
-   **Analisis Gambar**: Kirim gambar ke chat dan bot bisa melihat/menganalisisnya.
-   **Image Generation**: Buat gambar dari teks menggunakan perintah `/imagine`.
-   **Siap Docker**: Mudah dideploy di mana saja tanpa pusing dependensi.

## Prasyarat

1.  **Docker & Docker Compose**: Pastikan sudah terinstall.
2.  **Discord Bot Token**:
    -   Buat bot di [Discord Developer Portal](https://discord.com/developers/applications).
    -   Aktifkan "Message Content Intent" di pengaturan Bot.
3.  **Google Gemini API Key**:
    -   Dapatkan gratis di [Google AI Studio](https://aistudio.google.com/).

## Cara Install & Jalankan (Via Docker)

Ini adalah cara termudah dan direkomendasikan.

### 1. Konfigurasi Environment

1.  Cari file `.env.example`.
2.  Rename menjadi `.env`.
3.  Isi token dan key anda:

    ```ini
    DISCORD_TOKEN=token_bot_discord_anda
    GOOGLE_API_KEY=key_google_gemini_anda
    ```

### 2. Jalankan Bot

Buka terminal di folder ini dan ketik:

```bash
docker-compose up --build -d
```

Bot akan berjalan di background.

### 3. Perintah (Commands)

-   `/chat <pesan> [gambar]`: Ngobrol dengan AI. Bisa lampirkan gambar.
-   `/imagine <prompt>`: Membuat gambar AI dari teks deskripsi.
-   `/model <pilihan>`: Ganti model antara Flash Lite atau Pro Premium.
-   `/reset`: Hapus ingatan bot di channel ini.
-   `/info`: Cek status bot.

## Struktur Folder

-   `src/`: Kode program (Python).
-   `data/`: Database percakapan (disimpan otomatis agar tidak hilang saat restart).
-   `docker-compose.yml`: Konfigurasi Docker.

## Masalah Umum

**Container berhenti sendiri?**
Cek logs dengan `docker-compose logs -f`. Biasanya karena lupa membuat file `.env` atau token salah.
