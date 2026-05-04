# Aplikasi POS berbasis TUI (Text User Interface)

Aplikasi POS (Point Of Sales) adalah sebuah aplikasi untuk mengelola transaksi secara efisien

## Tampilan aplikasi

![App preview](screenshot.svg)

## Menambah dan menghapus daftar barang

1. Buka file `constants.py`
2. Ubah bagian ini sesuai format:

   ```python
   PRODUCT_MAP = {
       "<kode-unik>": ("<nama-produk>", <harga-dalam-rupiah>),
   }
   ```

   contoh:

   ```python
   PRODUCT_MAP = {
       "001": ("Indomie Goreng Original", 3100),
       "002": ("Indomie Kari Ayam", 3200),
       "003": ("Indomie Ayam Bawang", 3200),
       ....
   }
   ```

## Install dependencies

install terlebih dahulu paket

```bash
pip install -r requirements.txt
```

## Menjalankan aplikasi

Jalankan dengan perintah

```bash
python main.py
```

## Shortcut yang tersedia

| Windows / Linux | MacOs     | Keterangan                   |
| --------------- | --------- | ---------------------------- |
| `Ctrl + Q`      | `Cmd + Q` | Keluar dari aplikasi         |
| `+`             | `+`       | Menambah Item                |
| `-`             | `-`       | Mengurangi Item              |
| `Ctrl + S`      | `Cmd + S` | Cetak struk / tampilan Print |
| `Ctrl + R`      | `Cmd + R` | Kembali ke awal              |

## Struktur proyek

```
KASIR/
├── .venv/                 # Virtual environment (Python)
├── src/                   # Source code folder
│   ├── constants.py       # Aplikasi constants/config
│   ├── receipt_screen.py  # UI logic untuk struk belanja
│   ├── styled.tcss        # Stylesheet untuk Textual TUI
│   └── utils.py           # Helper functions
├── .gitignore             # File untuk mengabaikan folder git
├── main.py                # Main entry point aplikasi
├── readme.md              # Dokumentasi proyek
├── requirements.txt       # Daftar dependensi library
└── screenshot.svg         # Aset gambar/preview aplikasi
```

## Copyright

@Jalu Nugroho
