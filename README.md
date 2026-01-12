# Discord Gemini 2.5 Bot (Premium & Gratis)

Bot Discord canggih yang menggunakan model **Gemini 2.5 Flash Lite** dan **Gemini 2.5 Pro Premium**. Bot ini memiliki fitur memori percakapan, analisis gambar, dan **pembuatan gambar (Image Generation)** secara gratis namun berkualitas premium.

Project ini dirancang untuk dijalankan menggunakan **Docker**, sehingga sangat cocok untuk pemula yang ingin hosting sendiri (self-hosted) tanpa biaya server bulanan.

## Fitur Unggulan

-   **Model AI Terbaru**: Pilih antara **Gemini 2.5 Flash Lite** (Cepat) dan **Gemini 2.5 Pro Premium** (Cerdas).
-   **100% Gratis & Premium**: Menggunakan API Google Gemini (Free Tier) dan Pollinations.ai.
-   **Memori Percakapan**: Bot mengingat percakapan Anda (disimpan dalam database lokal).
-   **Generate Gambar**: Buat gambar AI berkualitas tinggi dengan perintah `/imagine`.
-   **Rich Responses**: Tampilan balasan yang rapi dan indah menggunakan Discord Embeds.
-   **Docker Ready**: Siap deploy di mana saja dengan mudah.

## Prasyarat (Apa yang Harus Disiapkan)

1.  **Docker Desktop**: Pastikan Anda sudah menginstal Docker.
    -   [Download Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/Mac/Linux).
2.  **Discord Bot Token**:
    -   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    -   Buat "New Application" -> Beri nama bot Anda.
    -   Masuk ke menu **Bot** -> Klik **Reset Token** -> **Copy Token**.
    -   **PENTING**: Di halaman Bot, scroll ke bawah ke bagian "Privileged Gateway Intents" dan aktifkan **MESSAGE CONTENT INTENT**.
3.  **Google Gemini API Key**:
    -   Buka [Google AI Studio](https://aistudio.google.com/).
    -   Klik "Get API key" -> "Create API key in new project".
    -   Copy API Key tersebut.

## Cara Install & Menjalankan (Docker)

Ini adalah cara termudah dan direkomendasikan.

### 1. Atur Konfigurasi (.env)

1.  Di folder ini, cari file bernama `.env.example`.
2.  Ubah namanya menjadi `.env` (atau buat file baru bernama `.env`).
3.  Buka file `.env` tersebut dengan Notepad atau Text Editor.
4.  Isi data yang sudah Anda dapatkan tadi:

    ```ini
    DISCORD_TOKEN=token_bot_discord_anda_disini
    GOOGLE_API_KEY=api_key_google_anda_disini
    ```

### 2. Jalankan Bot

Buka Terminal (CMD atau PowerShell) di dalam folder project ini, lalu ketik perintah berikut:

```bash
docker-compose up --build -d
```

-   `up`: Menyalakan bot.
-   `--build`: Memastikan bot menggunakan kode terbaru.
-   `-d`: Menjalankan bot di latar belakang (background) agar terminal bisa ditutup.

Tunggu beberapa saat hingga proses selesai. Jika berhasil, bot Anda akan online di Discord.

### 3. Melihat Logs (Jika ada masalah)

Jika bot tidak online, cek error-nya dengan perintah:

```bash
docker-compose logs -f
```

## Daftar Perintah (Slash Commands)

Ketik `/` di Discord untuk melihat daftar perintah:

-   `/chat <pesan> [gambar]`: Ngobrol dengan AI. Bisa sambil upload gambar untuk dianalisis.
-   `/imagine <prompt>`: Membuat gambar AI (Contoh: `/imagine prompt:kucing cyberpunk neon`).
-   `/model`: Ganti model AI (Flash Lite vs Pro Premium).
-   `/reset`: Menghapus ingatan bot di channel tersebut.
-   `/info`: Melihat status bot saat ini.

## Troubleshooting (Masalah Umum)

**"Container exited" atau Bot langsung mati?**
Biasanya karena lupa mengisi `.env` atau salah copy Token/API Key.
Solusi: Cek ulang file `.env`, pastikan tidak ada spasi tambahan, lalu jalankan `docker-compose up -d` lagi.

**Bot tidak membalas?**
Pastikan Anda sudah mengundang bot ke server Discord Anda dengan permission yang benar (Send Messages, Embed Links, Attach Files).

---
*Dibuat dengan ❤️ oleh Jules untuk Komunitas Open Source Indonesia.*
