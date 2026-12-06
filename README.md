# Konversi Media ke Teks

Aplikasi web sederhana untuk:

- **Video → Audio**: ambil suara dari video menjadi MP3 atau WAV
- **Video → Teks** dan **Audio → Teks**: transkripsi otomatis (Whisper), bisa diunduh sebagai TXT atau SRT (subtitle)
- **Perkecil video**: kompres video ke MP4 dengan resolusi dan kualitas pilihan
- **Unduh dari tautan**: YouTube, Instagram, Facebook, TikTok, X, dan lainnya (butuh program pendamping di laptop)
- **Cari berkas**: pilih folder di laptop atau beberapa berkas di HP, lalu cari dan saring video/audio

Semua berkas diproses di perangkat Anda sendiri, tidak diunggah ke server mana pun.

---

## Panduan: menyimpan di GitHub dan membuka lewat HP

Ikuti sekali saja. Setelah selesai, aplikasi punya alamat online seperti
`https://namaanda.github.io/konversi-media/` yang bisa dibuka di HP dan dibagikan ke teman.

### 1. Buat akun GitHub
1. Buka <https://github.com/signup> dan daftar (gratis).
2. Pilih nama pengguna dengan baik, karena nama itu akan menjadi bagian alamat aplikasi.

### 2. Buat repositori (tempat menyimpan aplikasi)
1. Setelah masuk, klik tombol **+** di kanan atas, lalu **New repository**.
2. Isi **Repository name**: `konversi-media`.
3. Pilih **Public** (GitHub Pages gratis hanya untuk repositori publik).
4. Klik **Create repository**.

### 3. Unggah berkas aplikasi
1. Ekstrak ZIP aplikasi di laptop.
2. Di halaman repositori, klik tautan **uploading an existing file**
   (atau **Add file → Upload files**).
3. Buka folder hasil ekstrak, pilih **semua berkas di dalamnya** (bukan foldernya),
   lalu seret ke halaman GitHub.
4. Tunggu sampai semua berkas muncul, lalu klik **Commit changes** di bawah.

### 4. Nyalakan GitHub Pages
1. Di repositori, klik **Settings** (ikon roda gigi di menu atas).
2. Di menu kiri, klik **Pages**.
3. Pada **Build and deployment → Source**, pilih **Deploy from a branch**.
4. Pada **Branch**, pilih **main** dan folder **/ (root)**, lalu klik **Save**.
5. Tunggu 1 sampai 3 menit, lalu muat ulang halaman. Alamat aplikasi muncul di bagian atas:
   `https://namaanda.github.io/konversi-media/`

### 5. Buka di HP dan pasang di layar utama
1. Buka alamat tadi di Chrome (Android) atau Safari (iPhone).
2. Android: ketuk menu **⋮ → Tambahkan ke layar utama** (atau **Instal aplikasi**).
   iPhone: ketuk **Bagikan → Tambah ke Layar Utama**.
3. Ikon "Konversi Media" muncul di HP dan bisa dibuka seperti aplikasi biasa.

### 6. Bagikan ke teman
Kirim saja alamat `https://namaanda.github.io/konversi-media/`.
Teman yang ingin fitur **Unduh dari tautan** bisa mengunduh paket lengkapnya dari
repositori: tombol hijau **Code → Download ZIP**, lalu ikuti `BACA-SAYA.txt`.

### Memperbarui aplikasi nanti
Unggah ulang berkas yang berubah lewat **Add file → Upload files**. Berkas dengan nama sama
akan diganti. Situs ikut diperbarui dalam beberapa menit.

---

## Fitur mana yang jalan di mana

| Fitur | Laptop (Chrome/Edge) | HP (online) |
|---|---|---|
| Video → Audio | Ya | Ya, cocok untuk video pendek |
| Video/Audio → Teks | Ya | Ya, tetapi lambat; pakai model "Cepat" |
| Perkecil video | Ya | Ya, untuk video pendek |
| Cari berkas di folder | Ya, bisa pilih satu folder sekaligus | Pilih beberapa berkas dari galeri atau penyimpanan |
| Unduh dari tautan | Ya, dengan program pendamping | Tidak |

Catatan:
- Transkripsi mengunduh model 80 sampai 250 MB saat pertama kali. Di HP sebaiknya pakai Wi-Fi.
- **Unduh dari tautan** butuh `Jalankan-Windows.bat` (atau `Jalankan-Mac-Linux.command`) yang berjalan
  di laptop, karena situs seperti YouTube tidak mengizinkan browser mengunduh langsung. Saat pendamping
  berjalan, buka aplikasi lewat `http://127.0.0.1:8777`. Di Mac, jika file tidak bisa diklik dua kali, buka
  Terminal di folder itu lalu ketik `bash Jalankan-Mac-Linux.command`.
- Unduh hanya konten yang boleh Anda unduh: milik sendiri, berlisensi bebas, atau sudah mendapat izin pemiliknya.

## Isi repositori

| Berkas | Fungsi |
|---|---|
| `index.html` | Aplikasinya |
| `manifest.webmanifest`, `sw.js`, `icon-*.png`, `icon.svg` | Agar bisa dipasang di layar utama HP |
| `pendamping.py` | Program pendamping untuk unduh dari tautan |
| `Jalankan-Windows.bat`, `Jalankan-Mac-Linux.command` | Menyalakan pendamping (memasang komponen otomatis) |
| `BACA-SAYA.txt` | Panduan singkat versi laptop |

Pustaka yang dipakai (dimuat dari CDN): Transformers.js dan Whisper (transkripsi), Mediabunny (kompres video),
lamejs (MP3), yt-dlp dan ffmpeg (di program pendamping).
