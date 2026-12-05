from models.enums import KondisiAlat  
from models.validasi import wajib_isi  


class DetailTransaksi:  # Satu alat di dalam sebuah transaksi (baris tabel detail_transaksi)
    """Satu alat di dalam sebuah transaksi (baris tabel detail_transaksi)."""

    def __init__(self, kode_alat: str, nama_alat: str = None,
                 sudah_kembali: bool = False, tanggal_kembali=None,
                 kondisi_kembali: KondisiAlat = None, id_detail=None):  
        self._id_detail = id_detail  
        self._kode_alat = wajib_isi(kode_alat, "Kode alat", 15) 
        self._nama_alat = nama_alat  
        self._sudah_kembali = bool(sudah_kembali)  
        self._tanggal_kembali = tanggal_kembali 
        self._kondisi_kembali = kondisi_kembali  

    @property
    def kode_alat(self) -> str:  
        return self._kode_alat

    @property
    def nama_alat(self):  
        return self._nama_alat

    @property
    def sudah_kembali(self) -> bool:  
        return self._sudah_kembali

    @property
    def tanggal_kembali(self): 
        return self._tanggal_kembali

    @property
    def kondisi_kembali(self):  
        return self._kondisi_kembali

    @classmethod
    def dari_row(cls, row: dict):  # membuat objek dari baris hasil query (dict)
        kondisi = row["kondisi_kembali"]  # bisa None jika belum dikembalikan
        return cls(row["kode_alat"], row["nama_alat"], row["sudah_kembali"],
                   row["tanggal_kembali"],
                   KondisiAlat(kondisi) if kondisi else None,  # ubah teks dari DB menjadi enum
                   row["id_detail"])

    def __str__(self) -> str:  
        if self._sudah_kembali:  
            status = (f"Dikembalikan {self._tanggal_kembali} "
                      f"({self._kondisi_kembali.value})")
        else:
            status = "Belum dikembalikan"
        return f"[{self._kode_alat}] {self._nama_alat} | {status}"
