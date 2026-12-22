"""Kelas AplikasiWeb (Gambar 4.7): antarmuka Streamlit satu halaman sesuai rancangan Gambar 4.4.

Padanan: modelAktif -> model_aktif, pembentuk -> pembentuk, unggahFoto() -> unggah_foto(),
jalankanKlasifikasi() -> jalankan_klasifikasi(), tampilkanHasil(h) -> tampilkan_hasil(h).
Komponen: (1) area unggah, (2) pratinjau, (3) tombol Klasifikasikan, (4) panel hasil, (5) catatan penggunaan.

Perubahan: (a) hanya patch yang skornya >= threshold yang diberi kotak merah transparan, patch lain dibiarkan
polos; (b) threshold dapat disetel dengan penggeser pada panel hasil tanpa memproses ulang foto (skor per patch
disimpan pada session_state); nilai awal penggeser adalah threshold bawaan model (app_model/meta.json).
"""
import time

import streamlit as st
from PIL import Image, ImageDraw

from hasil_klasifikasi import DISCLAIMER, HasilKlasifikasi
from model_klasifikasi import ModelKlasifikasi
from pembentuk_patch import InputError, PembentukPatch


@st.cache_resource(show_spinner="Memuat model...")
def _muat() -> ModelKlasifikasi:
    m = ModelKlasifikasi()
    m.muat_model()
    return m


def _kotak_merah(foto, h: HasilKlasifikasi, u: int):
    """Kotak merah transparan hanya pada patch yang diklasifikasikan retak (skor >= threshold)."""
    dasar = foto.convert("RGBA")
    lapis = Image.new("RGBA", dasar.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lapis)
    w = max(3, foto.width // 400)
    for (r, c), f in zip(h.posisi, h.bendera):
        if f:
            d.rectangle([c * u, r * u, (c + 1) * u - 1, (r + 1) * u - 1],
                        fill=(255, 0, 0, 70), outline=(255, 0, 0, 255), width=w)
    return Image.alpha_composite(dasar, lapis).convert("RGB")


class AplikasiWeb:
    def __init__(self):
        self.pembentuk = PembentukPatch()
        self.model_aktif = None
        self.__berkas = None
        self.__foto = None
        self.__pesan = ""

    # (1) dan (2)
    def unggah_foto(self) -> None:
        self.__berkas = st.file_uploader("Unggah foto permukaan beton (JPG/PNG)", type=None,
                                         accept_multiple_files=False)
        self.__foto, self.__pesan = None, ""
        if self.__berkas is not None:
            data = self.__berkas.getvalue()
            if self.pembentuk.validasi_foto(data):
                self.__foto = self.pembentuk.baca_foto(data)
                st.image(self.__foto, caption=f"Pratinjau: {self.__berkas.name} "
                                              f"({self.__foto.width}×{self.__foto.height})", use_container_width=True)
            else:
                self.__pesan = self.pembentuk.pesan_kesalahan
                st.error(self.__pesan)

    def __kunci_foto(self):
        return (self.__berkas.name, self.__berkas.size) if self.__berkas is not None else None

    # (3) -> proses
    def jalankan_klasifikasi(self):
        if self.__berkas is None:
            st.warning("Belum ada foto yang diunggah. Pilih foto terlebih dahulu.")
            return None
        if self.__foto is None:
            return None            # pesan kesalahan sudah tampil pada langkah unggah
        try:
            t0 = time.perf_counter()
            patches, pos = self.pembentuk.potong(self.__foto)
            skor = self.model_aktif.prediksi_banyak(patches)
            detik = time.perf_counter() - t0
            st.session_state["mentah"] = {"kunci": self.__kunci_foto(), "skor": skor, "pos": pos, "detik": detik}
            h = HasilKlasifikasi()
            h.ringkas(skor, self.model_aktif.threshold, pos, detik)
            return h
        except InputError as e:
            st.error(str(e))
            return None

    # (4)
    def tampilkan_hasil(self, h: HasilKlasifikasi) -> None:
        st.subheader("Hasil klasifikasi")
        st.markdown(f"**Penanda foto:** {h.label_foto}")
        st.write(h.kalimat())
        st.write(f"Skor tertinggi: {h.skor_tertinggi:.3f}".replace(".", ","))
        st.write(f"Threshold: {h.threshold:.2f}".replace(".", ","))
        st.caption(f"Waktu proses {h.detik:.1f} detik.".replace(".", ","))
        st.image(_kotak_merah(self.__foto, h, self.pembentuk.ukuran_patch),
                 caption="Kotak merah = patch diklasifikasikan retak (satu kotak = satu patch, bukan garis retak)",
                 use_container_width=True)
        with st.expander("Skor per patch"):
            st.dataframe({"baris": [p[0] for p in h.posisi], "kolom": [p[1] for p in h.posisi],
                          "skor_retak": [round(float(v), 4) for v in h.skor],
                          "retak": [bool(f) for f in h.bendera]}, use_container_width=True)

    def __hasil_tersimpan(self):
        """Hasil mentah (skor per patch) untuk foto yang sedang diunggah, atau None."""
        m = st.session_state.get("mentah")
        if m is None or self.__foto is None or m["kunci"] != self.__kunci_foto():
            return None
        return m

    def jalankan(self) -> None:
        st.set_page_config(page_title="Klasifikasi Retak Permukaan Beton Jembatan", page_icon="🌉", layout="wide")
        st.title("Klasifikasi Retak Permukaan Beton Jembatan")
        try:
            self.model_aktif = _muat()
        except InputError as e:
            st.error(str(e))
            st.stop()
        kiri, kanan = st.columns(2)
        with kiri:
            self.unggah_foto()
            tekan = st.button("Klasifikasikan", type="primary", use_container_width=True)
        with kanan:
            if tekan:
                with st.spinner("Mengklasifikasi..."):
                    self.jalankan_klasifikasi()
            m = self.__hasil_tersimpan()
            if m is not None:
                awal = min(max(float(self.model_aktif.threshold), 0.05), 0.95)
                thr = st.slider("Threshold (nilai awal = threshold bawaan model)", 0.05, 0.95, awal, 0.01,
                                key="thr_" + str(self.__kunci_foto()))
                h = HasilKlasifikasi()
                h.ringkas(m["skor"], thr, m["pos"], m["detik"])
                self.tampilkan_hasil(h)
        st.info(DISCLAIMER)
