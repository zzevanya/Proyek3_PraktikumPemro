def wajib_isi(nilai, nama_field, maks=None):
    teks = str(nilai).strip() if nilai is not None else ""
    if not teks:
        raise ValueError(f"{nama_field} tidak boleh kosong.")
    if maks is not None and len(teks) > maks:
        raise ValueError(f"{nama_field} tidak boleh lebih dari {maks} karakter.")
    return teks