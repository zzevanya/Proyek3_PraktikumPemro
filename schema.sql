-- Membuat database
CREATE DATABASE IF NOT EXISTS lab_peminjaman
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE lab_peminjaman;


-- ============================================================
-- 1. TABEL MASTER: KATEGORI ALAT
-- ============================================================

CREATE TABLE IF NOT EXISTS kategori (
    id_kategori INT AUTO_INCREMENT PRIMARY KEY,
    kode_kategori VARCHAR(10) NOT NULL UNIQUE,
    nama_kategori VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;


-- ============================================================
-- 2. TABEL MASTER: MAHASISWA
-- ============================================================

CREATE TABLE IF NOT EXISTS mahasiswa (
    id_mahasiswa INT AUTO_INCREMENT PRIMARY KEY,
    nim VARCHAR(15) NOT NULL UNIQUE,
    nama VARCHAR(100) NOT NULL,
    no_hp VARCHAR(20) NOT NULL
) ENGINE=InnoDB;


-- ============================================================
-- 3. TABEL ALAT
-- Relasi N:1 ke tabel kategori
-- ============================================================

CREATE TABLE IF NOT EXISTS alat (
    id_alat INT AUTO_INCREMENT PRIMARY KEY,
    kode_alat VARCHAR(15) NOT NULL UNIQUE,
    nama_alat VARCHAR(100) NOT NULL,
    id_kategori INT NOT NULL,
    kondisi ENUM(
        'Baik',
        'Rusak Ringan',
        'Rusak Berat'
    ) NOT NULL DEFAULT 'Baik',

    CONSTRAINT fk_alat_kategori
        FOREIGN KEY (id_kategori)
        REFERENCES kategori(id_kategori)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;


-- ============================================================
-- 4. TABEL TRANSAKSI
-- Relasi N:1 ke tabel mahasiswa
-- ============================================================

CREATE TABLE IF NOT EXISTS transaksi (
    id_transaksi INT AUTO_INCREMENT PRIMARY KEY,
    kode_transaksi VARCHAR(30) NOT NULL UNIQUE,
    id_mahasiswa INT NOT NULL,
    tanggal_pinjam DATE NOT NULL,
    batas_kembali DATE NOT NULL,
    status ENUM(
        'DIPINJAM',
        'SEBAGIAN_DIKEMBALIKAN',
        'SELESAI'
    ) NOT NULL DEFAULT 'DIPINJAM',

    CONSTRAINT fk_transaksi_mahasiswa
        FOREIGN KEY (id_mahasiswa)
        REFERENCES mahasiswa(id_mahasiswa)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;


-- ============================================================
-- 5. TABEL DETAIL_TRANSAKSI
-- Tabel penghubung transaksi dan alat (Relasi N:M)
-- ============================================================

CREATE TABLE IF NOT EXISTS detail_transaksi (
    id_detail INT AUTO_INCREMENT PRIMARY KEY,
    id_transaksi INT NOT NULL,
    id_alat INT NOT NULL,
    sudah_kembali TINYINT(1) NOT NULL DEFAULT 0,
    tanggal_kembali DATE NULL,
    kondisi_kembali ENUM(
        'Baik',
        'Rusak Ringan',
        'Rusak Berat'
    ) NULL,

    CONSTRAINT fk_detail_transaksi
        FOREIGN KEY (id_transaksi)
        REFERENCES transaksi(id_transaksi)
        ON UPDATE CASCADE
        ON DELETE CASCADE,

    CONSTRAINT fk_detail_alat
        FOREIGN KEY (id_alat)
        REFERENCES alat(id_alat)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT uq_detail
        UNIQUE (id_transaksi, id_alat)
) ENGINE=InnoDB;


-- ============================================================
-- 6. TABEL LOG AKTIVITAS SISTEM
-- ============================================================

CREATE TABLE IF NOT EXISTS log_aktivitas (
    id_log INT AUTO_INCREMENT PRIMARY KEY,
    waktu DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    pesan VARCHAR(255) NOT NULL
) ENGINE=InnoDB;