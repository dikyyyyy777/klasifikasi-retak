"""Prototipe aplikasi web klasifikasi retak permukaan beton jembatan (Streamlit).

Jalankan:  streamlit run app.py
Struktur program mengikuti class diagram (Gambar 4.7): aplikasi_web.py (AplikasiWeb), pembentuk_patch.py (PembentukPatch),
model_klasifikasi.py (ModelKlasifikasi), hasil_klasifikasi.py (HasilKlasifikasi).
"""
from aplikasi_web import AplikasiWeb

AplikasiWeb().jalankan()
