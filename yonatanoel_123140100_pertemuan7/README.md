# Katalog Perpustakaan

Tugas Praktikum PAW Pertemuan 7 · Teknik Informatika ITERA · Semester Gasal 2026/2027

| Identitas | Keterangan |
| --- | --- |
| Nama lengkap | Yonatanoel Petra Hutabarat |
| NIM | 123140100 |
| Kelas praktikum | RB |

Katalog Perpustakaan adalah REST API untuk mengelola buku dan kategori. Backend menggunakan Pyramid, SQLAlchemy, PostgreSQL, Alembic, dan Marshmallow. Frontend bonus menggunakan React JSX, React Router, Vite, Tailwind CSS, dan Fetch API.

## Model dan relasi

Relasi **Kategori 1 → N Buku** ditetapkan melalui foreign key wajib `books.category_id → categories.id`. SQLAlchemy menyediakan navigasi dua arah melalui `Category.books` dan `Book.category`.

| Model | Data utama | Aturan |
| --- | --- | --- |
| `Category` | `id`, `name`, `description` | Nama unik dengan panjang 2–80 karakter. Deskripsi opsional, maksimal 300 karakter. |
| `Book` | `id`, `code`, `title`, `author`, `publication_year`, `category_id` | Kode unik dengan panjang 3–24 karakter. Judul dan penulis wajib diisi. Tahun terbit harus berupa bilangan bulat dari 1 hingga 9999. Kategori harus tersedia. |

Pembuatan dan perubahan data melewati `Schema.load()`. Respons baca, tambah, dan ubah diserialisasi melalui `Schema.dump()`, termasuk ringkasan kategori pada respons buku. API merapikan spasi di awal dan akhir teks serta mengubah kode buku menjadi huruf kapital. `id`, `created_at`, dan `updated_at` dikelola server.

Views menangani HTTP dan memanggil service layer. Services menjalankan operasi SQLAlchemy serta menangani duplikasi dan konflik relasi. Transaksi dikelola per permintaan melalui `pyramid_tm`. Penghapusan menghapus baris dari katalog. PostgreSQL menolak penghapusan kategori selama masih ada buku yang merujuk ke kategori tersebut.

## Struktur proyek

```text
yonatanoel_123140100_pertemuan7/
├── .env.example
├── .gitignore
├── development.ini
├── pyproject.toml
├── README.md
├── library_api/
│   ├── __init__.py               # Aplikasi Pyramid dan respons CORS
│   ├── database.py               # Konfigurasi PostgreSQL dan sesi
│   ├── routes.py
│   ├── models/                   # Category, Book, metadata
│   ├── schemas/                  # Validasi dan serialisasi Marshmallow
│   ├── services/                 # Operasi data dan aturan relasi
│   ├── views/                    # Handler HTTP
│   ├── alembic/                  # Migrasi dan revisi skema
│   └── scripts/initialize_db.py  # Data contoh
├── tests/                        # pytest dan WebTest
└── frontend/                     # Bonus React
```

## Menjalankan backend

Buka terminal di root repositori. Gunakan Python 3.10–3.13 sesuai rekomendasi modul dan siapkan PostgreSQL yang sedang berjalan.

### 1. Instal dependensi

Windows PowerShell

```powershell
cd yonatanoel_123140100_pertemuan7
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[testing]"
Copy-Item .env.example .env
```

Linux atau macOS

```bash
cd yonatanoel_123140100_pertemuan7
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[testing]"
cp .env.example .env
```

### 2. Siapkan PostgreSQL dan konfigurasi

Buat database khusus untuk tugas ini. Perintah berikut memakai akun PostgreSQL `postgres`. Gunakan akun atau port yang sesuai dengan konfigurasi lokal.

```text
psql -h localhost -p 5432 -U postgres -d postgres -c "CREATE DATABASE paw_library_db;"
```

Di Windows, jika `psql` belum tersedia di PATH, jalankan melalui pgAdmin atau gunakan path lengkap ke `psql.exe` dari folder instalasi PostgreSQL. Jika database sudah dibuat, lanjutkan langsung ke konfigurasi.

Isi `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, dan `DB_NAME` pada `.env` sesuai koneksi lokal. Untuk frontend bonus, gunakan `CORS_ORIGIN=http://localhost:5173`. File `.env.example` adalah template yang dapat diunggah.

### 3. Migrasi, data contoh, dan jalankan server

```text
alembic -c development.ini upgrade head
alembic -c development.ini current
python -m library_api.scripts.initialize_db
pserve development.ini
```

Skrip data contoh mengisi dua kategori dan empat buku dengan memeriksa nama serta kode yang sudah ada. Server Pyramid tersedia di `http://localhost:6543`.

## Endpoint API

Gunakan awalan `http://localhost:6543/api/v1`. Endpoint `GET /` di luar awalan ini memeriksa apakah server berjalan.

| Method | Kategori | Buku | Respons sukses |
| --- | --- | --- | --- |
| GET | `/categories` | `/books` | `200 OK` dan daftar data |
| POST | `/categories` | `/books` | `201 Created` dan data baru |
| GET | `/categories/{id}` | `/books/{id}` | `200 OK` dan detail |
| PUT | `/categories/{id}` | `/books/{id}` | `200 OK` dan data terbaru |
| DELETE | `/categories/{id}` | `/books/{id}` | `204 No Content` |

`PUT` mengubah field yang dikirim. API mengembalikan `400` untuk data invalid atau kategori rujukan yang tidak tersedia, `404` untuk ID yang tidak ditemukan, dan `409` untuk kode/nama duplikat atau kategori yang masih dipakai. Pesan validasi menggunakan format `{"errors": {"field": ["pesan"]}}`.

### Contoh uji manual di PowerShell

Jalankan di terminal kedua ketika Pyramid sudah aktif.

```powershell
$api = 'http://localhost:6543/api/v1'
$kategori = Invoke-RestMethod -Method Post -Uri "$api/categories" -ContentType 'application/json' -Body '{"name":"Referensi Praktikum"}'
$payload = @{
    code = 'REF-101'
    title = 'Dasar Basis Data'
    author = 'Rina Putri'
    publication_year = 2024
    category_id = $kategori.id
} | ConvertTo-Json
$buku = Invoke-RestMethod -Method Post -Uri "$api/books" -ContentType 'application/json' -Body $payload
Invoke-RestMethod -Method Get -Uri "$api/books"
Invoke-RestMethod -Method Get -Uri "$api/books/$($buku.id)"
Invoke-RestMethod -Method Put -Uri "$api/books/$($buku.id)" -ContentType 'application/json' -Body '{"publication_year":2025}'
Invoke-RestMethod -Method Delete -Uri "$api/books/$($buku.id)"
Invoke-RestMethod -Method Delete -Uri "$api/categories/$($kategori.id)"
```

Contoh GET dengan Bash adalah `curl -i http://localhost:6543/api/v1/books`.

## Pengujian otomatis

Jalankan pengujian dari folder tugas dengan virtual environment aktif.

```text
python -m pytest -v
```

Fixture menjalankan revisi Alembic pada database SQLite sementara dengan foreign key aktif. Pengujian HTTP melalui WebTest mencakup CRUD kedua entitas, perpindahan kategori, validasi payload, konflik dan rollback, serta preflight CORS.

Pada verifikasi tugas, 14 pengujian pytest lulus. Migrasi dan operasi CRUD juga berhasil pada PostgreSQL sementara. `alembic check` mengonfirmasi bahwa skema migrasi sesuai dengan metadata model.

## Frontend bonus

Jalankan backend terlebih dahulu. Dalam terminal terpisah gunakan Node.js 20.19+ atau 22.12+, lalu jalankan perintah ini dari folder tugas.

```text
cd frontend
npm ci
npm run dev
```

Buka `http://localhost:5173`. Gunakan menu **Buku** dan **Kategori** untuk mencari, melihat detail, menambah, mengubah, dan menghapus data. Buat satu kategori terlebih dahulu jika katalog kosong. Form menampilkan pesan validasi dari API ketika data ditolak.

Frontend memakai `http://localhost:6543/api/v1` secara default. Untuk mengganti alamat, isi `VITE_API_URL` di `frontend/.env` dengan URL yang mencakup `/api/v1`, lalu mulai ulang Vite. Perintah `npm run build` membuat build frontend di `frontend/dist/`.

Build Vite berhasil. Integrasi React dengan Pyramid diuji di Edge dengan membuat kategori dan buku, membuka detail, mengubah tahun terbit, memeriksa konflik penghapusan kategori, dan menghapus data uji.

[Modul resmi Pertemuan 7](https://praktikum-paw20262027.vercel.app/pertemuan/7)
