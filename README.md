# Premium Gemini Discord Bot (Docker Ready)

Ini adalah bot Discord "Premium" namun Gratis yang menggunakan model AI **Gemini 1.5 Flash** (sebagai pengganti "Flash Lite" yang cepat) dan **Gemini 1.5 Pro** (versi powerful).

Fitur:
- ✨ **Premium Feel**: Respon AI diformat dengan Markdown yang rapi, Embed yang cantik.
- 🧠 **Smart Memory**: Bot mengingat percakapan sebelumnya di channel tersebut (Persistent Database).
- 🖼️ **Vision**: Kirim gambar ke bot, dan bot bisa melihat/menganalisanya.
- 🔄 **Multi-Model**: Ganti antara model Flash (Cepat) dan Pro (Pintar) kapan saja.
- 🐳 **Docker Ready**: Siap deploy di komputer sendiri tanpa hosting berbayar.

---

## 🚀 Cara Deploy dengan Docker (Gratis)

Kamu tidak perlu hosting berbayar! Cukup jalankan di komputer/laptopmu atau VPS murah.

### Prasyarat
1.  Pastikan sudah install **Docker** dan **Docker Compose** di komputer kamu.
2.  Punya **Discord Bot Token** dari [Discord Developer Portal](https://discord.com/developers/applications).
3.  Punya **Google Gemini API Key** dari [Google AI Studio](https://aistudio.google.com/app/apikey) (Gratis).

### Langkah 1: Download/Setup Folder
Buat folder baru di komputermu, misalnya `gemini-bot`. Masukkan semua file codingan ini ke dalamnya.

Struktur folder harus seperti ini:
```
gemini-bot/
├── src/
│   ├── bot.py
│   ├── ai_handler.py
│   └── memory.py
├── .env
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

### Langkah 2: Konfigurasi .env
Buat file bernama `.env` (atau rename `.env.example` menjadi `.env`) dan isi:

```ini
DISCORD_TOKEN=masukkan_token_discord_kamu_disini
GOOGLE_API_KEY=masukkan_google_api_key_kamu_disini
```

### Langkah 3: Jalankan Bot
Buka terminal/CMD di folder tersebut, lalu ketik:

```bash
docker-compose up -d
```

- Perintah ini akan mendownload semua kebutuhan dan menjalankan bot di background.
- Database percakapan akan tersimpan otomatis di folder `data/` yang akan muncul sendiri (jadi kalau restart, ingatan bot tidak hilang).

### Langkah 4: Selesai!
Bot sekarang sudah online. Coba command di Discord:
- `/chat message:Halo siapa kamu?`
- `/chat message:Jelaskan gambar ini (sambil upload gambar)`
- `/model` (untuk ganti antara Flash dan Pro)
- `/reset` (untuk menghapus ingatan bot di channel itu)

---

## 🛠️ Troubleshooting

- **Bot tidak merespon?**
  Cek logs dengan mengetik: `docker-compose logs -f`
- **Ingin mematikan bot?**
  Ketik: `docker-compose down`
- **Update kode?**
  Jika kamu mengubah kodingan, jalankan: `docker-compose up -d --build`

---

**Note tentang Gemini 2.5**: Saat ini versi 2.5 belum dirilis resmi untuk umum. Kode ini menggunakan **Gemini 1.5** (Flash & Pro) yang merupakan versi terbaru dan stabil saat ini.
