# Discord Gemini 2.5 Bot (Premium & Free)

Bot Discord canggih yang menggunakan model **Gemini 2.5 Flash Lite** dan **Pro (Premium)**. Bot ini 100% gratis, mendukung percakapan yang natural (Bahasa Indonesia), memori jangka panjang, dan pembuatan gambar.

Cocok untuk dijalankan di **Docker** (lokal atau VPS gratis).

## ✨ Fitur Unggulan

- **Multi-Model**: Pilih antara **Gemini 2.5 Flash** (Cepat) dan **Gemini 2.5 Pro** (Pintar/Premium).
- **Ingatan (Memory)**: Bot mengingat percakapan sebelumnya di channel tersebut (disimpan di database lokal).
- **Generate Gambar**: Buat gambar premium gratis dengan perintah `/imagine`.
- **Analisis Gambar**: Kirim gambar ke chat untuk dianalisis oleh AI.
- **Rich Responses**: Tampilan balasan yang rapi dan "mahal" menggunakan Discord Embeds.
- **Docker Ready**: Siap deploy tanpa ribet.

## 🛠️ Persiapan

1.  **Install Docker**: Pastikan Docker Desktop sudah terinstall.
2.  **Discord Bot Token**:
    - Buka [Discord Developer Portal](https://discord.com/developers/applications).
    - Buat Aplikasi Baru -> Bot.
    - Reset & Copy Token.
    - **PENTING**: Aktifkan "Message Content Intent" di pengaturan Bot.
3.  **Google Gemini API Key**:
    - Buka [Google AI Studio](https://aistudio.google.com/).
    - Buat API Key (Gratis).

## 🚀 Cara Install (Docker)

Ini cara paling gampang dan rapi.

### 1. Atur Environment Variables

1.  Cari file bernama `.env.example`.
2.  Ganti namanya menjadi `.env` (atau copy jadi file baru).
3.  Isi token kamu:

    ```ini
    DISCORD_TOKEN=token_discord_kamu_disini
    GOOGLE_API_KEY=key_google_kamu_disini
    ```

### 2. Jalankan Bot

Buka terminal di folder ini, lalu ketik:

```bash
docker-compose up --build -d
```

### 3. Cek Apakah Berjalan

Kalau mau lihat log (catatan) bot:

```bash
docker-compose logs -f
```

Jika muncul `Logged in as ...`, berarti bot sudah online!

## 🎮 Daftar Perintah (Commands)

-   `/chat <pesan> [gambar]`: Ngobrol sama AI. Bisa sambil upload gambar.
-   `/imagine <prompt>`: Buat gambar dari teks (Contoh: `/imagine kucing terbang cyberware`).
-   `/model`: Ganti model AI (Pilih Lite atau Premium).
-   `/reset`: Lupakan percakapan di channel ini.

## 📂 Struktur File

-   `src/`: Kodingan bot (Python).
-   `data/`: Tempat database disimpan (biar ingatan gak ilang kalau bot restart).
-   `docker-compose.yml`: Pengaturan Docker.
