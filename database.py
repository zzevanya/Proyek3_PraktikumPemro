import os
from contextlib import contextmanager
from pathlib import Path
import pymysql
from pymysql.constants import CLIENT

class Database:     #Mengelola konfigurasi, koneksi, dan pembuatan tabel database.
    NAMA_DATABASE = "lab_peminjaman"
    FILE_SCHEMA = Path(__file__).with_name("schema.sql")
    TABEL_WAJIB = [
    "kategori", "mahasiswa", "alat",
    "transaksi", "detail_transaksi", "log_aktivitas",
    ]
    
    def __init__(self):
        self.config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
        "autocommit": False,
        "client_flag": CLIENT.FOUND_ROWS,
        }
        
    def connect_server(self):   #Koneksi ke server MySQL tanpa memilih database.
        return pymysql.connect(**self.config)
    
    def connect(self):  #Koneksi ke database lab_peminjaman.
        return pymysql.connect(database=self.NAMA_DATABASE, **self.config)
    
    @contextmanager
    def transaksi(self):    #Membuka koneksi + cursor. COMMIT jika sukses, ROLLBACK jika gagal.
        conn = self.connect()
        try:
            with conn.cursor() as cur:
                yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
            
    def kueri(self, sql, params=()):    #Menjalankan SELECT dan mengembalikan semua baris (list of dict).
        conn = self.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()
        finally:
            conn.close()
            
    def ambil_semua(self, sql, params=()):
        return self.kueri(sql, params)
            
    def _baca_perintah_tabel(self): #Membaca perintah CREATE TABLE dari schema.sql.
        baris = []
        with open(self.FILE_SCHEMA, encoding="utf-8") as berkas:
            for teks in berkas:
                if not teks.strip().startswith("--"):
                    baris.append(teks)
        perintah = "".join(baris).split(";")
        return [p.strip() for p in perintah
                if p.strip().upper().startswith("CREATE TABLE")]
        
    def setup(self):    #Membuat database dan seluruh tabel (aman dijalankan berulang).
        conn = self.connect_server()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    f"CREATE DATABASE IF NOT EXISTS {self.NAMA_DATABASE} "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
                    )
            conn.commit()
        finally:
            conn.close()
        with self.transaksi() as cur:
            for perintah in self._baca_perintah_tabel():
                cur.execute(perintah)
        return self.daftar_tabel()
        
    def daftar_tabel(self):
        baris = self.kueri("SHOW TABLES")
        return [list(b.values())[0] for b in baris]
        
    def daftar_relasi(self):    #Foreign Key yang terdaftar (hubungan antartabel).
        sql = """SELECT TABLE_NAME AS tabel, COLUMN_NAME AS kolom,
                        REFERENCED_TABLE_NAME AS tabel_induk,
                        REFERENCED_COLUMN_NAME AS kolom_induk
                FROM information_schema.KEY_COLUMN_USAGE
                WHERE TABLE_SCHEMA = %s
                    AND REFERENCED_TABLE_NAME IS NOT NULL
                ORDER BY TABLE_NAME, COLUMN_NAME"""
        return self.kueri(sql, (self.NAMA_DATABASE,))
        
    def cek_koneksi(self):      #Mengembalikan (status, keterangan). status: OK | SERVER_MATI | DB_BELUM_ADA | TABEL_BELUM_LENGKAP
        try:
            conn = self.connect_server()
        except pymysql.MySQLError as error:
            return "SERVER_MATI", self.terjemahkan_error(error)
            
        try:
            with conn.cursor() as cur:
                cur.execute("SHOW DATABASES LIKE %s", (self.NAMA_DATABASE,))
                if cur.fetchone() is None:
                    return "DB_BELUM_ADA", "Database belum dibuat."
        finally:
            conn.close()
        ada = set(self.daftar_tabel())
        kurang = [t for t in self.TABEL_WAJIB if t not in ada]
        if kurang:
            return "TABEL_BELUM_LENGKAP", "Tabel belum ada: " + ", ".join(kurang)
        return "OK", "Koneksi dan tabel siap."
        
        # ---------- penerjemah pesan error ----------
    @staticmethod
    def terjemahkan_error(error):   #Mengubah exception menjadi pesan yang mudah dipahami.
        if isinstance(error, ValueError):
            return f"Gagal: {error}"
        
        kode = error.args[0] if error.args and isinstance(error.args[0], int) else None
        pesan = {
            1062: "Data duplikat: NIM / kode / nama tersebut sudah digunakan.",
            1451: "Data tidak dapat dihapus/diubah karena masih dipakai tabel lain.",
            1452: "Data referensi (Foreign Key) tidak ditemukan.",
            1146: "Tabel belum dibuat. Jalankan menu 'Setup Database' terlebih dahulu.",
            1049: "Database belum dibuat. Jalankan menu 'Setup Database' terlebih dahulu.",
            1045: "Akses ditolak. Periksa user/password MySQL pada database.py.",
            2003: "Tidak dapat terhubung ke MySQL. Buka XAMPP lalu klik Start pada MySQL.",
            2006: "Koneksi ke MySQL terputus. Pastikan MySQL di XAMPP masih berjalan.",
        }
        if kode in pesan:
            return pesan[kode]
        return f"Operasi database gagal: {error}"