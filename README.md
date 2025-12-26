# Discord Gemini Chatbot (Docker Optimized)

Bot Discord premium tapi gratis (Free Tier) menggunakan Google Gemini 1.5 (Flash/Pro) dan Pollinations.ai untuk generate gambar.

## Fitur
- **Dual Model AI**: Switch antara `gemini-1.5-flash` (cepat/ringan) dan `gemini-1.5-pro` (pintar/detail).
- **Persistent Memory**: Mengingat percakapan sebelumnya (tersimpan di database lokal, aman restart).
- **Image Generation**: Generate gambar gratis dengan command `/imagine` (via Pollinations.ai).
- **Image Analysis**: Bisa kirim gambar ke bot untuk dianalisa.
- **Premium Style**: Respon menggunakan Markdown, Embeds, dan persona yang sopan/pintar.
- **Docker Ready**: Siap deploy di mana saja tanpa pusing install Python manual.

## Persiapan (Wajib)

Sebelum mulai, kamu butuh 2 hal:

1.  **Discord Bot Token**:
    *   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    *   Buat Application baru -> Bagian "Bot" -> Reset Token -> Copy Token.
    *   **Penting**: Di bagian "Privileged Gateway Intents", nyalakan **MESSAGE CONTENT INTENT**.

2.  **Google Gemini API Key**:
    *   Buka [Google AI Studio](https://aistudio.google.com/app/apikey).
    *   Buat API Key baru (Gratis).

## Cara Install & Jalankan (Step-by-Step)

Kamu bilang mau pakai Docker, jadi ini cara paling gampang.

### 1. Buat File Konfigurasi
Buat file bernama `.env` di folder yang sama dengan file `docker-compose.yml`. Isi dengan token kamu:

```env
DISCORD_TOKEN=masukkan_token_discord_disini
GOOGLE_API_KEY=masukkan_api_key_gemini_disini
# Optional: DATA_DIR=/app/data
```

### 2. Jalankan dengan Docker
Pastikan kamu sudah install Docker Desktop atau Docker Engine.

Buka terminal/CMD di folder project ini, lalu ketik:

```bash
docker-compose up -d --build
```

Perintah ini akan:
1.  Download/Build image bot.
2.  Menjalankan bot di background (`-d`).
3.  Membuat database memory otomatis.

### 3. Cek Status
Untuk melihat apakah bot sudah jalan atau ada error:

```bash
docker-compose logs -f
```

Jika sukses, akan muncul tulisan `Logged in as ...` dan `Commands synced`.

## Cara Pakai di Discord

*   `/chat [pesan] [gambar(opsional)]`: Ngobrol sama AI.
*   `/imagine [prompt]`: Buat gambar (contoh: `/imagine kucing naik motor cyberpunk`).
*   `/model`: Ganti model AI (Flash vs Pro).
*   `/reset`: Hapus ingatan bot di channel tersebut (mulai topik baru).
*   `/info`: Cek status bot.

## Masalah Umum (Troubleshooting)

*   **Bot tidak merespon?** Cek logs dengan `docker-compose logs`. Biasanya lupa menyalakan *Message Content Intent* di Discord Developer Portal.
*   **Ingatan hilang pas restart?** Pastikan di `docker-compose.yml` bagian `volumes` tidak diubah (`- ./data:/app/data`). Ini yang bikin databasenya aman tersimpan di folder `data` komputer kamu.
