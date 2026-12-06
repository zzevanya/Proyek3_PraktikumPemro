from models.enums import KondisiAlat
from models.validasi import wajib_isi

class Alat:
    def __init__(self, kode_alat: str, nama_alat: str, id_kategori: int,
                kondisi: KondisiAlat = KondisiAlat.BAIK, id_alat=None,
                nama_kategori: str = None, sedang_dipinjam: bool = False):
        if not isinstance(kondisi, KondisiAlat):
            raise ValueError("Kondisi alat tidak valid.")
        self._id_alat = id_alat
        self._kode_alat = wajib_isi(kode_alat, "Kode alat", 15)
        self._nama_alat = wajib_isi(nama_alat, "Nama alat", 100)
        self._id_kategori = id_kategori
        self._nama_kategori = nama_kategori
        self._kondisi = kondisi
        self._sedang_dipinjam = bool(sedang_dipinjam)
        
    @property
    def id_alat(self):          #mengambil nilai id alat hanya dibaca/ read only
        return self._id_alat

    @property
    def kode_alat(self) -> str:     #mengambil nilai kode alat hanya dibaca/ read only
        return self._kode_alat
    
    @property
    def nama_alat(self) -> str:     #mengambil nilai nama alat hanya dibaca/ read only
        return self._nama_alat
    
    @nama_alat.setter               #mengubah nilai nama alat baru dengan validasi maksimal 100 karakter
    def nama_alat(self, value: str):
        self._nama_alat = wajib_isi(value, "Nama alat", 100)

    @property
    def id_kategori(self):          #mengambil nilai id kategori hanya dibaca/ read only
        return self._id_kategori
    
    @property
    def nama_kategori(self):        #mengambil nilai nama kategori hanya dibaca/ read only
        return self._nama_kategori

    @property
    def kondisi(self) -> KondisiAlat:       #mengambil status kondisi alat hanya dibaca/ read only
        return self._kondisi
    
    @property
    def sedang_dipinjam(self) -> bool:      #mengambil status boolean alat apakah sedang dipinjam atau tidak 
        return self._sedang_dipinjam
    
    def is_rusak(self) -> bool:             #mengecek apakah kondisi alat rusak ringan atau rusak berat
        return self._kondisi in (KondisiAlat.RUSAK_RINGAN, KondisiAlat.RUSAK_BERAT)
    
    def is_tersedia(self) -> bool:          #mengecek apakah alat tersedia untuk dipinja,
        return (not self._sedang_dipinjam) and (not self.is_rusak())
    
    def status_teks(self) -> str:           #mengembalikkan status ketersediaan alat
        if self._sedang_dipinjam:
            return "Dipinjam"
        if self.is_rusak():
            return "Tidak Tersedia (Rusak)"
        return "Tersedia"
        
    @classmethod
    def dari_row(cls, row: dict):       #membuat objek alat utuh dari data dictionary
        return cls(row["kode_alat"], row["nama_alat"], row["id_kategori"],
            KondisiAlat(row["kondisi"]), row.get("id_alat"),
            row.get("nama_kategori"), row.get("sedang_dipinjam", 0))
        
    def __str__(self) -> str:               #mengembalikan ringkasan informasi alat dalam format teks satu baris
        return (f"[{self._kode_alat}] {self._nama_alat} | "
            f"Kategori: {self._nama_kategori} | "
            f"Kondisi: {self._kondisi.value} | Status: {self.status_teks()}")