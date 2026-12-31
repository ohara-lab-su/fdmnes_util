#!/usr/bin/env python
"""XAS と LDOS の数値解析で共有する格子、強度、エネルギー基準の処理。"""

import numpy as np


def energy_grid(energy):
    """有限で空でない一次元のエネルギー格子を返す。"""
    grid = np.asarray(energy, dtype=float)
    if grid.ndim != 1:
        raise ValueError("Energy grid must be one-dimensional")
    if not grid.size:
        raise ValueError("Energy grid must not be empty")
    if not np.all(np.isfinite(grid)):
        raise ValueError("Energy grid contains non-finite values")
    return grid


def spectral_values(values, size):
    """先頭次元がエネルギー点数に一致する有限の強度配列を返す。"""
    data = np.asarray(values, dtype=float)
    if data.ndim == 0:
        raise ValueError("Spectrum values must have an energy dimension")
    if not np.all(np.isfinite(data)):
        raise ValueError("Spectrum contains non-finite values")
    if data.shape[0] != size:
        raise ValueError("Energy and data lengths differ")
    return data


def divide_intensity(
    values,
    divisor,
    *,
    error="Intensity weight must be a positive finite divisor",
):
    """エネルギー格子を変えず、正の有限な係数で強度を割る。"""
    if divisor is None or not np.isfinite(divisor) or divisor <= 0:
        raise ValueError(error)
    return values / divisor


def convert_energy(energy, edge, fermi_energy, *, input_is_photon, fermi):
    """計算軸を光子軸またはフェルミ準位基準に変換する。移動量だけなら原点を渡す。"""
    if input_is_photon:
        if fermi:
            return energy - fermi_energy - edge
        return energy
    if fermi:
        return energy - fermi_energy
    return energy + edge
