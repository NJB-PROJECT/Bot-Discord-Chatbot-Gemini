# Gemini 2.5 Discord Bot (Docker Ready)

Bot Discord canggih berbasis Google Gemini "2.5" (1.5 Flash & Pro) dengan fitur memori percakapan, generasi gambar, dan dukungan Docker penuh.

## Fitur

*   **Premium AI Models**: Pilih antara **Flash (Lite)** untuk kecepatan atau **Pro (Premium)** untuk kecerdasan tinggi.
*   **Persistent Memory**: Bot mengingat percakapan sebelumnya (disimpan di database lokal).
*   **Rich Response**: Format teks Markdown yang rapi dan indah.
*   **Image Generation**: Buat gambar gratis dengan perintah `/imagine`.
*   **Vision Support**: Kirim gambar ke bot dan tanyakan isinya.
*   **Docker Ready**: Siap dijalankan di mana saja tanpa install Python manual.

## Persiapan Awal

1.  **Dapatkan Discord Token**:
    *   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    *   Buat aplikasi baru -> Bot -> Reset Token -> Copy Token.
    *   Pastikan opsi "Message Content Intent" diaktifkan di tab Bot.

2.  **Dapatkan Google Gemini API Key**:
    *   Buka [Google AI Studio](https://aistudio.google.com/app/apikey).
    *   Buat API Key baru (Gratis).

## Cara Menjalankan (Docker - Mudah)

Pastikan kamu sudah menginstall [Docker Desktop](https://www.docker.com/products/docker-desktop/) atau Docker Engine.

1.  **Buat file `.env`**:
    Buat file bernama `.env` di folder ini (sejajar dengan `docker-compose.yml`) dan isi dengan:

    ```env
    DISCORD_TOKEN=token_discord_kamu_disini
    GOOGLE_API_KEY=api_key_google_kamu_disini
    ```

2.  **Jalankan Bot**:
    Buka terminal/CMD di folder ini, lalu ketik:

    ```bash
    docker compose up -d
    ```

    Bot akan berjalan di latar belakang.

3.  **Update Bot**:
    Jika ada perubahan kode, jalankan:
    ```bash
    docker compose up -d --build
    ```

4.  **Matikan Bot**:
    ```bash
    docker compose down
    ```

## Cara Menjalankan (Tanpa Docker / Manual)

Jika tidak ingin pakai Docker:

1.  Install Python 3.10+.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Set environment variables atau buat `.env` seperti di atas.
4.  Jalankan:
    ```bash
    python src/bot.py
    ```

## Daftar Perintah (Slash Commands)

*   `/chat [pesan] [gambar]`: Ngobrol dengan AI.
*   `/imagine [prompt]`: Membuat gambar AI.
*   `/model`: Ganti model AI (Lite vs Premium).
*   `/reset`: Hapus ingatan bot di channel saat ini.
