from datetime import date, timedelta  # date = tanggal, timedelta = selisih hari
from typing import Optional  # penanda tipe: nilai boleh None

from models.detail_transaksi import DetailTransaksi  # model satu alat dalam transaksi
from models.enums import StatusTransaksi  # enum status: DIPINJAM / SEBAGIAN_DIKEMBALIKAN / SELESAI
from models.validasi import wajib_isi  # fungsi pengecek input tidak kosong & tidak kepanjangan


class Transaksi:  # Model transaksi peminjaman baru (1 mahasiswa, minimal 1 alat)
    """Transaksi peminjaman baru. Berisi satu mahasiswa dan >= 1 alat."""

    MAKS_HARI = 7  

    def __init__(self, kode_transaksi: str, nim: str, daftar_kode_alat: list,
                 tanggal_pinjam: Optional[date] = None,
                 lama_hari: int = MAKS_HARI, id_transaksi=None):  # lama_hari default 7 hari
        if not daftar_kode_alat:  # validasi: daftar alat tidak boleh kosong
            raise ValueError("Transaksi harus berisi minimal satu alat.")
        if not 1 <= lama_hari <= self.MAKS_HARI:  # validasi: lama pinjam 1 sampai 7 hari
            raise ValueError(f"Lama peminjaman harus 1-{self.MAKS_HARI} hari.")
        kode_bersih = [wajib_isi(k, "Kode alat", 15) for k in daftar_kode_alat]  # validasi tiap kode alat
        if len(set(kode_bersih)) != len(kode_bersih):  # set menghapus duplikat; panjang beda = ada kode ganda
            raise ValueError("Ada alat yang dimasukkan lebih dari sekali.")
        self._id_transaksi = id_transaksi  # PK dari database (None untuk transaksi baru)
        self._kode_transaksi = wajib_isi(kode_transaksi, "ID transaksi", 30)  # kode unik transaksi
        self._nim = wajib_isi(nim, "NIM", 15)  # NIM peminjam
        self._tanggal_pinjam = tanggal_pinjam or date.today()  # default: hari ini
        self._batas_kembali = self._tanggal_pinjam + timedelta(days=lama_hari)  # hitung batas kembali
        self._status = StatusTransaksi.DIPINJAM  # status awal selalu DIPINJAM
        self._daftar_detail = [DetailTransaksi(k) for k in kode_bersih]  # buat 1 detail untuk tiap alat

    @property
    def id_transaksi(self):  
        return self._id_transaksi

    @property
    def kode_transaksi(self) -> str:  
        return self._kode_transaksi

    @property
    def nim(self) -> str: 
        return self._nim

    @property
    def tanggal_pinjam(self) -> date: 
        return self._tanggal_pinjam

    @property
    def batas_kembali(self) -> date: 
        return self._batas_kembali

    @property
    def status(self) -> StatusTransaksi: 
        return self._status

    @property
    def daftar_detail(self) -> list:  # getter daftar alat; list() = salinan agar list asli aman
        return list(self._daftar_detail)

    def __str__(self) -> str:  
        return (f"Transaksi {self._kode_transaksi} | NIM {self._nim} | "
                f"Pinjam: {self._tanggal_pinjam} | Batas: {self._batas_kembali} | "
                f"{len(self._daftar_detail)} alat")
