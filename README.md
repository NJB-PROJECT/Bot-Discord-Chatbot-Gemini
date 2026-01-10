# Panduan Instalasi Bot Discord Gemini "Premium" (Gratis)
# Versi Docker / Self-Hosted

Bot ini menggunakan **Google Gemini 1.5** (Flash & Pro) dan **Pollinations.ai** untuk fitur gambar. 100% Gratis API.

## Fitur
1.  **Chat Cerdas**: Menggunakan Gemini 1.5 Flash (Cepat) atau Pro (Pintar).
2.  **Memori**: Bot mengingat percakapan sebelumnya (disimpan di database lokal).
3.  **Vision**: Bisa melihat dan mengomentari gambar yang kamu kirim.
4.  **Imagine**: Membuat gambar dari teks (`/imagine`).
5.  **Bilingual**: Bot diutamakan berbicara Bahasa Indonesia yang sopan dan "Premium".

## Prasyarat
Kamu tidak perlu hosting berbayar. Kamu bisa menjalankan ini di laptop/PC kamu sendiri atau VPS murah (jika ada).

Yang dibutuhkan:
1.  **Docker Desktop** (Install dari [docker.com](https://www.docker.com/products/docker-desktop/)).
2.  **Discord Bot Token** (Dari [Discord Developer Portal](https://discord.com/developers/applications)).
3.  **Google AI Studio API Key** (Gratis dari [aistudio.google.com](https://aistudio.google.com/)).

## Cara Menjalankan (Langkah demi Langkah)

### 1. Siapkan Folder
Download atau Clone kode ini ke dalam satu folder.

### 2. Atur Kunci API
Buka file `docker-compose.yml` (atau buat file `.env` jika menjalankan manual).
Namun untuk Docker, cara termudah adalah mengedit `docker-compose.yml` langsung di bagian `environment`.

Ganti bagian `${DISCORD_TOKEN}` dan `${GOOGLE_API_KEY}` dengan kunci aslimu.

Contoh di `docker-compose.yml`:
```yaml
    environment:
      - DISCORD_TOKEN=MTE... (Token Discord Kamu)
      - GOOGLE_API_KEY=AIza... (Key Gemini Kamu)
      - DATA_DIR=/app/data
```

### 3. Jalankan dengan Docker
Buka Terminal / Command Prompt di folder tersebut, lalu ketik:

```bash
docker-compose up --build -d
```

*   `--build`: Membangun ulang bot jika ada perubahan kode.
*   `-d`: Menjalankan di background (agar terminal bisa ditutup).

Bot sekarang sudah online!

### 4. Mengundang Bot
Buat link invite di Discord Developer Portal (OAuth2 -> URL Generator -> pilih scope `bot` & `applications.commands` -> pilih permission `Administrator` atau `Send Messages`, `Embed Links`, `Attach Files`).

### 5. Menggunakan Bot
Ketik `/` di Discord untuk melihat perintah:
*   `/chat [pesan] [gambar]`: Ngobrol.
*   `/imagine [prompt]`: Buat gambar.
*   `/model [pilihan]`: Ganti ke Gemini Flash atau Pro.
*   `/reset`: Lupakan percakapan.

## Data Persistensi
Semua ingatan percakapan disimpan di folder `data/` di komputer kamu (karena volume mapping di docker-compose). Jadi meskipun bot dimatikan, ingatannya tetap ada saat dinyalakan lagi.

## Troubleshooting
Jika bot tidak merespon:
1. Cek log dengan perintah: `docker-compose logs -f`
2. Pastikan Token dan API Key benar.
3. Pastikan `Privileged Gateway Intents` (Message Content Intent) sudah dinyalakan di Discord Developer Portal bagian "Bot".
