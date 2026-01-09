# Discord Gemini Bot (Premium & Free)

Bot Discord berbasis Google Gemini 1.5 (Flash & Pro) yang didesain untuk menjadi asisten "Premium" tapi sepenuhnya gratis (tanpa biaya hosting atau API berbayar). Bot ini mendukung memory percakapan, analisis gambar, dan generasi gambar.

## Fitur Utama

*   **Model Switcher**: Pilih antara `Gemini 1.5 Flash` (Lite/Cepat) atau `Gemini 1.5 Pro` (Cerdas/Premium).
*   **Chat Memory**: Mengingat percakapan sebelumnya di channel (disimpan di database lokal).
*   **Image Analysis**: Kirim gambar ke chat dan tanya tentang gambar tersebut.
*   **Image Generation**: Gunakan `/imagine` untuk membuat gambar AI (via Pollinations.ai - Gratis).
*   **Rich Response**: Format Markdown yang rapi dan indah.
*   **Bahasa Indonesia**: Secara default merespon dalam Bahasa Indonesia dengan gaya bahasa yang natural.

## Persiapan (Prerequisites)

Sebelum menjalankan bot, Anda memerlukan 2 kunci API (Gratis):

1.  **Discord Bot Token**:
    *   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    *   Buat aplikasi baru -> Masuk ke menu "Bot" -> Klik "Reset Token" untuk dapat token.
    *   Pastikan aktifkan **Message Content Intent** di bagian bawah menu Bot.
    *   Undang bot ke server Anda via OAuth2 URL Generator (pilih scope `bot` + `applications.commands`).

2.  **Google Gemini API Key**:
    *   Buka [Google AI Studio](https://aistudio.google.com/app/apikey).
    *   Buat API Key baru (Gratis).

## Cara Deploy (Docker - Mudah & Gratis)

Anda bisa menjalankan bot ini di komputer sendiri (laptop/PC) atau server VPS murah dengan Docker.

### 1. Struktur File
Pastikan struktur folder Anda seperti ini:
```
my-bot/
├── src/
│   ├── bot.py
│   ├── ai_handler.py
│   └── memory.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env (buat file ini)
```

### 2. Konfigurasi (.env)
Buat file bernama `.env` di folder root project, dan isi dengan token Anda:

```env
DISCORD_TOKEN=masukkan_token_discord_disini
GOOGLE_API_KEY=masukkan_api_key_google_disini
```

### 3. Jalankan dengan Docker Compose (Recommended)

Buka terminal/command prompt di folder project, lalu jalankan:

```bash
docker-compose up -d --build
```

Bot akan berjalan di background. Database percakapan akan tersimpan otomatis di folder `data/` sehingga tidak hilang saat restart.

### 4. Troubleshooting

*   **Cek Log**: `docker-compose logs -f`
*   **Stop Bot**: `docker-compose down`
*   **Update Code**: Jika Anda mengubah code, jalankan `docker-compose up -d --build` lagi.

## Command List

*   `/chat [pesan] [gambar]`: Ngobrol sama AI.
*   `/imagine [prompt]`: Buat gambar AI.
*   `/model [pilihan]`: Ganti otak AI (Flash/Pro).
*   `/reset`: Lupakan percakapan di channel ini.
*   `/info`: Cek status bot.
