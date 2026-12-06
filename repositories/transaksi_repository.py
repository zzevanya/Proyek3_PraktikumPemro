from datetime import date

from models.alat import Alat
from models.detail_transaksi import DetailTransaksi
from models.enums import StatusTransaksi
from models.mahasiswa import Mahasiswa
from repositories.log_repository import LogRepository

class TransaksiRepository:
    def __init__(self, database):
        self.database = database
        
    def buat(self, transaksi):
        """Mambuat transaksi + seluruh detai alat dalam SATU transaksi database.
        jika satu alat gagal divalidasi, semuanya di-roolback."""
        with self.database.transaksi() as cur:
            cur.execute(
                "SELECT id_mahasiswa FROM mahasiswa WHERE nim = %s FOR UPDATE",
                (transaksi.nim,)
            )
            mhs = cur.fetchone()
            if mhs is None:
                raise ValueError(f"Mahasiswa dengan NIM {transaksi.nim} tidak ditemukan.")
            
            cur.execute(
                "SELECT COUNT(*) AS jumlah FROM transaksi "
                "WHERE id_mahasiswa = %s AND status = %s",
                (mhs["id_mahasiswa"], StatusTransaksi.SELESAI.value)
            )
            if cur.fetchone()["jumlah"] >= Mahasiswa.MAKS_TRANSAKSI:
                raise ValueError(
                    f"mahasiswa sudah memiiki {Mahasiswa.MAKS_TRANSAKSI} transaksi aktif."
                )
                
            daftar_id_alat = []
            for detail in transaksi.daftar_detail:
                cur.execute(
                    """SELECT a.id_alat, a.kode_alat, a.nama_alat, a.id_kategori,
                              a.kondisi,
                              EXISTS (SELECT 1 FROM detail_transaksi d
                                      WHERE d.id_alat = a.id_alat
                                        AND d.sudah_kembali = 0) AS sedang_dipinjam
                       FROM alat a WHERE a.kode_alat = %s FOR UPDATE""",
                    (detail.kode_alat,)
                )
                baris = cur.fetchone()
                if baris is None:
                    raise ValueError(f"Alat {detail.kode_alat} tidak ditemukan.")
                alat = Alat.dari_row(baris)
                if not alat.is_tersedia:
                    raise ValueError(
                        f"Alat {alat.kode_alat} ({alat.nama_alat}) tidak tersedia: "
                        f"{alat.status_teks()}."
                        )
                daftar_id_alat.append(alat.id_alat)
                
            cur.execute(
                 """INSERT INTO transaksi
                       (kode_transaksi, id_mahasiswa, tanggal_pinjam, batas_kembali, status)
                   VALUES (%s, %s, %s, %s, %s)""",
                (transaksi.kode_transaksi, mhs["id_mahasiswa"], transaksi.tanggal_pinjam,
                 transaksi.batas_kembali, transaksi.status.value)
            )
            id_transaksi = cur.lastrowid
            
            for id_alat in daftar_id_alat:
                cur.execute(
                    "INSERT INTO detail_transaksi (id_transaksi, id_alat) VALUES (%s, %s)",
                    (id_transaksi, id_alat)
                )
            LogRepository.tulis(
                cur, f"Buat Transaksi: ID {transaksi.kode_transaksi} oleh NIM {transaksi.nim}")
        return id_transaksi
    
    def kembalikan(self, kode_transaksi, kode_alat, kondisi, tanggal:None):
        """mangembalikan satu alat (boleh sebagian) dan memperbarui status transaksi."""
        tanggal = tanggal or date.today()
        with self.database.transaksi() as cur:
            cur.execute(
                "SELECT id_transaksi FROM transaksi WHERE kode_transaksi = %s FOR UPDATE",
                (kode_transaksi,)
            )
            trx = cur.fetchone()
            if trx is None:
                raise ValueError(f"Transaksi {kode_transaksi} tidak ditemukan.")
            
            cur.execute(
                "SELECT COUNT(*) AS jumlah FROM transaksi "
                "WHERE id_transaksi = %s AND tanggal_pinjam <= %s",
                (trx["id_transaksi"], tanggal)
            )
            if cur.fetchone()["jumlah"] == 0:
                raise ValueError("Tanggal pengembalian tidak boleh sebelum tanggal peminjaman.")
            
            
            cur.execute(
                 """SELECT d.id_detail, d.id_alat, d.sudah_kembali
                   FROM detail_transaksi d
                   JOIN alat a ON a.id_alat = d.id_alat
                   WHERE d.id_transaksi = %s AND a.kode_alat = %s FOR UPDATE""",
                (trx["id_transaksi"], kode_alat)
            )
            detail = cur.fetchone()
            if detail is None:
                raise ValueError(f"Alat {kode_alat} tidak ada dalam transaksi {kode_transaksi}.")
            if detail["sudah_kembali"]:
                raise ValueError(f"Alat {kode_alat} sudah dikembalikan sebelumnya.")
            
            cur.execute(
                """UPDATE detail_transaksi
                   SET sudah_kembali = 1, tanggal_kembali = %s, kondisi_kembali = %s
                   WHERE id_detail = %s""",
                (tanggal, kondisi.value, detail["id_detail"])
            )
            
            cur.execute(
                "UPDATE alat SET kondisi = %s WHERE id_alat = %s",
                (kondisi.value, detail["id_alat"])
            )
            
            cur.execute(
                """SELECT COUNT(*) AS total,
                          COALESCE(SUM(sudah_kembali), 0) AS kembali
                   FROM detail_transaksi WHERE id_transaksi = %s""",
                (trx["id_transaksi"],)
            )
            hitung = cur.fetchone()
            total, kembali = int(hitung["total"]), int(hitung["kembali"])
            if kembali == 0:
                status = StatusTransaksi.DIPINJAM
            elif kembali < total:
                status = StatusTransaksi.SEBAGIAN_DIKEMBALIKAN
            else:
                status = StatusTransaksi.SELESAI
            cur.execute(
                "UPDATE transaksi SET status = %s WHERE id_transaksi = %s",
                (status.value, trx["id_transaksi"])
            )
            LogRepository.tulis(
                cur, f"Pengembalian Alat: {kode_alat} pada Transaksi {kode_transaksi}")
        return status
    
    
    def tampilkan_semua(self):
        return self.database.kueri(
            """SELECT t.kode_transaksi, m.nim, m.nama, t.tanggal_pinjam,
                      t.batas_kembali, t.status,
                      COUNT(d.id_detail) AS jumlah_alat,
                      COALESCE(SUM(d.sudah_kembali), 0) AS jumlah_kembali
               FROM transaksi t
               JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
               LEFT JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
               GROUP BY t.id_transaksi, t.kode_transaksi, m.nim, m.nama,
                        t.tanggal_pinjam, t.batas_kembali, t.status
               ORDER BY t.id_transaksi"""
        )

    def detail(self, kode_transaksi):
        baris = self.database.kueri(
            """SELECT d.id_detail, a.kode_alat, a.nama_alat, d.sudah_kembali,
                      d.tanggal_kembali, d.kondisi_kembali
               FROM detail_transaksi d
               JOIN transaksi t ON t.id_transaksi = d.id_transaksi
               JOIN alat a ON a.id_alat = d.id_alat
               WHERE t.kode_transaksi = %s
               ORDER BY a.kode_alat""",
            (kode_transaksi,)
        )
        return [DetailTransaksi.dari_row(b) for b in baris]
    
    def riwayat_mahasiswa(self, nim):
        """Riwayat peminjaman per mahasiswa (JOIN 5 tabel)."""
        return self.database.kueri(
            """SELECT t.kode_transaksi, t.tanggal_pinjam, t.batas_kembali, t.status,
                      a.kode_alat, a.nama_alat, k.nama_kategori,
                      d.sudah_kembali, d.tanggal_kembali, d.kondisi_kembali,
                      CASE WHEN COALESCE(d.tanggal_kembali, CURDATE()) > t.batas_kembali
                           THEN 1 ELSE 0 END AS terlambat
               FROM transaksi t
               JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
               JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
               JOIN alat a ON a.id_alat = d.id_alat
               JOIN kategori k ON k.id_kategori = a.id_kategori
               WHERE m.nim = %s
               ORDER BY t.id_transaksi, a.kode_alat""",
            (nim.strip(),)
        )
        
        
    def ada_transaksi_aktif(self, nim):
        baris = self.database.kueri(
            """SELECT COUNT(*) AS jumlah FROM transaksi t
               JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
               WHERE m.nim = %s AND t.status <> 'SELESAI'""",
            (nim.strip(),)
        )
        return baris[0]["jumlah"] > 0

    def alat_dipinjam_aktif(self):
        return self.database.kueri(
            """SELECT a.kode_alat, a.nama_alat, t.kode_transaksi,
                      m.nim, m.nama, t.batas_kembali
               FROM detail_transaksi d
               JOIN transaksi t ON t.id_transaksi = d.id_transaksi
               JOIN alat a ON a.id_alat = d.id_alat
               JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
               WHERE d.sudah_kembali = 0
               ORDER BY t.batas_kembali, a.kode_alat"""
        )