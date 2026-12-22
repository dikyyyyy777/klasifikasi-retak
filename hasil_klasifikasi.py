"""Kelas HasilKlasifikasi (Gambar 4.7): meringkas skor per patch menjadi keluaran tingkat foto.

Padanan: labelFoto, jumlahPatchRetak, persenPatchRetak, skorTertinggi -> label_foto, jumlah_patch_retak,
persen_patch_retak, skor_tertinggi; ringkas(skor, thr) -> ringkas(skor, thr).
Aturan (subbab 3.2.4b): foto diberi penanda 'Diduga mengandung retak' bila sedikitnya satu patch memiliki skor >= threshold.
Penanda tingkat foto adalah alat bantu penyaringan, bukan metrik evaluasi.
"""
import numpy as np

LABEL_RETAK = "Diduga mengandung retak"
LABEL_AMAN = "Tidak terdeteksi retak"
DISCLAIMER = ("Catatan: hasil merupakan alat bantu skrining awal dari prototipe penelitian, "
              "bukan pengganti inspeksi jembatan oleh tenaga ahli.")


class HasilKlasifikasi:
    def __init__(self):
        self.label_foto = ""
        self.jumlah_patch_retak = 0
        self.persen_patch_retak = 0.0
        self.skor_tertinggi = 0.0
        self.jumlah_patch = 0
        self.threshold = 0.5
        self.skor = np.array([])
        self.bendera = np.array([], dtype=bool)
        self.posisi = []
        self.detik = 0.0

    def ringkas(self, skor, thr: float, posisi=None, detik: float = 0.0) -> None:
        self.skor = np.asarray(skor, dtype="float64")
        self.threshold = float(thr)
        self.bendera = self.skor >= self.threshold
        self.jumlah_patch = int(len(self.skor))
        self.jumlah_patch_retak = int(self.bendera.sum())
        self.persen_patch_retak = 100.0 * self.jumlah_patch_retak / self.jumlah_patch if self.jumlah_patch else 0.0
        self.skor_tertinggi = float(self.skor.max()) if self.jumlah_patch else 0.0
        self.label_foto = LABEL_RETAK if self.jumlah_patch_retak >= 1 else LABEL_AMAN
        self.posisi = list(posisi) if posisi is not None else []
        self.detik = float(detik)

    def kalimat(self) -> str:
        return (f"Patch retak: {self.jumlah_patch_retak} dari {self.jumlah_patch} "
                f"({self.persen_patch_retak:.1f}%)".replace(".", ","))
