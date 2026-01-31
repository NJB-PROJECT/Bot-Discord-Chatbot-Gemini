# Discord Gemini 2.5 Bot (Premium & Gratis)

Bot Discord canggih berbasis Google Gemini 1.5 (dibranding sebagai "Gemini 2.5") yang kaya fitur, mendukung percakapan cerdas, memori ingatan, analisis gambar, dan pembuatan gambar (image generation) secara gratis.

Bot ini dirancang untuk dijalankan menggunakan **Docker**, sehingga Anda bisa menjalankannya di komputer sendiri atau VPS tanpa biaya hosting tambahan.

## Fitur Utama

- **Model AI Canggih**: Pilihan antara **Gemini 2.5 Flash Lite** (Cepat & Ringan) dan **Gemini 2.5 Pro Premium** (Pintar & Detail).
- **Memori Ingatan (Persistent Memory)**: Bot mengingat percakapan sebelumnya bahkan setelah direstart.
- **Generate Gambar**: Buat gambar AI secara gratis dengan perintah `/imagine` (Powered by Pollinations.ai).
- **Analisis Gambar**: Kirim gambar ke bot lewat chat, dan bot bisa melihat/menjelaskannya.
- **Tampilan Premium**: Respon menggunakan format Markdown yang rapi dan Embed Discord yang elegan.
- **Bahasa Indonesia**: Bot sepenuhnya menggunakan Bahasa Indonesia yang baik dan benar.

## Persiapan (Wajib)

Sebelum memulai, pastikan Anda memiliki hal-hal berikut:

1.  **Docker Desktop**:
    - Download dan install dari [Docker Website](https://www.docker.com/products/docker-desktop/).
    - Pastikan Docker sudah berjalan di komputer Anda.

2.  **Discord Bot Token**:
    - Buka [Discord Developer Portal](https://discord.com/developers/applications).
    - Buat aplikasi baru -> Klik menu "Bot".
    - Klik "Reset Token" lalu copy Token-nya.
    - **PENTING**: Di bagian bawah menu Bot, aktifkan **"MESSAGE CONTENT INTENT"**.

3.  **Google Gemini API Key**:
    - Buka [Google AI Studio](https://aistudio.google.com/).
    - Buat API Key baru (Gratis).

## Cara Install & Menjalankan (Docker)

Ikuti langkah ini satu per satu. Sangat mudah!

### 1. Download/Clone Project ini
Jika Anda menerima file zip, ekstrak di folder komputer Anda.

### 2. Atur API Key (.env)
1.  Cari file bernama `.env.example` di dalam folder project.
2.  Ubah namanya menjadi `.env` (tanpa .example).
3.  Buka file `.env` tersebut dengan Notepad atau Text Editor.
4.  Isi token yang sudah Anda dapatkan tadi:

    ```ini
    DISCORD_TOKEN=token_discord_bot_anda_disini
    GOOGLE_API_KEY=api_key_google_anda_disini
    ```

### 3. Jalankan Bot
1.  Buka terminal (Command Prompt / PowerShell) di folder project ini.
2.  Ketik perintah berikut dan tekan Enter:

    ```bash
    docker-compose up --build -d
    ```

    - Perintah ini akan mendownload semua kebutuhan dan menjalankan bot di background.
    - Tunggu beberapa saat sampai proses selesai.

### 4. Selesai!
Bot sekarang sudah online di server Discord Anda.

## Daftar Perintah (Slash Commands)

Gunakan perintah ini di Discord (ketik `/`):

-   `/chat <pesan> [gambar]`: Ngobrol dengan AI. Anda juga bisa melampirkan gambar untuk ditanya.
-   `/imagine <prompt>`: Membuat gambar dari teks (Gratis & Unlimited). Contoh: `/imagine kucing terbang di angkasa cyberpunk`.
-   `/model`: Ganti model AI (pilih **Flash Lite** untuk cepat, atau **Pro Premium** untuk pintar).
-   `/reset`: Menghapus ingatan bot di channel tersebut (mulai topik baru).
-   `/info`: Melihat status bot saat ini.

## Troubleshooting (Jika ada masalah)

**Bot tidak online atau berhenti?**
Cek error-nya dengan perintah:
```bash
docker-compose logs -f
```
Jika muncul error seperti `DISCORD_TOKEN not found`, periksa kembali file `.env` Anda.

**Ingin mematikan bot?**
Ketik perintah:
```bash
docker-compose down
```

**Bot tidak membalas?**
Pastikan Anda sudah mengaktifkan **Message Content Intent** di Discord Developer Portal.

---
Dibuat dengan ❤️ menggunakan Python & Docker.
100% Gratis & Open Source.
