from models.validasi import wajib_isi  # fungsi pengecek input tidak kosong & tidak kepanjangan


class Mahasiswa:  # Model data mahasiswa (hanya atribut + validasi, tanpa SQL)
    MAKS_TRANSAKSI = 2 

    def __init__(self, nim: str, nama: str, no_hp: str,
                 id_mahasiswa=None, jumlah_trx_aktif: int = 0):  # id & jumlah_trx_aktif diisi dari database
        self._id_mahasiswa = id_mahasiswa  
        self._nim = wajib_isi(nim, "NIM", 15) 
        self._nama = wajib_isi(nama, "Nama", 100) 
        self._no_hp = wajib_isi(no_hp, "No HP", 20) 
        self._jumlah_trx_aktif = int(jumlah_trx_aktif)  

    @property
    def id_mahasiswa(self): 
        return self._id_mahasiswa

    @property
    def nim(self) -> str: 
        return self._nim

    @property
    def nama(self) -> str: 
        return self._nama

    @nama.setter
    def nama(self, value: str): 
        self._nama = wajib_isi(value, "Nama", 100)

    @property
    def no_hp(self) -> str:  
        return self._no_hp

    @no_hp.setter
    def no_hp(self, value: str): 
        self._no_hp = wajib_isi(value, "No HP", 20)

    @property
    def jumlah_trx_aktif(self) -> int:  # getter jumlah transaksi aktif (read-only)
        return self._jumlah_trx_aktif

    def boleh_pinjam(self) -> bool: 
        return self._jumlah_trx_aktif < self.MAKS_TRANSAKSI

    def status_aktif(self) -> bool: 
        return self._jumlah_trx_aktif > 0

    @classmethod
    def dari_row(cls, row: dict):  # membuat objek Mahasiswa dari baris hasil query (dict)
        return cls(row["nim"], row["nama"], row["no_hp"],
                   row["id_mahasiswa"], row.get("jumlah_trx_aktif", 0))  # .get -> default 0 bila kolom tidak ada

    def __str__(self) -> str:  
        status = ("Memiliki transaksi aktif" if self.status_aktif()
                  else "Tidak memiliki transaksi aktif")  
        return (f"[{self._nim}] {self._nama} | HP: {self._no_hp} | "
                f"{status} ({self._jumlah_trx_aktif} transaksi)")
