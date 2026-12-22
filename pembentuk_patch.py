"""Kelas PembentukPatch (Gambar 4.7): memvalidasi foto dan memotongnya menjadi patch 224 x 224 piksel.

Padanan nama pada class diagram (Gambar 4.7) -> nama Python:
    ukuranPatch -> ukuran_patch      validasiFoto(foto) -> validasi_foto(data)      potong(foto) -> potong(foto)
Alur sama dengan eksperimen (subbab 3.2.4b): potong pada resolusi asli, tanpa tumpang tindih.
"""
import io

import numpy as np
from PIL import Image, UnidentifiedImageError

MAX_BYTES = 25 * 1024 * 1024
MAX_PATCHES = 600
ALLOWED = {"JPEG", "PNG"}


class InputError(Exception):
    """Kesalahan masukan pengguna (pesan ditampilkan apa adanya)."""


class PembentukPatch:
    def __init__(self, ukuran_patch: int = 224):
        self.__ukuran_patch = ukuran_patch
        self.pesan_kesalahan = ""

    @property
    def ukuran_patch(self) -> int:
        return self.__ukuran_patch

    def baca_foto(self, data: bytes) -> Image.Image:
        """Baca dan periksa foto; melempar InputError berisi pesan yang jelas bila tidak sesuai."""
        if not data:
            raise InputError("Belum ada foto yang diunggah.")
        if len(data) > MAX_BYTES:
            raise InputError(f"Ukuran berkas melebihi {MAX_BYTES // (1024 * 1024)} MB.")
        try:
            img = Image.open(io.BytesIO(data))
            fmt = img.format
            img.load()
        except (UnidentifiedImageError, OSError, SyntaxError):
            raise InputError("Berkas bukan gambar yang valid. Unggah foto berformat JPG atau PNG.")
        if fmt not in ALLOWED:
            raise InputError(f"Format {fmt} tidak didukung. Unggah foto berformat JPG atau PNG.")
        img = img.convert("RGB")
        if img.width < self.__ukuran_patch or img.height < self.__ukuran_patch:
            raise InputError(f"Foto terlalu kecil ({img.width}x{img.height}). "
                             f"Minimal {self.__ukuran_patch}x{self.__ukuran_patch} piksel.")
        return img

    def validasi_foto(self, data: bytes) -> bool:
        """True bila foto valid; bila tidak, False dan alasannya disimpan di self.pesan_kesalahan."""
        try:
            self.baca_foto(data)
        except InputError as e:
            self.pesan_kesalahan = str(e)
            return False
        self.pesan_kesalahan = ""
        return True

    def potong(self, foto: Image.Image):
        """Potong menjadi patch tanpa tumpang tindih. Kembalikan (array N x 224 x 224 x 3, daftar (baris, kolom))."""
        u = self.__ukuran_patch
        arr = np.asarray(foto, dtype=np.uint8)
        H, W = arr.shape[:2]
        rows, cols = H // u, W // u
        if rows * cols > MAX_PATCHES:
            raise InputError(f"Foto terlalu besar ({rows * cols} patch; maksimum {MAX_PATCHES}). "
                             "Perkecil foto atau potong sebagian.")
        patches, pos = [], []
        for r in range(rows):
            for c in range(cols):
                patches.append(arr[r * u:(r + 1) * u, c * u:(c + 1) * u])
                pos.append((r, c))
        return np.stack(patches).astype("float32"), pos
