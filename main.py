from datetime import datetime

from database import Database
from models.alat import Alat
from models.enums import KondisiAlat
from models.kategori import Kategori
from models.mahasiswa import Mahasiswa
from models.transaksi import Transaksi
from repositories.alat_repository import AlatRepository
from repositories.kategori_repository import KategoriRepository
from repositories.laporan_repository import LaporanRepository
from repositories.log_repository import LogRepository
from repositories.mahasiswa_repository import MahasiswaRepository
from repositories.transaksi_repository import TransaksiRepository


class MenuApp:
    def __init__(self):  
        self._db = Database()
        self._kategori_repo = KategoriRepository(self._db)
        self._mahasiswa_repo = MahasiswaRepository(self._db)
        self._alat_repo = AlatRepository(self._db)
        self._transaksi_repo = TransaksiRepository(self._db)
        self._laporan_repo = LaporanRepository(self._db)
        self._log_repo = LogRepository(self._db)

    
    # Utilitas tampilan dan input
    
    @staticmethod
    def _baca(teks):  
        return input(teks).strip()

    @staticmethod
    def _baca_angka(teks, bawaan=None):  
        nilai = input(teks).strip()
        if not nilai and bawaan is not None:
            return bawaan
        if not nilai.isdigit():
            raise ValueError("Input harus berupa angka.")
        return int(nilai)

    @staticmethod
    def _tabel(baris, kolom):  
        if not baris:
            print("Data belum tersedia.")
            return
        garis = "-" * (sum(k[2] for k in kolom) + len(kolom))
        print(garis)
        print(" ".join(f"{judul:<{lebar}}" for judul, _, lebar in kolom))
        print(garis)
        for b in baris:
            print(" ".join(f"{str(b[kunci])[:lebar]:<{lebar}}" for _, kunci, lebar in kolom))
        print(garis)

    def _aman(self, aksi):  
        try:
            aksi()
        except KeyboardInterrupt:
            print("\nDibatalkan.")
        except Exception as error:
            print(Database.terjemahkan_error(error))

    def _submenu(self, judul, opsi): 
        while True:
            print(f"\n=== {judul} ===")
            for no, (label, _) in enumerate(opsi, 1):
                print(f"{no}. {label}")
            print("0. Kembali ke Menu Utama")
            pilihan = self._baca(f"Pilih menu (0-{len(opsi)}): ")
            if pilihan == "0":
                return
            if pilihan.isdigit() and 1 <= int(pilihan) <= len(opsi):
                self._aman(opsi[int(pilihan) - 1][1])
            else:
                print("Pilihan tidak valid, silakan coba lagi.")

    
    # Menu utama
    
    def jalankan(self):  
        if not self._periksa_database():
            return
        while True:
            print("\n=== SISTEM PEMINJAMAN ALAT LAB ===")
            print("1. Kelola Data Mahasiswa")
            print("2. Kelola Data Alat & Kategori")
            print("3. Transaksi Peminjaman & Pengembalian")
            print("4. Laporan & Log Aktivitas")
            print("5. Setup Database (Buat Database & Tabel)")
            print("0. Keluar")
            pilihan = self._baca("Pilih Menu (0-5): ")
            if pilihan == "1":
                self.menu_mahasiswa()
            elif pilihan == "2":
                self.menu_alat()
            elif pilihan == "3":
                self.menu_transaksi()
            elif pilihan == "4":
                self.menu_laporan()
            elif pilihan == "5":
                self.menu_setup()
            elif pilihan == "0":
                print("Terima Kasih! Program selesai.")
                break
            else:
                print("Pilihan tidak valid, silakan coba lagi.")

    def _periksa_database(self):  
        status, keterangan = self._db.cek_koneksi()
        if status == "SERVER_MATI":
            print("\n[!] " + keterangan)
            print("    Langkah: buka XAMPP Control Panel -> klik Start pada MySQL,")
            print("    lalu jalankan ulang program ini.")
            return False
        if status != "OK":
            print(f"\n[!] {keterangan}")
            print("    Pilih menu 5 (Setup Database) untuk membuat database dan tabel.")
        else:
            print("\n[OK] Terhubung ke database lab_peminjaman.")
        return True

   
    # 5. Setup database
    
    def menu_setup(self):  
        self._submenu("SETUP DATABASE", [
            ("Buat Database & Tabel", self.buat_tabel),
            ("Lihat Daftar Tabel", self.lihat_tabel),
            ("Lihat Relasi Antar Tabel (Foreign Key)", self.lihat_relasi),
        ])

    def buat_tabel(self):  
        daftar = self._db.setup()
        print("Database lab_peminjaman dan tabel berhasil disiapkan:")
        for nama in daftar:
            print(f"  - {nama}")

    def lihat_tabel(self):  
        for nama in self._db.daftar_tabel():
            print(f"  - {nama}")

    def lihat_relasi(self):  
        self._tabel(self._db.daftar_relasi(), [
            ("Tabel", "tabel", 18), ("Kolom FK", "kolom", 14),
            ("Mengacu ke tabel", "tabel_induk", 18), ("Kolom", "kolom_induk", 14),
        ])

    
    # 1. Mahasiswa
    
    def menu_mahasiswa(self):  
        self._submenu("MENU MAHASISWA", [
            ("Tambah Mahasiswa", self.tambah_mahasiswa),
            ("Edit Mahasiswa", self.edit_mahasiswa),
            ("Hapus Mahasiswa", self.hapus_mahasiswa),
            ("Cari Mahasiswa", self.cari_mahasiswa),
            ("Tampilkan Semua Mahasiswa", self.tampil_mahasiswa),
        ])

    def tambah_mahasiswa(self):  
        mhs = Mahasiswa(self._baca("NIM: "), self._baca("Nama: "), self._baca("No HP: "))
        self._mahasiswa_repo.tambah(mhs)
        print("Mahasiswa berhasil ditambahkan!")

    def edit_mahasiswa(self):  
        nim = self._baca("Masukkan NIM Mahasiswa yang ingin diedit: ")
        mhs = self._mahasiswa_repo.cari_by_nim(nim)
        if mhs is None:
            print("Mahasiswa dengan NIM tersebut tidak ditemukan.")
            return
        mhs.nama = self._baca(f"Nama baru ({mhs.nama}): ") or mhs.nama
        mhs.no_hp = self._baca(f"No HP baru ({mhs.no_hp}): ") or mhs.no_hp
        self._mahasiswa_repo.ubah(mhs.nim, mhs.nama, mhs.no_hp)
        print("Data mahasiswa berhasil diperbarui!")

    def hapus_mahasiswa(self): 
        nim = self._baca("Masukkan NIM Mahasiswa yang ingin dihapus: ")
        if self._mahasiswa_repo.hapus(nim):
            print("Mahasiswa berhasil dihapus!")
        else:
            print("Mahasiswa dengan NIM tersebut tidak ditemukan.")

    def cari_mahasiswa(self):  
        hasil = self._mahasiswa_repo.cari(self._baca("Masukkan kata kunci (Nama/NIM): "))
        if not hasil:
            print("Tidak ada mahasiswa yang cocok.")
            return
        print(f"\nHasil Pencarian ({len(hasil)} ditemukan)")
        for mhs in hasil:
            print(mhs)

    def tampil_mahasiswa(self):  
        daftar = self._mahasiswa_repo.tampilkan_semua()
        if not daftar:
            print("Belum ada data mahasiswa.")
        for mhs in daftar:
            print(mhs)

    
    # 2. Alat & kategori
   
    def menu_alat(self):  
        self._submenu("MENU ALAT & KATEGORI", [
            ("Tambah Kategori", self.tambah_kategori),
            ("Tampilkan Kategori", self.tampil_kategori),
            ("Ubah Nama Kategori", self.ubah_kategori),
            ("Hapus Kategori", self.hapus_kategori),
            ("Tambah Alat", self.tambah_alat),
            ("Edit Alat", self.edit_alat),
            ("Hapus Alat", self.hapus_alat),
            ("Cari Alat (Kode/Nama/Kategori)", self.cari_alat),
            ("Tampilkan Semua Alat", self.tampil_semua_alat),
            ("Lihat Alat Tersedia", self.alat_tersedia),
            ("Lihat Alat Dipinjam", self.alat_dipinjam),
            ("Lihat Alat Rusak", self.alat_rusak),
            ("Ubah Kondisi Alat", self.ubah_kondisi_alat),
        ])

    def tambah_kategori(self):  
        kategori = Kategori(self._baca("Kode Kategori (mis. KAT01): "),
                            self._baca("Nama Kategori: "))
        self._kategori_repo.tambah(kategori)
        print("Kategori berhasil ditambahkan!")

    def tampil_kategori(self): 
        daftar = self._kategori_repo.tampilkan_semua()
        if not daftar:
            print("Belum ada kategori.")
        for kategori in daftar:
            print(kategori)

    def ubah_kategori(self): 
        kode = self._baca("Kode Kategori yang akan diubah: ")
        nama = Kategori(kode, self._baca("Nama Baru: ")).nama_kategori
        if self._kategori_repo.ubah(kode, nama):
            print("Kategori berhasil diubah!")
        else:
            print("Kategori tidak ditemukan.")

    def hapus_kategori(self):  
        if self._kategori_repo.hapus(self._baca("Kode Kategori yang akan dihapus: ")):
            print("Kategori berhasil dihapus!")
        else:
            print("Kategori tidak ditemukan.")

    def _ambil_kategori(self, teks):  
        kode = self._baca(teks)
        kategori = self._kategori_repo.cari_by_kode(kode)
        if kategori is None:
            raise ValueError("Kode kategori tidak ditemukan! Tambahkan kategori terlebih dahulu.")
        return kategori

    def tambah_alat(self):  
        kode = self._baca("Kode Alat: ")
        nama = self._baca("Nama Alat: ")
        kategori = self._ambil_kategori("Kode Kategori: ")
        alat = Alat(kode, nama, kategori.id_kategori)
        self._alat_repo.tambah(alat)
        print("Alat berhasil ditambahkan!")

    def edit_alat(self):  
        kode = self._baca("Masukkan Kode Alat yang akan diedit: ")
        alat = self._alat_repo.cari_by_kode(kode)
        if alat is None:
            print("Alat tidak ditemukan.")
            return
        nama = self._baca(f"Nama Baru ({alat.nama_alat}): ") or alat.nama_alat
        kode_kat = self._baca("Kode Kategori Baru (kosongkan jika tetap): ")
        id_kat = self._ambil_kategori_id(kode_kat, alat.id_kategori)
        alat.nama_alat = nama
        self._alat_repo.ubah(alat.kode_alat, alat.nama_alat, id_kat)
        print("Data alat berhasil diubah!")

    def _ambil_kategori_id(self, kode_kategori, id_lama):  
        if not kode_kategori:
            return id_lama
        kategori = self._kategori_repo.cari_by_kode(kode_kategori)
        if kategori is None:
            raise ValueError("Kode kategori tidak ditemukan.")
        return kategori.id_kategori

    def hapus_alat(self):  
        if self._alat_repo.hapus(self._baca("Masukkan Kode Alat yang akan dihapus: ")):
            print("Alat berhasil dihapus!")
        else:
            print("Alat tidak ditemukan.")

    def _cetak_alat(self, daftar):  
        if not daftar:
            print("Tidak ada data alat.")
        for alat in daftar:
            print(f"- {alat}")

    def cari_alat(self):  
        self._cetak_alat(self._alat_repo.cari(self._baca("Masukkan Kata Kunci: ")))

    def tampil_semua_alat(self):  
        self._cetak_alat(self._alat_repo.tampilkan_semua())

    def alat_tersedia(self):  
        print("\n-- Daftar Alat Tersedia --")
        self._cetak_alat(self._alat_repo.tampilkan_tersedia())

    def alat_dipinjam(self):  
        print("\n-- Daftar Alat Dipinjam --")
        self._cetak_alat(self._alat_repo.tampilkan_dipinjam())

    def alat_rusak(self):  
        print("\n-- Daftar Alat Rusak --")
        self._cetak_alat(self._alat_repo.tampilkan_rusak())

    def ubah_kondisi_alat(self):  
        kode = self._baca("Masukkan Kode Alat: ")
        print("Pilih Kondisi Baru: 1. BAIK | 2. RUSAK_RINGAN | 3. RUSAK_BERAT")
        kondisi = KondisiAlat.dari_pilihan(self._baca("Pilih (1-3): "))
        if self._alat_repo.ubah_kondisi(kode, kondisi):
            print("Kondisi alat berhasil diperbarui!")
        else:
            print("Alat tidak ditemukan.")

    
    
    # 3. Transaksi
    
    
    def menu_transaksi(self): 
        self._submenu("MENU TRANSAKSI & PEMINJAMAN", [
            ("Buat Transaksi Peminjaman", self.buat_transaksi),
            ("Proses Pengembalian Alat", self.proses_pengembalian),
            ("Tampilkan Semua Transaksi", self.tampil_transaksi),
            ("Detail Transaksi (by ID Transaksi)", self.detail_transaksi),
            ("Cari / Riwayat Transaksi Mahasiswa (by NIM)", self.riwayat_mahasiswa),
            ("Cek Status Transaksi Aktif Mahasiswa", self.cek_transaksi_aktif),
            ("Lihat Daftar Alat yang Sedang Dipinjam", self.alat_dipakai_aktif),
        ])

    def buat_transaksi(self):  
        id_trx = self._baca("ID Transaksi (kosongkan untuk otomatis): ")
        if not id_trx:
            id_trx = datetime.now().strftime("TRX-%Y%m%d-%H%M%S")
        nim = self._baca("NIM Mahasiswa: ")
        kode_input = self._baca("Kode Alat (pisahkan dengan koma, contoh: ALT01, ALT02): ")
        daftar_kode = [k.strip() for k in kode_input.split(",") if k.strip()]
        lama = self._baca_angka(f"Lama pinjam hari (1-{Transaksi.MAKS_HARI}, default "
                                f"{Transaksi.MAKS_HARI}): ", Transaksi.MAKS_HARI)
        transaksi = Transaksi(id_trx, nim, daftar_kode, lama_hari=lama)
        self._transaksi_repo.buat(transaksi)
        print(f"Transaksi {transaksi.kode_transaksi} berhasil dibuat! "
              f"Batas kembali: {transaksi.batas_kembali}")

    def proses_pengembalian(self):  
        id_trx = self._baca("ID Transaksi: ")
        kode_alat = self._baca("Kode Alat yang Dikembalikan: ")
        print("Kondisi Alat saat dikembalikan:")
        print("1. BAIK | 2. RUSAK_RINGAN | 3. RUSAK_BERAT")
        kondisi = KondisiAlat.dari_pilihan(self._baca("Pilih Kondisi (1-3): "))
        status = self._transaksi_repo.kembalikan(id_trx, kode_alat, kondisi, datetime.now())
        print(f"Pengembalian alat berhasil diproses! Status transaksi: {status.value}")

    def tampil_transaksi(self): 
        daftar = self._transaksi_repo.tampilkan_semua()
        if not daftar:
            print("Belum ada transaksi tercatat.")
            return
        print("\n--- DAFTAR SELURUH TRANSAKSI ---")
        for t in daftar:
            print(f"- ID: {t['kode_transaksi']} | {t['nama']} ({t['nim']}) | "
                  f"Pinjam: {t['tanggal_pinjam']} | Batas: {t['batas_kembali']} | "
                  f"Kembali: {t['jumlah_kembali']}/{t['jumlah_alat']} | "
                  f"Status: {t['status']}")

    def detail_transaksi(self): 
        id_trx = self._baca("ID Transaksi: ")
        daftar = self._transaksi_repo.detail(id_trx)
        if not daftar:
            print("Transaksi tidak ditemukan atau tidak memiliki detail.")
            return
        print(f"\n--- DETAIL TRANSAKSI {id_trx} ---")
        for detail in daftar:
            print(f"  - {detail}")

    def riwayat_mahasiswa(self):  
        nim = self._baca("Masukkan NIM Mahasiswa: ")
        baris = self._transaksi_repo.riwayat_mahasiswa(nim)
        if not baris:
            print("Tidak ditemukan riwayat transaksi untuk NIM tersebut.")
            return
        print(f"\n--- RIWAYAT TRANSAKSI NIM: {nim} ---")
        trx_sebelumnya = None
        for b in baris:
            if b["kode_transaksi"] != trx_sebelumnya:
                trx_sebelumnya = b["kode_transaksi"]
                print(f"- ID: {b['kode_transaksi']} | Pinjam: {b['tanggal_pinjam']} | "
                      f"Batas: {b['batas_kembali']} | Status: {b['status']}")
            if b["sudah_kembali"]:
                info = f"Dikembalikan {b['tanggal_kembali']} ({b['kondisi_kembali']})"
            else:
                info = "Belum dikembalikan"
            telat = " [TERLAMBAT]" if b["terlambat"] else ""
            print(f"    * [{b['kode_alat']}] {b['nama_alat']} ({b['nama_kategori']}) "
                  f"| {info}{telat}")

    def cek_transaksi_aktif(self):  
        nim = self._baca("Masukkan NIM Mahasiswa: ")
        if self._transaksi_repo.ada_transaksi_aktif(nim):
            print(f"Mahasiswa dengan NIM {nim} SAAT INI MEMILIKI transaksi aktif.")
        else:
            print(f"Mahasiswa dengan NIM {nim} TIDAK MEMILIKI transaksi aktif.")

    def alat_dipakai_aktif(self):  
        baris = self._transaksi_repo.alat_dipinjam_aktif()
        if not baris:
            print("Saat ini tidak ada alat yang sedang dipinjam.")
            return
        print("\n--- DAFTAR ALAT YANG SEDANG DIPINJAM ---")
        self._tabel(baris, [
            ("Kode", "kode_alat", 10), ("Nama Alat", "nama_alat", 24),
            ("Transaksi", "kode_transaksi", 20), ("Peminjam", "nama", 18),
            ("Batas", "batas_kembali", 10),
        ])
        
        
    # 4. Laporan
    
    
    def menu_laporan(self):  
        self._submenu("LAPORAN & LOG AKTIVITAS", [
            ("Log Aktivitas", self.tampil_log),
            ("Laporan Peminjaman Lengkap (JOIN)", self.laporan_peminjaman),
            ("Ringkasan Alat per Kategori (LEFT JOIN)", self.laporan_kategori),
        ])

    def tampil_log(self):
        daftar = self._log_repo.tampilkan_semua()
        if not daftar:
            print("Belum ada aktivitas.")
        for log in daftar:
            print(log)

    def laporan_peminjaman(self):  
        baris = self._laporan_repo.peminjaman_lengkap()
        for b in baris:
            b["status_alat"] = "Kembali" if b["sudah_kembali"] else "Dipinjam"
        self._tabel(baris, [
            ("Transaksi", "kode_transaksi", 18), ("NIM", "nim", 10),
            ("Nama", "nama", 14), ("Alat", "nama_alat", 18),
            ("Kategori", "nama_kategori", 12), ("Batas", "batas_kembali", 10),
            ("Status", "status_alat", 8),
        ])

    def laporan_kategori(self):  
        self._tabel(self._laporan_repo.ringkasan_per_kategori(), [
            ("Kode", "kode_kategori", 8), ("Kategori", "nama_kategori", 22),
            ("Jumlah", "jumlah_alat", 7), ("Baik", "jumlah_baik", 6),
            ("Rusak", "jumlah_rusak", 6),
        ])


if __name__ == "__main__":
    MenuApp().jalankan()