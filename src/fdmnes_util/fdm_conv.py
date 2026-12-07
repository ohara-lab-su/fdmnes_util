"""FDMNES の畳み込み XAS 出力 ``*_conv.txt`` を読み、確認済みの改訂行に応じて委譲する。

FdmConv は通常形式と2026年版の Header 付き形式を選ぶ。平均スペクトルの保存には SAE 由来の二列書式を使う。
"""
from pathlib import Path

from .fdm_conv_2016 import FdmConv2016
from .fdm_conv_2026 import FdmConv2026


class FdmConv:
    """FDMNES の畳み込み XAS 出力 `*_conv.txt` を読み書きする。"""
    def __init__(self, filename, *, format_year=None):
        """2026年の改訂行で始まる出力を検出する。形式を明示指定することもできる。"""
        self.path = Path(filename)
        if format_year is None:
            format_year = 2016
            stream = self.path.open(encoding="utf-8", errors="replace")
            try:
                if stream.readline().strip() == FdmConv2026.REVISION_HEADER:
                    format_year = 2026
            finally:
                stream.close()
        if format_year == 2016:
            self._reader = FdmConv2016(self.path)
        elif format_year == 2026:
            self._reader = FdmConv2026(self.path)
        else:
            raise ValueError(f"Unverified convolution layout: {format_year}")

        self.format_year = format_year
        self.header = self._reader.header
        self.values = self._reader.values
        self.energy = self._reader.energy
        self.xas = self._reader.xas
        self.preamble = getattr(self._reader, "preamble", [])
        self.parameters = getattr(self._reader, "parameters", {})
        self.shifts = getattr(self._reader, "shifts", ())

    def select_reader(self):
        """選んだ年別リーダーを返す。"""
        return self._reader

    def get_eng(self):
        """出力のエネルギー軸を返す。"""
        return self._reader.get_eng()

    def get_xas(self, spin=0):
        """指定した吸収強度列を返す。"""
        return self._reader.get_xas(spin=spin)

    @staticmethod
    def write_spectrum(filename, spectrum):
        """平均スペクトルは共通の SAE 書式で保存する。"""
        return FdmConv2016.write_spectrum(filename, spectrum)
