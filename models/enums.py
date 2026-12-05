from enum import Enum


class KondisiAlat(Enum):
    BAIK = "Baik"
    RUSAK_RINGAN = "Rusak Ringan"
    RUSAK_BERAT = "Rusak Berat"

    @classmethod
    def dari_pilihan(cls, pilihan: str):
        """Mengubah pilihan menu 1/2/3 menjadi enum."""

        peta = {
            "1": cls.BAIK,
            "2": cls.RUSAK_RINGAN,
            "3": cls.RUSAK_BERAT
        }

        if pilihan not in peta:
            raise ValueError("Pilihan kondisi harus 1, 2, atau 3.")

        return peta[pilihan]


class StatusTransaksi(Enum):
    DIPINJAM = "DIPINJAM"
    SEBAGIAN_DIKEMBALIKAN = "SEBAGIAN_DIKEMBALIKAN"
    SELESAI = "SELESAI"