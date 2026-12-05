from models.validasi import wajib_isi

class Kategori:
    def __init__(self, kode_kategori: str, nama_kategori: str, id_kategori=None):
        self._id_kategori = id_kategori
        self._kode_kategori = wajib_isi(kode_kategori, "Kode kategori", 10)
        self._nama_kategori = wajib_isi(nama_kategori, "Nama kategori", 100)
        
    @property
    def id_kategori(self):      #mengambil id kategori hanya dibaca
        return self._id_kategori

    @property
    def kode_kategori(self) -> str:     #mengambil kode kategori hanya dibaca/ read only
        return self._kode_kategori

    @property
    def nama_kategori(self) -> str:     #mengambil nama kategori hanya dibaca/ read only
        return self._nama_kategori
    
    @nama_kategori.setter
    def nama_kategori(self, value: str):    #mengubah nama kategori baru dengan validasi wajib diisi
        self._nama_kategori = wajib_isi(value, "Nama kategori", 100)
    
    @classmethod
    def dari_row(cls, row: dict):       #membuat objek kategori utuh dari data dictionary
        return cls(row["kode_kategori"], row["nama_kategori"], row["id_kategori"])
    
    def __str__(self) -> str:           #mengembalikkan representasi objek dalam format "[kode] nama"
        return f"[{self._kode_kategori}] {self._nama_kategori}"