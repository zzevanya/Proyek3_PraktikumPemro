from models.kategori import Kategori
from repositories.log_repository import LogRepository

class KategoriRepository:
    def __init__(self, database):
        self.database = database
    
    def tambah(self, kategori):     #menyimpan data kategori baru ke databse, mencatat log, lalu mengembalikkan id barunya
        with self.database.transaksi() as cur:
            cur.execute(
                "INSERT INTO kategori (kode_kategori, nama_kategori) VALUES (%s, %s)",
                (kategori.kode_kategori, kategori.nama_kategori)
            )
            id_baru = cur.lastrowid
            LogRepository.tulis(
                cur, f"Tambah Kategori: {kategori.nama_kategori} ({kategori.kode_kategori})")
        return id_baru

    def tampilkan_semua(self):      #mengambil seluruh data kategori urut kode dan menggubahnya menjadi daftar objek kateggori
        baris = self.database.kueri(
            "SELECT id_kategori, kode_kategori, nama_kategori "
            "FROM kategori ORDER BY kode_kategori"
        )
        return [Kategori.dari_row(b) for b in baris]

    def cari_by_kode(self, kode_kategori):      #mencari kategori berdasarkan kode
        baris = self.database.kueri(
            "SELECT id_kategori, kode_kategori, nama_kategori "
            "FROM kategori WHERE kode_kategori = %s", (kode_kategori.strip(),)
        )
        return Kategori.dari_row(baris[0]) if baris else None

    def ubah(self, kode_kategori, nama_baru):       #memperbarui nama kategori berdasarkan kode, mencatat log jika berhasil
        with self.database.transaksi() as cur:
            cur.execute(
                "UPDATE kategori SET nama_kategori = %s WHERE kode_kategori = %s",
                (nama_baru, kode_kategori)
            )
            berhasil = cur.rowcount > 0
            if berhasil:
                LogRepository.tulis(cur, f"Ubah Kategori: {kode_kategori}")
        return berhasil

    def hapus(self, kode_kategori):             #menghapus data kategori berdasarkan kode
        with self.database.transaksi() as cur:
            cur.execute("DELETE FROM kategori WHERE kode_kategori = %s", (kode_kategori,))
            berhasil = cur.rowcount > 0
            if berhasil:
                LogRepository.tulis(cur, f"Hapus Kategori: {kode_kategori}")
        return berhasil