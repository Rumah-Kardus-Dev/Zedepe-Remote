# Zedepe Remote

**Kontrol PC atau laptop Windows langsung dari browser HP melalui jaringan lokal.** Tidak perlu memasang aplikasi tambahan di HP dan tidak membutuhkan layanan cloud.

<p align="center">
  <img src="https://img.shields.io/badge/Version-1.4.5-blue?style=for-the-badge" alt="Version 1.4.5">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=for-the-badge&logo=windows" alt="Windows 10/11">
  <img src="https://img.shields.io/badge/Developer-Rumah%20Kardus%20Dev-black?style=for-the-badge" alt="Developer: Rumah Kardus Dev">
</p>

---

## Daftar Isi

- [Fitur](#fitur)
- [Persyaratan](#persyaratan)
- [Build dan Instalasi](#build-dan-instalasi)
- [Penggunaan](#penggunaan)
- [Perintah CLI](#perintah-cli)
- [Konfigurasi](#konfigurasi)
- [Arsitektur](#arsitektur)
- [Keamanan](#keamanan)
- [Troubleshooting](#troubleshooting)

## Fitur

### 🎛️ Deck
- Macro kombinasi 2 sampai 10 tombol, ditekan bersamaan atau berurutan.
- Shortcut aplikasi dengan ikon aslinya.
- Opsi menjalankan aplikasi sebagai administrator.
- Soundboard dengan dukungan berbagai format audio (MP3, WAV, FLAC, M4A, OGG, dan lainnya), termasuk audio dari file video.
- Mendukung hingga 100 tombol.

### 🖥️ Control
- Kontrol volume secara realtime.
- Pengaturan kecerahan layar.
- Kontrol media.
- Manajemen jendela aplikasi (window).

### ⌨️ Keyboard & Mouse
- Numpad lengkap, dengan status NumLock mengikuti PC.
- Backspace, Space, dan tombol panah di sekitar kolom input.
- Touchpad untuk mengontrol kursor.
- Input teks langsung dari HP.
- Sesi input otomatis berakhir saat keyboard HP ditutup.
- Tombol modifier.
- Dukungan tombol fungsi F1–F12.

### 📁 Storage
- Susunan seperti File Explorer, dengan opsi mengingat folder terakhir.
- Ikon sesuai jenis file, serta thumbnail gambar (termasuk HEIC), video, dan cover audio. File `.exe` dan shortcut memakai ikon aslinya.
- File manager dengan fitur Quick Access.
- Upload dan download file.
- Salin dan pindahkan file.
- Membuat dan mengekstrak ZIP.
- Editor teks bawaan.

### 🎵 Music Player
- Favorites, Playlists, Albums, Artists, dan Folders, dengan pengurutan dan putar semua.
- Memutar musik dari folder di PC, suaranya keluar dari PC tanpa membuka jendela apa pun.
- Subfolder menjadi folder sortir, lengkap dengan cover album, pencarian, shuffle, dan repeat.
- Mendukung MP3, FLAC, WAV, M4A, OGG, Opus, WMA, dan format lainnya.

### 🔐 Keamanan dan Personalisasi
- Saklar tema siang dan malam beranimasi.
- Login menggunakan PIN.
- Sesi login tersimpan.
- Otomatis logout dari semua perangkat saat PIN diganti.
- Tampilan Light Mode dan Dark Mode.
- Tampilan responsif untuk HP, tablet, dan komputer.
- Mode layar penuh.

## Persyaratan

| Komponen | Persyaratan |
|---|---|
| Sistem Operasi | Windows 10 / 11 |
| Hak Akses | Akun administrator |
| Python | Versi 3.10 atau lebih baru (hanya untuk build) |
| Inno Setup | Dipasang otomatis melalui winget jika belum tersedia |

## Build dan Instalasi

### 1. Build aplikasi

Jalankan file `build.bat` dari direktori proyek:

```bat
build.bat
```

### 2. Lokasi installer

Setelah proses build selesai, file installer tersedia di:

```text
output\zedepe_remote_v1.4.5.exe
```

Jalankan installer dan ikuti proses instalasi. Lokasi instalasi dapat dipilih (default `C:\Zedepe Remote`), dan harus berupa folder baru atau kosong. Masukkan PIN yang akan digunakan untuk mengakses panel.

## Penggunaan

### 1. Menjalankan aplikasi

Buka CMD baru, kemudian jalankan:

```bat
zr start
```

### 2. Mengakses dari HP

Pastikan HP dan PC terhubung ke jaringan Wi-Fi yang sama, kemudian buka browser HP dan akses:

```text
http://pc.local
```

Alamat tersebut dapat disesuaikan melalui konfigurasi `DOMAIN` dan `PORT` di file `.env`.

## Perintah CLI

| Perintah | Keterangan |
|---|---|
| `zr start` | Memasang dan menjalankan service. Otomatis aktif setiap booting. |
| `zr stop` | Menghentikan seluruh proses dan menghapus service. |
| `zr status` | Memeriksa status service dan panel. |
| `zr config` | Membuka file konfigurasi `.env`. |
| `zr uninstall` | Menghapus aplikasi. |

## Konfigurasi

File konfigurasi `.env` berada di folder instalasi. Untuk lokasi default:

```text
C:\Zedepe Remote\database\.env
```

Setelah mengubah konfigurasi, restart service agar perubahan diterapkan:

```bat
zr stop
zr start
```

### Daftar konfigurasi

| Key | Fungsi |
|---|---|
| `PIN` | PIN login berupa angka, minimal 6 digit (wajib). |
| `DOMAIN` | Nama domain mDNS yang harus berakhiran `.local`. |
| `PORT` | Port panel web. Default: `80`. |
| `SESSION_DAYS` | Durasi berlaku sesi login. |
| `LOGIN_ATTEMPTS` | Batas percobaan login dengan PIN yang salah. |
| `LOCK_SECONDS` | Durasi penguncian setelah batas kesalahan PIN tercapai. |
| `MOUSE_SPEED` | Pengali kecepatan pergerakan mouse. |
| `MAX_SHORTCUTS` | Batas jumlah tombol Deck (maksimal 100). |
| `PROTECTED` | Daftar folder tambahan yang bersifat read-only, dipisahkan menggunakan `;`. |

### Backup

Semua pengaturan ada di folder `database` di dalam folder instalasi: `.env`, `deck.json`, `music.json`, dan folder `sounds`. Cukup salin folder tersebut.

## Arsitektur

Zedepe Remote menggunakan pendekatan Windows Service dan User Session Agent.

Windows Service berjalan pada **Session 0**, sehingga tidak dapat berinteraksi langsung dengan desktop pengguna. Oleh karena itu, service hanya bertugas menjalankan proses agen pada sesi pengguna Windows yang sedang login.

Agen tersebut menangani:

- Web server menggunakan `aiohttp`.
- Komunikasi realtime menggunakan WebSocket.
- Pengumuman dan penemuan perangkat melalui mDNS.
- Autentikasi serta kontrol sistem Windows.
- Konversi audio soundboard menggunakan `PyAV` (FFmpeg).

### Struktur file utama

| File | Fungsi |
|---|---|
| `zr.py` | CLI dan pengelolaan Windows Service. |
| `app.py` | Web server, autentikasi, dan kontrol sistem. |
| `storage.py` | API untuk pengelolaan file. |
| `storage.js` | Antarmuka file manager. |
| `index.html` | Antarmuka utama aplikasi. |
| `setup.iss` | Konfigurasi installer Inno Setup. |
| `build.bat` | Script otomatisasi proses build. |

## Kredit

Logo bahasa pemrograman pada ikon file berasal dari [Devicon](https://github.com/devicons/devicon) (lisensi MIT). Setiap logo adalah merek dagang pemiliknya.

## Keamanan

> [!WARNING]
> Zedepe Remote memiliki akses administrator ke PC Windows. Koneksi panel saat ini menggunakan HTTP tanpa enkripsi.

Untuk menjaga keamanan perangkat:

- Gunakan hanya pada jaringan lokal yang tepercaya.
- Jangan melakukan port forwarding untuk membuka panel ke internet.
- Jangan membagikan PIN akses kepada orang lain.
- Jangan mengunggah atau melakukan commit file `.env` ke repository publik.

## Troubleshooting

### Panel tidak dapat diakses

Jalankan perintah berikut untuk memeriksa status aplikasi:

```bat
zr status
```

Periksa juga file log di folder instalasi. Untuk lokasi default:

```text
C:\Zedepe Remote\zr.log
```

### Domain `pc.local` tidak dapat dibuka

Pastikan perangkat berada pada jaringan yang sama. Coba akses panel menggunakan alamat IP lokal PC:

```text
http://192.168.x.x
```

Ganti alamat tersebut dengan IP lokal PC yang sebenarnya.

### Panel tidak aktif setelah komputer dinyalakan

Panel baru aktif setelah pengguna berhasil login ke Windows karena agen berjalan pada sesi pengguna yang sedang aktif.

---

<p align="center">
  <strong>Developed by Rumah Kardus Dev</strong>
</p>
