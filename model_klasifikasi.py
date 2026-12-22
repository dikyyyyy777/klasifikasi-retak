"""Kelas ModelKlasifikasi (Gambar 4.7): memuat berkas model dan menghitung probabilitas retak per patch.

Padanan: berkasModel -> berkas_model, threshold -> threshold, muatModel() -> muat_model(), prediksi(patch) -> prediksi(patch).
Rescaling berada di dalam model, sehingga prapemrosesan identik dengan pelatihan (subbab 3.2.4a).
"""
import os

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import json
from pathlib import Path

import numpy as np

from pembentuk_patch import InputError

HERE = Path(__file__).resolve().parent
MODEL_DIR = HERE / "app_model"


class ModelKlasifikasi:
    def __init__(self, folder: Path = MODEL_DIR):
        self.__folder = Path(folder)
        self.__berkas_model = str(self.__folder / "model.keras")
        self.meta = {}
        self.__threshold = 0.5
        self.__model = None

    @property
    def berkas_model(self) -> str:
        return self.__berkas_model

    @property
    def threshold(self) -> float:
        return self.__threshold

    def muat_model(self) -> None:
        meta_p = self.__folder / "meta.json"
        if not meta_p.exists() or not Path(self.__berkas_model).exists():
            raise InputError("Berkas model aplikasi belum ada. Jalankan  python s09_export_app.py  terlebih dahulu.")
        import keras
        self.meta = json.loads(meta_p.read_text(encoding="utf-8"))
        self.__threshold = float(self.meta["threshold"])
        self.__model = keras.models.load_model(self.__berkas_model, compile=False)

    def prediksi(self, patch) -> float:
        """Probabilitas retak untuk SATU patch (224 x 224 x 3, nilai 0-255)."""
        return float(self.prediksi_banyak(np.asarray(patch, dtype="float32")[None])[0])

    def prediksi_banyak(self, patches, batch: int = 32) -> np.ndarray:
        """Probabilitas retak untuk banyak patch sekaligus (lebih cepat; dipakai aplikasi)."""
        if self.__model is None:
            self.muat_model()
        return self.__model.predict(np.asarray(patches, dtype="float32"), batch_size=batch, verbose=0).ravel()
