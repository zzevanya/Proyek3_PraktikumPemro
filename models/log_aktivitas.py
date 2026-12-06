class LogAktivitas:
    def __init__(self, waktu, pesan: str, id_log=None):
        self._id_log = id_log
        self._waktu = waktu
        self._pesan = pesan
    
    @property
    def waktu(self):
        return self._waktu
    
    @property
    def pesan(self) -> str:
        return self._pesan

    @classmethod
    def dari_row(cls, row: dict):
        return cls(
            waktu=row['waktu'],
            pesan=row['pesan'],
            id_log=row['id_log']
        )
        
    def __str__(self) -> str:
        return f"[{str(self._waktu)[:16]}] {self._pesan}"