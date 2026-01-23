# Discord Gemini 2.5 Bot (Premium & Gratis)

Bot Discord canggih yang ditenagai oleh **Google Gemini 2.5 Flash Lite** dan **Pro**, didesain untuk memberikan pengalaman chatbot premium yang kaya fitur, gratis, dan mendukung memori percakapan jangka panjang.

## Fitur Utama

- **Model AI Terbaru**: Pilih antara **Gemini 2.5 Flash Lite** (Cepat & Hemat) dan **Gemini 2.5 Premium Pro** (Cerdas & Analitis).
- **Generasi Gambar**: Buat gambar AI berkualitas tinggi dengan perintah `/imagine`.
- **Memori Permanen**: Bot mengingat percakapan Anda (menggunakan database SQLite lokal), bahkan setelah restart.
- **Respon Premium**: Menggunakan format Markdown yang kaya dan Discord Embeds yang elegan.
- **Analisis Gambar**: Kirim gambar ke chat, dan AI dapat melihat serta menganalisisnya.
- **Mudah Di-deploy**: Siap dijalankan menggunakan Docker.

## Persiapan (Prerequisites)

1.  **Docker Desktop**: Pastikan Docker sudah terinstall.
2.  **Discord Bot Token**:
    - Buka [Discord Developer Portal](https://discord.com/developers/applications).
    - Buat aplikasi baru -> Bot.
    - Copy Token.
    - **PENTING**: Aktifkan "Message Content Intent" di pengaturan Bot.
3.  **Google Gemini API Key**:
    - Buka [Google AI Studio](https://aistudio.google.com/).
    - Buat API Key (Gratis).

## Cara Install & Jalankan (Docker)

### 1. Konfigurasi Environment

1.  Cari file bernama `.env.example` di folder ini.
2.  Ubah namanya menjadi `.env`.
3.  Isi kunci API Anda di dalamnya:

    ```ini
    DISCORD_TOKEN=token_discord_anda_disini
    GOOGLE_API_KEY=api_key_google_anda_disini
    ```

### 2. Jalankan Bot

Buka terminal (CMD/PowerShell) di folder project ini, lalu ketik:

```bash
docker-compose up --build -d
```

Bot akan berjalan di latar belakang.

## Daftar Perintah (Commands)

-   `/chat <pesan> [gambar]`: Mengobrol dengan AI. Bisa lampirkan gambar.
-   `/imagine <prompt>`: Membuat gambar dari teks (Generasi Image AI).
-   `/model`: Ganti model antara Flash Lite dan Premium Pro.
-   `/reset`: Hapus memori percakapan di channel saat ini.
-   `/info`: Lihat status bot.

## Troubleshooting

Jika bot langsung mati atau tidak online:
1.  Pastikan file `.env` sudah diisi dengan benar.
2.  Cek log error dengan perintah: `docker-compose logs -f`.
