from models.alat import Alat
from repositories.log_repository import LogRepository

# Alat dianggap dipinjam jika masih ada detail transaksi yang belum kembali.
_DIPINJAM = ("EXISTS (SELECT 1 FROM detail_transaksi d "
            "WHERE d.id_alat = a.id_alat AND d.sudah_kembali = 0)")

class AlatRepository:
    _SELECT = f"""
        SELECT a.id_alat, a.kode_alat, a.nama_alat, a.id_kategori,
        k.nama_kategori, a.kondisi, {_DIPINJAM} AS sedang_dipinjam
        FROM alat a
        JOIN kategori k ON k.id_kategori = a.id_kategori
    """
    
    def __init__(self, database):       #menyimpan koneksi databse untuk digunakan dalam operasi tabel alat
        self.database = database
    
    def _ambil(self, kondisi_where="", params=()):      #menjalankan kueri SELECT dan mengubah hasilnya menajdi daftar objek alat
        sql = self._SELECT + kondisi_where + " ORDER BY a.kode_alat"
        return [Alat.dari_row(b) for b in self.database.kueri(sql, params)]
    
    def tambah(self, alat):         #menyimpan alat baru ke databse
        with self.database.transaksi() as cur:
            cur.execute(
                """INSERT INTO alat (kode_alat, nama_alat, id_kategori, kondisi)
                    VALUES (%s, %s, %s, %s)""",
                (alat.kode_alat, alat.nama_alat, alat.id_kategori, alat.kondisi.value)
            )
            id_baru = cur.lastrowid
            LogRepository.tulis(cur, f"Alat {alat.nama_alat} ({alat.kode_alat}) ditambahkan")
        return id_baru
    
    def tampilkan_semua(self):      #mengambil seluruh daftar alat urut kode
        return self._ambil()

    def cari_by_kode(self, kode_alat):      #mencari alat berdasarkan kode
        hasil = self._ambil(" WHERE a.kode_alat = %s", (kode_alat.strip(),))
        return hasil[0] if hasil else None

    def cari(self, keyword):            #mencari alat berdasarkan kata kunci yang cocok
        pola = f"%{keyword.strip()}%"
        return self._ambil(
            " WHERE a.kode_alat LIKE %s OR a.nama_alat LIKE %s OR k.nama_kategori LIKE %s",
            (pola, pola, pola)
        )
    
    def tampilkan_tersedia(self):       #mengambil daftar alat yang kondisi baik dan sedang tidak dipinjam
        return self._ambil(f" WHERE a.kondisi = 'Baik' AND NOT {_DIPINJAM}")
    
    def tampilkan_dipinjam(self):       #mengambil daftar alat yang masih dipinjam
        return self._ambil(f" WHERE {_DIPINJAM}")
    
    def tampilkan_rusak(self):      #mengambil daftar alat yang rusak
        return self._ambil(" WHERE a.kondisi <> 'Baik'")
    
    def ubah(self, kode_alat, nama_baru, id_kategori_baru):     #memperbarui nama dan kategori alat berdasarkan kode
        with self.database.transaksi() as cur:
            cur.execute(
                "UPDATE alat SET nama_alat = %s, id_kategori = %s WHERE kode_alat = %s",
                (nama_baru, id_kategori_baru, kode_alat)
            )
            berhasil = cur.rowcount > 0
            if berhasil:
                LogRepository.tulis(cur, f"Alat {kode_alat} diubah")
        return berhasil
    
    def ubah_kondisi(self, kode_alat, kondisi):      #memperbarui status kondisi alat berdasarkan kode 
        with self.database.transaksi() as cur:
            cur.execute(
                "UPDATE alat SET kondisi = %s WHERE kode_alat = %s",
                (kondisi.value, kode_alat)
            )
            berhasil = cur.rowcount > 0
            if berhasil:
                LogRepository.tulis(
                    cur, f"Kondisi alat {kode_alat} diubah menjadi {kondisi.value}")
        return berhasil
    
    def hapus(self, kode_alat):             #menghapus data alat berdasarkan kode jika sedang tidak dipinjam
        with self.database.transaksi() as cur:
            cur.execute("SELECT id_alat FROM alat WHERE kode_alat = %s FOR UPDATE", (kode_alat,))
            baris = cur.fetchone()
            if baris is None:
                return False
            
            cur.execute(
                "SELECT COUNT(*) AS jumlah FROM detail_transaksi "
                "WHERE id_alat = %s AND sudah_kembali = 0", (baris["id_alat"],)
            )
            if cur.fetchone()["jumlah"] > 0:
                raise ValueError("Penghapusan ditolak! Alat masih tercatat dalam transaksi aktif.")
            cur.execute("DELETE FROM alat WHERE id_alat = %s", (baris["id_alat"],))
            LogRepository.tulis(cur, f"Alat {kode_alat} dihapus")
        return True