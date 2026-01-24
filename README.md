# Discord Gemini 2.5 Bot (Premium & Gratis)

Chatbot Discord canggih yang ditenagai oleh **Google Gemini 2.5 Flash Lite** dan **Pro**, dengan fitur memori percakapan, analisis gambar, dan **pembuat gambar (Image Generation)**. Didesain agar terlihat premium dengan format teks yang kaya (Rich Formatting), namun tetap 100% gratis menggunakan Free Tier API.

## Fitur Unggulan

-   **Multi-Model AI**: Pilih antara **Gemini 2.5 Flash Lite** (Cepat & Ringan) atau **Gemini 2.5 Pro** (Cerdas & Premium).
-   **Ingatan (Memory)**: Bot mengingat percakapan sebelumnya (persistent database).
-   **Image Generation**: Buat gambar dari teks menggunakan perintah `/imagine`.
-   **Analisis Gambar**: Kirim gambar ke bot lewat `/chat` untuk dianalisis.
-   **Tampilan Premium**: Menggunakan Discord Embeds dan Markdown yang rapi.
-   **Bahasa Indonesia**: Bot berinteraksi penuh dalam Bahasa Indonesia.
-   **Docker Support**: Mudah dijalankan di mana saja (Laptop, VPS, Raspberry Pi) tanpa biaya hosting mahal.

## Prasyarat

1.  **Docker & Docker Compose**: Pastikan Docker sudah terinstall.
    -   [Download Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/Mac/Linux)
2.  **Discord Bot Token**:
    -   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    -   Buat Aplikasi Baru -> Bot.
    -   Copy Token Bot.
    -   **PENTING**: Aktifkan "Message Content Intent" di pengaturan Bot.
3.  **Google Gemini API Key**:
    -   Dapatkan gratis di [Google AI Studio](https://aistudio.google.com/).
    -   Buat API Key baru.

## Cara Install & Jalanin (Pakai Docker)

Cara paling gampang biar bot nyala terus tanpa ribet install Python manual.

### 1. Atur Environment Variables

1.  Cari file bernama `.env.example` di folder ini.
2.  Ubah namanya jadi `.env` (atau copy dan rename).
3.  Buka file `.env` pakai text editor (Notepad, VS Code, dll) dan isi key kamu:

    ```ini
    DISCORD_TOKEN=token_discord_bot_kamu
    GOOGLE_API_KEY=api_key_google_kamu
    ```

### 2. Jalankan Bot

Buka terminal (CMD/PowerShell/Terminal) di folder proyek ini, lalu ketik:

```bash
docker-compose up --build -d
```

-   `up`: Menyalakan bot.
-   `--build`: Build ulang (kalau ada update code).
-   `-d`: Jalan di background (biar terminal bisa ditutup).

### 3. Cek Logs (Kalau Error)

Kalau bot langsung mati atau gak online, cek errornya dengan:

```bash
docker-compose logs -f
```

## Daftar Perintah (Commands)

-   `/chat <pesan> [gambar]`: Ngobrol sama AI. Bisa lampirkan gambar juga.
-   `/imagine <prompt>`: Buat gambar keren dari teks (Gratis!).
-   `/model`: Ganti model AI (Flash Lite vs Pro).
-   `/reset`: Hapus ingatan bot di channel ini (Lupa percakapan lama).
-   `/info`: Cek status bot.

## Struktur Folder

-   `src/`: Codingan bot (Python).
-   `data/`: Database ingatan bot (tersimpan otomatis di sini).
-   `docker-compose.yml`: Pengaturan Docker.
