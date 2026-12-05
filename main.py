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
            print(Database.terjemahan_error(error))
            
    def _submenu(self, judul, opsi):
        while True:
            print(f"\n=== {judul} ===")
            for no, (label, _) in enumerate(opsi, 1):
                print(f"{no}. {label}")
            print("0. Kembali ke menu utama")
            pilihan = self._baca(f"Pilih menu (0-{len(opsi)}): ")
            if pilihan == "0":
                return
            if pilihan.isdigit() and 1 <= int(pilihan) <= len(opsi):
                self._aman(opsi[int(pilihan) - 1][1])
            else:
                print("Pilihan tidak valid. Silakan coba lagi.")
                
                
    def jalankan(self):
        if not self._periksa_database():
            return
        while True:
            print("\n=== SISTEM PEMINJAMAN ALAT LAB ===")
            print("1. Kelola Data Mahasiswa")
            print("2. Kelola Data Alat & Kategori")
            print("3. Kelola Transaksi Peminjaman & Pengembalian")
            print("4. Laporan & Log Aktivitas")
            print("5. Setup Database (Buat database dan Tabel)")
            print("0. Keluar")
            pilihan = self._baca("Pilih menu (0-5): ")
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
                print("terima Kasih! Program selesai.")
                break
            else:
                print("Pilihan tidak valid. Silakan coba lagi.")
                
    def _periksa_database(self):
        status, keterangan = self._db.cek_koneksi()
        if status == "SERVER_MATI!":
            print(f"\n[!] " + keterangan)
            print("     langkah: buka XAMPP control Panel -> klik Start pada MySQL,")
            print("     lalu jalankan ulang program ini.")
            return False
        if status != "OK":
            print(f"\n[!] {keterangan}")
            print("     Pilih menu '5. Setup Database' untuk membuat database dan tabel.")
        else:
            print("\n[OK] terhubung ke database lab_peminjaman.")
        return True
    
    def menu_setup(self):
        self._submenu("Setup Database", [
            ("Buat Database dan Tabel", self._buat_tabel),
            ("Lihat Daftar Tabel", self._lihat_tabel),
            ("Lihat Relasi Antar Tabel (Foreign Key)", self._lihat_relasi)
        ])
    
    def _buat_tabel(self):
        daftar = self._db.setup()
        print("database lab_peminjaman dan tabel berhasil disiapkan:")
        for nama in daftar:
            print(f" - {nama}")
            
    def _lihat_tabel(self):
        for nama in self._db.daftar_tabel():
            print(f" - {nama}")
            
    def _lihat_relasi(self):
        self._tabel(self._db.daftar_relasi(),[
            ("Tabel", 'tabel', 18), ("Kolom FK", "kolom", 14),
            ("Mengacu ke tabel", "tabel_induk", 18), ("Kolom", "kolom_induk", 14)
        ])
        

    