# Discord Gemini 2.5 Premium Bot

Bot Discord AI canggih dan "Premium" yang menggunakan model Google Gemini 1.5 Flash & Pro (dibranding sebagai 2.5), lengkap dengan fitur memori percakapan, generasi gambar gratis (Pollinations.ai), dan format teks yang kaya (Markdown/Embeds).

Bot ini didesain untuk dijalankan secara **GRATIS** dan mudah menggunakan **Docker**, tanpa perlu hosting berbayar (bisa dijalankan di laptop/PC sendiri atau VPS murah).

## Fitur Utama

*   **Premium Experience:** Respon cerdas, sopan, dan menggunakan format Markdown (Bold, Lists, Code Blocks) yang rapi.
*   **Dual Model:**
    *   `Gemini 2.5 Flash (Lite)`: Cepat dan hemat kuota.
    *   `Gemini 2.5 Pro (Premium)`: Lebih pintar dan detail (menggunakan Gemini 1.5 Pro).
*   **Image Generation:** Command `/imagine <prompt>` untuk membuat gambar AI berkualitas tinggi secara gratis tanpa batas.
*   **Memory (Ingatan):** Bot mengingat percakapan sebelumnya (disimpan di database SQLite lokal).
*   **Vision Support:** Bisa membaca dan menganalisa gambar yang kamu upload di chat.
*   **Zero Cost:** Menggunakan API Free Tier dari Google dan Pollinations.ai.

## Persiapan (Prerequisites)

Sebelum memulai, pastikan kamu sudah memiliki:

1.  **Discord Bot Token:**
    *   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    *   Buat aplikasi baru -> Bot -> Reset Token -> Copy Token.
    *   Di menu "Bot", aktifkan **Message Content Intent**.
2.  **Google Gemini API Key:**
    *   Buka [Google AI Studio](https://aistudio.google.com/app/apikey).
    *   Buat API Key baru (Gratis).
3.  **Docker Desktop:** Pastikan Docker sudah terinstall di komputermu. [Download Docker](https://www.docker.com/products/docker-desktop/).

## Cara Install & Jalankan (Docker)

Ini adalah cara termudah dan direkomendasikan.

### 1. Siapkan File Environment (.env)

Buat file bernama `.env` di dalam folder project ini, lalu isi dengan token kamu:

```env
DISCORD_TOKEN=masukkan_token_discord_bot_disini
GOOGLE_API_KEY=masukkan_api_key_google_disini
```

### 2. Jalankan dengan Docker Compose

Buka terminal/command prompt di folder project, lalu jalankan perintah:

```bash
docker-compose up --build -d
```

*   `--build`: Membangun ulang image jika ada perubahan code.
*   `-d`: Menjalankan bot di background (detached).

Untuk melihat logs (apakah bot sudah jalan/error):

```bash
docker-compose logs -f
```

Untuk mematikan bot:

```bash
docker-compose down
```

### 3. Data Persistence

Database ingatan bot (`bot_memory.db`) akan tersimpan secara otomatis di folder `./data` di komputer kamu (karena volume mapping di `docker-compose.yml`). Jadi meskipun container dimatikan atau direstart, ingatan bot tidak akan hilang.

## Cara Menggunakan Bot

Setelah bot online:

1.  **Invite Bot:** Buat link invite di Discord Developer Portal (OAuth2 -> URL Generator -> Bot -> Administrator (atau permission send messages/embeds)).
2.  **Slash Commands:**
    *   `/chat <pesan>`: Ngobrol dengan AI. Kamu bisa attach gambar juga!
    *   `/imagine <prompt>`: Buat gambar (Contoh: `/imagine prompt:kucing cyberpunk neon city`).
    *   `/model`: Ganti model antara Flash (Cepat) dan Pro (Pintar).
    *   `/reset`: Hapus ingatan bot di channel tersebut.

## Struktur Project

*   `src/bot.py`: Code utama bot Discord.
*   `src/ai_handler.py`: Logika koneksi ke Google Gemini API.
*   `src/memory.py`: Sistem database SQLite.
*   `Dockerfile`: Konfigurasi image Docker.
*   `docker-compose.yml`: Konfigurasi container dan volume.

## Troubleshooting

*   **Error: 429 Resource Exhausted:** Kuota gratis API Google sedang penuh (limit per menit/hari). Tunggu beberapa saat atau ganti ke model Flash.
*   **Bot tidak merespon:** Cek logs dengan `docker-compose logs -f`. Pastikan `DISCORD_TOKEN` benar.
*   **Gambar tidak muncul:** Pollinations API mungkin sedang sibuk, coba lagi nanti.

---
**Note:** "Gemini 2.5" adalah branding yang digunakan dalam bot ini sesuai request untuk kesan "Premium". Secara teknis, bot menggunakan model `gemini-1.5-flash` dan `gemini-1.5-pro` terbaru.
