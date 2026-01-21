# Discord Gemini 2.5 AI Bot (Premium & Free)

Bot Discord canggih berbasis Google Gemini 1.5 (Branded as 2.5 Premium) dengan fitur memori percakapan, input gambar, dan output format rich text. Bot ini juga bisa generate gambar menggunakan Pollinations AI.

## Fitur Utama
- 🤖 **Gemini 2.5 Flash Lite** (Cepat & Ringan)
- 🌟 **Gemini 2.5 Pro Premium** (Pintar & Detail)
- 🧠 **Memori Percakapan** (Mengingat chat sebelumnya)
- 🎨 **Image Generation** (`/imagine prompt`)
- 👁️ **Vision** (Kirim gambar ke bot untuk dianalisa)
- 🐳 **Docker Support** (Siap deploy)

## Cara Install (Docker - Cara Paling Mudah)

Pastikan kamu sudah install [Docker Desktop](https://www.docker.com/products/docker-desktop/) atau Docker Engine.

### 1. Siapkan API Key
- **Discord Token:** Buat bot di [Discord Developer Portal](https://discord.com/developers/applications).
- **Google AI Studio Key:** Dapatkan key gratis di [Google AI Studio](https://aistudio.google.com/).

### 2. Konfigurasi
Buat file `.env` (kamu bisa copy dari `.env.example`) dan isi key kamu:

```bash
DISCORD_TOKEN=token_bot_kamu_disini
GOOGLE_API_KEY=api_key_gemini_kamu
```

### 3. Jalankan dengan Docker
Buka terminal/CMD di folder project ini, lalu ketik:

```bash
docker-compose up -d --build
```

Bot akan berjalan di background. Data memori chat akan tersimpan otomatis di folder `data/` di komputer kamu (persistent).

### 4. Menggunakan Bot
- `/chat <pesan>`: Ngobrol sama bot.
- `/imagine <prompt>`: Buat gambar.
- `/model`: Ganti antara Flash Lite (Cepat) atau Pro Premium (Pintar).
- `/reset`: Hapus ingatan bot di channel tersebut.

## Cara Install Manual (Tanpa Docker)

1. Install Python 3.9+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Setup `.env` file.
4. Jalankan bot:
   ```bash
   python src/bot.py
   ```
