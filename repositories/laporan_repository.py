class LaporanRepository:  # Laporan yang menggabungkan beberapa tabel dengan SQL JOIN
    """Laporan yang menggabungkan beberapa tabel dengan SQL JOIN."""

    def __init__(self, database):  # menerima objek Database (untuk koneksi)
        self.database = database

    def peminjaman_lengkap(self):  # laporan seluruh peminjaman (INNER JOIN 5 tabel)
        """INNER JOIN: transaksi - mahasiswa - detail - alat - kategori."""
        return self.database.kueri(
            """SELECT t.kode_transaksi, m.nim, m.nama, a.kode_alat, a.nama_alat,
                      k.nama_kategori, t.tanggal_pinjam, t.batas_kembali,
                      d.sudah_kembali, d.tanggal_kembali, d.kondisi_kembali
               FROM transaksi t
               JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
               JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
               JOIN alat a ON a.id_alat = d.id_alat
               JOIN kategori k ON k.id_kategori = a.id_kategori
               ORDER BY t.id_transaksi, a.kode_alat"""
        )  # JOIN menyambung tabel lewat Foreign Key; hasilnya list of dict, urut per transaksi

    def ringkasan_per_kategori(self):  # rekap jumlah alat tiap kategori (LEFT JOIN)
        """LEFT JOIN: kategori tanpa alat tetap tampil dengan jumlah 0."""
        return self.database.kueri(
            """SELECT k.kode_kategori, k.nama_kategori,
                      COUNT(a.id_alat) AS jumlah_alat,
                      COALESCE(SUM(CASE WHEN a.kondisi = 'Baik'
                                        THEN 1 ELSE 0 END), 0) AS jumlah_baik,
                      COALESCE(SUM(CASE WHEN a.kondisi <> 'Baik'
                                        THEN 1 ELSE 0 END), 0) AS jumlah_rusak
               FROM kategori k
               LEFT JOIN alat a ON a.id_kategori = k.id_kategori
               GROUP BY k.id_kategori, k.kode_kategori, k.nama_kategori
               ORDER BY k.kode_kategori"""
        )  # LEFT JOIN: kategori kosong tetap muncul; CASE WHEN menghitung alat baik/rusak; COALESCE ganti NULL jadi 0
