#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""生 XAS ``<Filout>.txt`` と畳み込み XAS ``*_conv.txt`` を使う数値解析。

AnalyzeFdmXas は対応するリーダーや数値配列から平均とエネルギー軸変換を行う。全サイト処理では ``<Filout>_N.txt`` または ``<Filout>_N_conv.txt`` をリーダー経由で読み、サイト順の配列を返す。
"""
from pathlib import Path

import numpy as np

from .fdm_conv import FdmConv
from .fdm_txt import FdmTxt
from .util.spectrum import (
    convert_energy,
    divide_intensity,
    energy_grid,
    spectral_values,
)


class AnalyzeFdmXas:
    """生 XAS ``<Filout>.txt`` と畳み込み XAS ``*_conv.txt`` のリーダーを使い、スペクトルを数値解析する。"""
    @staticmethod
    def average(spectra, weights=None):
        """各スペクトルの先頭の吸収強度列を平均する。

        Args:
            spectra: 同じ格子のリーダー、または換算済みの (エネルギー, 強度) の並び。
            weights: スペクトルごとの相対重み。省略時は等重み。

        Returns:
            tuple[numpy.ndarray, numpy.ndarray]: 共通のエネルギー格子と平均 XAS。

        Raises:
            ValueError: スペクトルが空、格子が異なる、または重みが不正な場合。
        """
        spectra = list(spectra)
        if not spectra:
            raise ValueError("No spectra")

        energy = None
        intensities = []
        for spectrum in spectra:
            if isinstance(spectrum, tuple) and not hasattr(spectrum, "xas"):
                axis, intensity = AnalyzeFdmXas._spectrum_arrays(*spectrum)
            else:
                axis = np.asarray(spectrum.energy)
                intensity = spectrum.xas[:, 0]
            intensities.append(intensity)
            if energy is None:
                energy = axis
            elif not np.array_equal(energy, axis):
                raise ValueError(
                    "Energy grids are different; interpolation not requested"
                )

        if weights is None:
            weights = np.ones(len(spectra))
        else:
            weights = np.asarray(weights, dtype=float)

        if weights.shape != (len(spectra),) or not np.all(np.isfinite(weights)):
            raise ValueError("Invalid weights")
        if np.sum(weights) == 0:
            raise ValueError("Invalid weights")


        values = np.stack(intensities)
        average = np.average(values, axis=0, weights=weights)
        return energy, average

    @classmethod
    def average_sites(cls, spectra, multiplicities, *, sites, atoms):
        """同一格子上の吸収原子あたりの曲線を、等価原子数で重み付けして平均する。"""
        weights = tuple(multiplicities)
        cls.check_multiplicities(weights, sites=sites, atoms=atoms)
        return cls.average(spectra, weights)

    @staticmethod
    def check_multiplicities(weights, *, sites, atoms):
        """独立サイトごとの等価原子数とセル内の対象原子の総数を照合する。"""
        counts = tuple(weights)
        if len(counts) != sites or not counts or any(n < 1 or not float(n).is_integer() for n in counts):
            raise ValueError(f"Invalid multiplicities for {sites} sites: {counts}")
        if sum(counts) != atoms:
            raise ValueError(f"Expected {atoms} equivalent atoms, got {sum(counts)}")

    @staticmethod
    def comparison_conditions(inp, *, green, quadrupole=False):
        """解法と四重極指定を確認し、出力名とこの二項目以外の入力条件を返す。

        2026年形式の入力を比較する。Dpos は Å 単位の数値で比較し、
        その他の記録は入力順を含めて各キーワード内で保持する。
        """
        if inp.get_green() != green or inp.get_quadrupole() != quadrupole:
            raise ValueError(f"解法または四重極指定が異なります: {inp.path}")
        conditions = inp.tags.copy()
        for key in ("filout", "green", "quadrupole"):
            conditions.pop(key, None)
        if "dpos" in conditions:
            conditions["dpos"] = inp.get_dpos()
        return conditions

    @staticmethod
    def execution_conditions(log, *, green, quadrupole=False):
        """BAV の解法と双極子・四重極の有無を照合し、準位と畳み込み条件を返す。"""
        settings = log.get_xas_conditions()
        if settings.pop("green") != green or not settings.pop("dipole"):
            raise ValueError(f"解法または双極子の指定が異なります: {log.path}")
        if settings.pop("quadrupole") != quadrupole:
            raise ValueError(f"四重極の実行記録が異なります: {log.path}")
        return settings

    @staticmethod
    def polarization_components(log, raw, *, scale=1.0):
        """直交3方向の等重み平均を生の等方 XAS と照合し、吸収原子あたりに換算する。

        戻り値は BAV の原格子と (100), (010), (001) 順の3列。scale は Mb から kb なら 1000。
        """
        energy, spectra = log.get_xas_components()
        total = spectra["total"]
        components = np.column_stack([total[key] for key in ("(100)", "(010)", "(001)")])
        components *= raw.xas_per_absorber(scale)
        AnalyzeFdmXas._check_components(
            energy, components.mean(axis=1), raw, "<xanes>", scale, atol=1e-9,
        )
        return energy, components

    @staticmethod
    def _check_components(energy, values, reader, column, scale, *, atol):
        """BAV は有効数字6桁。補間前の原格子と吸収原子あたりの強度を照合する。"""
        if not np.array_equal(energy, reader.get_eng()):
            raise ValueError(f"BAV と XAS の格子が異なります: {reader.path}")
        expected = reader.xas_per_absorber(reader.get_xas_by_name(column) * scale)
        if not np.allclose(values, expected, rtol=2e-5, atol=atol * abs(scale)):
            raise ValueError(f"BAV の成分と生 XAS が一致しません: {reader.path}")

    @staticmethod
    def transition_terms(log, raw, *, dipole=None, column="<xanes>", scale=1.0):
        """BAV の遷移項を生 XAS の格子と照合し、吸収原子あたりに換算する。

        Args:
            log: 四重極を含む計算の FdmBav。
            raw: 同じ計算の FdmTxt。
            dipole: 同一構造の双極子計算の FdmTxt。指定時は E1E1 と照合する。
            column: 共通の偏光列名。既定は等方平均。
            scale: 出力の強度単位に掛ける係数。Mb から kb へは 1000。

        Returns:
            numpy.ndarray: E1E1、E1E2、E2E2 の順の三つの強度配列。
        """
        energy, components = log.get_xas_components()
        signals = []
        for term in ("E1E1", "E1E2", "E2E2"):
            if column not in components.get(term, {}):
                raise ValueError(f"{term} の {column} 列がありません: {log.path}")
            signals.append(components[term][column])
        terms = np.asarray(signals) * raw.xas_per_absorber(scale)
        checks = [(terms.sum(axis=0), raw)]
        if dipole is not None:
            checks.append((terms[0], dipole))
        for values, reader in checks:
            AnalyzeFdmXas._check_components(energy, values, reader, column, scale, atol=1e-10)
        return terms

    @staticmethod
    def photon_energy(
        convolution,
        raw_xas,
        *,
        subtract_fermi=False,
        fermi_energy=None,
    ):
        """畳み込み XAS のエネルギー軸を光子エネルギーに変換する。

        エネルギーと吸収強度は畳み込みファイルの同じ行から取得する。生 XAS とはエネルギー格子が異なる場合がある。

        Args:
            convolution: 畳み込み出力を保持する FdmConv。
            raw_xas: 対応する生 XAS と吸収端・フェルミエネルギーを保持する FdmTxt。
            subtract_fermi: True の場合はフェルミエネルギーを引く。
            fermi_energy: エネルギー軸の基準に対応するフェルミエネルギー（eV）。

        Returns:
            tuple[numpy.ndarray, numpy.ndarray]: 変換後のエネルギーと XAS 強度。

        Raises:
            ValueError: 必要な吸収端またはフェルミエネルギーの記録がない場合。
        """
        if raw_xas.edge_energy is None:
            raise ValueError("Missing E_edge")

        if subtract_fermi and fermi_energy is None:
            raise ValueError("Missing Fermi energy")

        zero = 0.0
        if subtract_fermi:
            zero = fermi_energy

        energy = convolution.energy + raw_xas.edge_energy - zero
        intensity = convolution.xas[:, 0]
        return energy, intensity

    @staticmethod
    def fermi_relative_convolution(convolution, raw_xas):
        """畳み込み XAS のエネルギー軸をフェルミ準位基準に変換する。

        SAE の `fdXAS_specified.py` に従い、`*_conv.txt` のエネルギー列からフェルミエネルギーだけを引く。

        Args:
            convolution: 畳み込み出力を保持する FdmConv。
            raw_xas: 対応する生 XAS と吸収端・フェルミエネルギーを保持する FdmTxt。

        Returns:
            tuple[numpy.ndarray, numpy.ndarray]: 元の行順でのフェルミ準位基準エネルギーと吸収強度。
        """
        energy = convolution.get_eng().copy()
        intensity = convolution.get_xas().copy()
        fermi_energy = raw_xas.get_efermi()
        energy -= fermi_energy
        return energy, intensity

    @staticmethod
    def energy_shift(raw_xas, *, input_is_photon, fermi_position=None, energy_offset=0.0):
        """入力軸からの移動量と移動後の EF の表示位置を eV で返す。

        None は光子軸、0 は EF 基準、その他の数値は EF を置く比較用の座標。
        energy_offset は基準を選んだ後で全曲線と目印に加える位置合わせ量。
        E_edge は光子軸への換算値。旧形式の E_Fermi は出力軸の補正であり、
        欠落時の互換値 0 は準位の測定値ではない。BAV の内部準位は加算しない。
        """
        edge = raw_xas.get_eedge()
        if edge is None:
            raise ValueError("The raw XAS file has no edge energy")
        if not np.isfinite(edge):
            raise ValueError("The absorption-edge energy must be finite")
        offset = raw_xas.get_efermi()
        if not np.isfinite(offset):
            raise ValueError("The Fermi energy must be finite")
        relative = fermi_position is not None
        shift = convert_energy(0.0, edge, offset, input_is_photon=input_is_photon, fermi=relative)
        if not np.isfinite(energy_offset):
            raise ValueError("The energy offset must be finite")
        if relative:
            if not np.isfinite(fermi_position):
                raise ValueError("The requested Fermi position must be finite")
            shift += fermi_position
        else:
            fermi_position = edge + offset
        return shift + energy_offset, fermi_position + energy_offset

    @classmethod
    def energy_reference(cls, energy, raw_xas, *, input_is_photon, fermi=False, fermi_position=None):
        """光子軸、EF をゼロとする軸（fermi=True）、指定位置の軸のいずれかに移す。"""
        if fermi and fermi_position is not None:
            raise ValueError("Specify either fermi or fermi_position")
        shift, _ = cls.energy_shift(
            raw_xas, input_is_photon=input_is_photon, fermi_position=0.0 if fermi else fermi_position,
        )
        return np.asarray(energy) + shift

    @classmethod
    def site_spectra(
        cls,
        base_name,
        site_indices,
        *,
        convolved=True,
        input_is_photon=None,
        fermi=None,
    ):
        """全サイト計算の出力を指定サイト順に読み込む。

        軸を変換する場合は input_is_photon と fermi を両方指定する。両方を省略するとファイルの軸を使う。

        Args:
            base_name: ディレクトリを含められる Filout 接頭辞。
            site_indices: 描画順に並べた1始まりの吸収サイト番号。
            convolved: True の場合は畳み込み、False の場合は生のサイトスペクトルを読む。
            input_is_photon: 計算入力で Energpho を指定しているか。
            fermi: True の場合はフェルミ準位基準、False の場合は光子エネルギー基準。

        Returns:
            list[tuple]: エネルギー、強度、サイトラベルの組のリスト。

        Raises:
            ValueError: サイト番号またはエネルギー基準の指定が不正な場合。
            OSError: 指定のスペクトルを開けない場合。
        """
        indices = list(site_indices)
        if not indices:
            raise ValueError("At least one absorbing site is required")
        if len(set(indices)) != len(indices):
            raise ValueError("Duplicate absorbing-site numbers")

        if (input_is_photon is None) != (fermi is None):
            raise ValueError("Specify both energy-reference options")

        result = []
        for index in indices:
            if not isinstance(index, int) or index < 1:
                raise ValueError(f"Invalid absorbing-site number: {index!r}")

            prefix = Path(f"{base_name}_{index}")
            raw_path = Path(f"{prefix}.txt")
            if convolved:
                output_path = Path(f"{prefix}_conv.txt")
                reader = FdmConv(output_path)
            else:
                reader = FdmTxt(raw_path)

            energy = reader.get_eng()
            intensity = reader.get_xas().copy()

            if input_is_photon is None:
                energy = energy.copy()
            else:
                if convolved:
                    raw_xas = FdmTxt(raw_path)
                else:
                    # 生スペクトルでは同じ reader が強度と吸収端を保持している。
                    raw_xas = reader
                energy = cls.energy_reference(
                    energy,
                    raw_xas,
                    input_is_photon=input_is_photon,
                    fermi=fermi,
                )

            label = f"absorber={index}"
            result.append((energy, intensity, label))

        return result

    @staticmethod
    def _spectrum_arrays(energy, signal):
        """同じ格子上のエネルギーと強度を一組として確認する。"""
        x = energy_grid(energy)
        y = spectral_values(signal, x.size)
        if y.ndim != 1:
            raise ValueError("Expected one intensity column")
        return x, y

    @staticmethod
    def interpolate(energy, signal, grid, *, bounds="raise"):
        """同じエネルギー基準の指定格子へ XAS または LDOS を線形補間する。

        元の格子は狭義単調増加とする。範囲外は既定で拒否し、bounds に
        "edge" を指定した場合だけ端点の強度で補う。
        """
        x, y = AnalyzeFdmXas._spectrum_arrays(energy, signal)
        target = energy_grid(grid)
        if not np.all(np.diff(x) > 0):
            raise ValueError("Energy must be strictly increasing")
        if bounds == "raise":
            if target.min() < x[0] or target.max() > x[-1]:
                raise ValueError("Target grid exceeds the input energy range")
        elif bounds != "edge":
            raise ValueError(f"Unknown bounds policy: {bounds}")
        return np.interp(target, x, y)

    @classmethod
    def xas_curves(
        cls, raw, conv, *, raw_column=None, shift=0.0, per_absorber=False,
        scale=1.0, grid=None, bounds="raise",
    ):
        """生・畳み込み XAS をそれぞれの格子で換算し、二つの (軸, 強度) を返す。

        raw_column を省略した場合の生曲線は None。各軸を shift eV 移した後、
        grid 指定時だけ interpolate で補間する。scale は Mb から kb なら 1000。
        """
        def curve(reader, values):
            energy = reader.get_eng() + shift
            if grid is not None:
                values = cls.interpolate(energy, values, grid, bounds=bounds)
                energy = np.asarray(grid, dtype=float)
            if per_absorber:
                values = raw.xas_per_absorber(values)
            if scale != 1.0:
                values = values * scale
            return energy, values

        before = None
        if raw_column is not None:
            before = curve(raw, raw.get_xas_by_name(raw_column))
        return before, curve(conv, conv.get_xas())

    @staticmethod
    def main_peak(energy, signal, limits):
        """指定閉区間で強度が最大の点のエネルギーと強度を返す。同値なら先頭を取る。"""
        x, y = AnalyzeFdmXas._spectrum_arrays(energy, signal)
        lower, upper = limits
        indices = np.flatnonzero((x >= lower) & (x <= upper))
        if not indices.size:
            raise ValueError(f"No spectral points in {limits}")
        index = indices[np.argmax(y[indices])]
        return float(x[index]), float(y[index])

    @staticmethod
    def normalize_peak(energy, signal, limits=None):
        """指定区間（省略時は全域）の主峰を 1 とし、エネルギー軸を保つ。"""
        if limits is None:
            limits = (-np.inf, np.inf)
        _, height = AnalyzeFdmXas.main_peak(energy, signal, limits)
        return divide_intensity(
            np.asarray(signal, dtype=float),
            height,
            error=f"No positive peak in {limits}",
        )

    @staticmethod
    def shift_curves(curves, input_file, raw, fermi):
        """計算 XAS のメタデータに基づいて各曲線のエネルギー格子を移動する。

        Args:
            curves: エネルギー、強度、ラベルの組の並び。
            input_file: 計算条件とエネルギー基準を読む FdmInp。
            raw: 吸収端とフェルミエネルギーを保持する生 XAS リーダー。
            fermi: True の場合はフェルミ準位基準、False の場合は光子エネルギー基準。

        Returns:
            list[tuple]: 指定されたエネルギー基準での曲線の並び。
        """
        input_is_photon = input_file.get_energygpho()
        shifted = []
        for grid, intensity, label in curves:
            energy = AnalyzeFdmXas.energy_reference(
                grid,
                raw,
                input_is_photon=input_is_photon,
                fermi=fermi,
            )
            shifted.append((energy, intensity, label))
        return shifted
