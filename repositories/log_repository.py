from models.log_aktivitas import LogAktivitas

class LogRepository:
    def __init__(self, database):
        self.database = database
        
    @staticmethod
    def tulis(cur, pesan: str):
        cur.execute("INSERT INTO log_aktivitas (pesan) VALUES (%s)", (pesan[:255],))
        
    def tampilkan_semua(self):
        baris = self.database.ambil_semua(
            "SELECT id_log, waktu, pesan FROM log_aktivitas ORDER BY id_log DESC"
        )
        return [LogAktivitas.dari_row(row) for row in baris]