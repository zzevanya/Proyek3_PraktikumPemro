from models.mahasiswa import Mahasiswa  # model mahasiswa
from repositories.log_repository import LogRepository  # untuk mencatat log aktivitas


class MahasiswaRepository:  # Semua SQL untuk tabel mahasiswa ada di class ini
    _SELECT = """
        SELECT m.id_mahasiswa, m.nim, m.nama, m.no_hp,
               (SELECT COUNT(*) FROM transaksi t
                 WHERE t.id_mahasiswa = m.id_mahasiswa
                   AND t.status <> 'SELESAI') AS jumlah_trx_aktif
        FROM mahasiswa m
    """  # query dasar: data mahasiswa + jumlah transaksi aktif (subquery), dipakai ulang di bawah

    def __init__(self, database):  # menerima objek Database (untuk koneksi)
        self.database = database

    def tambah(self, mahasiswa):  # INSERT mahasiswa baru
        with self.database.transaksi() as cur:  # COMMIT jika sukses, ROLLBACK jika error
            cur.execute(
                "INSERT INTO mahasiswa (nim, nama, no_hp) VALUES (%s, %s, %s)",
                (mahasiswa.nim, mahasiswa.nama, mahasiswa.no_hp)  # %s = parameter (aman dari SQL Injection)
            )
            id_baru = cur.lastrowid  # ambil ID hasil AUTO_INCREMENT
            LogRepository.tulis(
                cur, f"Tambah Mahasiswa: {mahasiswa.nama} ({mahasiswa.nim})")  # log ikut rollback jika gagal
        return id_baru

    def tampilkan_semua(self):  # SELECT semua mahasiswa
        baris = self.database.kueri(self._SELECT + " ORDER BY m.nim")  # urutkan berdasarkan NIM
        return [Mahasiswa.dari_row(b) for b in baris]  # ubah tiap baris menjadi objek Mahasiswa

    def cari_by_nim(self, nim):  # cari satu mahasiswa berdasarkan NIM persis
        baris = self.database.kueri(self._SELECT + " WHERE m.nim = %s", (nim.strip(),))  # strip buang spasi
        return Mahasiswa.dari_row(baris[0]) if baris else None  # None jika tidak ditemukan

    def cari(self, keyword):  # cari berdasarkan sebagian NIM atau nama
        pola = f"%{keyword.strip()}%"  # tanda % = cocok dengan karakter apa pun (untuk LIKE)
        baris = self.database.kueri(
            self._SELECT + " WHERE m.nim LIKE %s OR m.nama LIKE %s ORDER BY m.nim",
            (pola, pola)  # pola yang sama dipakai untuk NIM dan nama
        )
        return [Mahasiswa.dari_row(b) for b in baris]

    def ubah(self, nim, nama, no_hp):  # UPDATE nama & no HP (NIM tidak diubah)
        with self.database.transaksi() as cur:
            cur.execute(
                "UPDATE mahasiswa SET nama = %s, no_hp = %s WHERE nim = %s",
                (nama, no_hp, nim)
            )
            berhasil = cur.rowcount > 0  # rowcount > 0 berarti ada baris yang cocok
            if berhasil:
                LogRepository.tulis(cur, f"Edit Mahasiswa: {nama} ({nim})")  # catat log hanya jika berhasil
        return berhasil

    def hapus(self, nim):  # DELETE mahasiswa dengan pengecekan aturan bisnis
        """Ditolak jika mahasiswa masih punya transaksi aktif. Mahasiswa yang
        sudah punya riwayat transaksi juga ditolak oleh Foreign Key."""
        with self.database.transaksi() as cur:
            cur.execute("SELECT id_mahasiswa FROM mahasiswa WHERE nim = %s FOR UPDATE", (nim,))  # FOR UPDATE = kunci baris
            baris = cur.fetchone()  # ambil 1 baris hasil
            if baris is None:  # NIM tidak ada
                return False
            cur.execute(
                "SELECT COUNT(*) AS jumlah FROM transaksi "
                "WHERE id_mahasiswa = %s AND status <> 'SELESAI'",
                (baris["id_mahasiswa"],)  # hitung transaksi yang belum selesai
            )
            if cur.fetchone()["jumlah"] > 0:  # masih ada transaksi aktif -> tolak
                raise ValueError("Penghapusan ditolak! Mahasiswa masih memiliki transaksi aktif.")
            cur.execute("DELETE FROM mahasiswa WHERE id_mahasiswa = %s", (baris["id_mahasiswa"],))  # hapus data
            LogRepository.tulis(cur, f"Hapus Mahasiswa: {nim}")
        return True
