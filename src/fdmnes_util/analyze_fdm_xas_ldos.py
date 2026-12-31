#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""同一計算の XAS と原子別 LDOS を、各ファイルのリーダーから組み合わせる。"""

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import NamedTuple, Optional

import numpy as np

from .analyze_fdm_xas import AnalyzeFdmXas
from .fdm_bav import FdmBav
from .fdm_conv import FdmConv
from .fdm_sd import FdmSd
from .fdm_txt import FdmTxt


class XasLdosData(NamedTuple):
    """各曲線の独立した格子と、共通のエネルギー基準の情報。"""

    raw: Optional[tuple]
    convolved: tuple
    dos_energy: object
    sd: object
    fermi_position: float
    has_efermi: bool


class IncompleteCase(ValueError):
    """出力に終了記録または必要な吸収中心がない。"""


@dataclass
class SiteSpectra:
    """単一サイトの指定軸と強度の2列配列。多重度は平均用で、強度に掛けていない。"""

    name: str
    folder: Path
    displacement: float
    multiplicity: int
    edge: float
    raw: np.ndarray
    convolved: np.ndarray
    orbitals: dict
    symmetry: str
    absorber: int | None
    fermi_position: float | None = None
    has_efermi: bool = False
    per_absorber: bool = False
    scale: float = 1.0

    def on_raw_grid(self, columns, *, bounds="raise"):
        """生 XAS の格子に指定した曲線をそろえる。規格化は各曲線の原格子で行う。"""
        energy = self.raw[:, 0]
        rows = [energy]
        for key in columns:
            if key in ("raw_normalized", "conv_normalized"):
                curve = self.raw if key == "raw_normalized" else self.convolved
                axis, signal = curve.T
                values = AnalyzeFdmXas.normalize_peak(axis, signal)
            else:
                axis, values = self.orbitals[key].T
            if not np.array_equal(axis, energy):
                values = AnalyzeFdmXas.interpolate(axis, values, energy, bounds=bounds)
            rows.append(values)
        return np.asarray(rows)


class AnalyzeFdmXasLdos:
    """一つの入力と Filout に対応する出力を扱う。SD と BAV は必要なときだけ読む。

    明示的な prefix は配布コマンドの出力名指定。省略時は入力と同じ場所の
    Filout を用いる。個別の入力形式・年別出力形式は各リーダーが解釈する。
    """

    def __init__(self, inp, prefix=None, *, multiplicity=1):
        if multiplicity < 1 or not float(multiplicity).is_integer():
            raise ValueError("Multiplicity must be a positive integer")
        self.multiplicity = multiplicity
        self.inp = inp
        if prefix is None:
            filout = inp.get_filout()
            if not filout:
                raise ValueError(f"Missing Filout: {inp.path}")
            prefix = inp.path.parent / filout
        self.prefix = Path(prefix)

    @classmethod
    def from_case(cls, inp, *, filout, displacement, absorber=None, equivalent_rows=None,
                  multiplicity=1, radius=None):
        """2026年形式の入力を指定した単一サイトの計算条件と照合する。

        displacement は Å 単位の3成分。None は Dpos の指定なしを意味する。
        吸収原子行を指定した場合は、明示的な Absorber と等価行の一覧を使う。
        radius は単一のクラスタ半径（Å）。多重度は平均の重みとして保持する。
        """
        if inp.get_filout() != filout:
            raise ValueError(f"Filout が異なります: {inp.path}")
        vector = inp.get_dpos()
        if displacement is not None and np.shape(displacement) != (3,):
            raise ValueError("Expected a three-component displacement")
        if (vector is None) != (displacement is None) or (
            vector is not None and not np.allclose(vector, displacement, atol=1e-8, rtol=0)
        ):
            raise ValueError(f"Dpos が異なります: {inp.path}")
        if radius is not None and inp.get_radius() != (radius,):
            raise ValueError(f"Radius が異なります: {inp.path}")
        if absorber is not None or equivalent_rows is not None:
            rows = () if equivalent_rows is None else tuple(equivalent_rows)
            if ("absorber" not in inp.tags or inp.get_absorbers() != [absorber]
                    or absorber not in rows or len(set(rows)) != len(rows) or len(rows) != multiplicity):
                raise ValueError(f"吸収位置または多重度が異なります: {inp.path}")
        return cls(inp, multiplicity=multiplicity)

    @staticmethod
    def check_inputs(*, fdm=None, green=None, quadrupole=None):
        """計算ごとの解法と遷移指定を確かめ、共通の入力条件と多重度を照合する。"""
        reference = None
        for run, use_green, use_quadrupole in (
            (fdm, False, False), (green, True, False), (quadrupole, False, True),
        ):
            if run is None:
                continue
            conditions = AnalyzeFdmXas.comparison_conditions(
                run.inp, green=use_green, quadrupole=use_quadrupole,
            )
            key = conditions, run.multiplicity
            if reference is not None and key != reference:
                raise ValueError(f"計算の入力条件または多重度が異なります: {run.inp.path}")
            reference = key

    @cached_property
    def raw(self):
        """生 XAS のリーダー。"""
        return FdmTxt(f"{self.prefix}.txt")

    @cached_property
    def conv(self):
        """畳み込み XAS のリーダー。"""
        return FdmConv(f"{self.prefix}_conv.txt")

    @cached_property
    def log(self):
        """同じ出力接頭辞の実行ログ。"""
        return FdmBav(f"{self.prefix}_bav.txt")

    def check_output(self, *, edge=None, same_grid=False, green=None, quadrupole=False):
        """終了記録と指定された吸収端・格子を照合する。green 指定時は解法と遷移項も検証し、実行条件を返す。"""
        if not self.log.has_total_time():
            raise IncompleteCase(f"BAV に Total time がありません: {self.log.path}")
        if edge is not None and self.raw.get_eedge() != edge:
            raise ValueError(f"吸収端が異なります: {self.raw.path}")
        if same_grid and not np.array_equal(self.raw.get_eng(), self.conv.get_eng()):
            raise ValueError(f"畳み込み前後の格子が異なります: {self.prefix}")
        if green is not None:
            return AnalyzeFdmXas.execution_conditions(self.log, green=green, quadrupole=quadrupole)

    def energy_shift(self, fermi_position=None):
        """同一計算の XAS と LDOS に適用する移動量と EF の表示位置（eV）。"""
        return AnalyzeFdmXas.energy_shift(
            self.raw, input_is_photon=self.inp.get_energygpho(), fermi_position=fermi_position,
        )

    def checked_convolution(self, *, fermi_position=None):
        """入力より新しい一式の出力と周囲の LDOS を確認して指定軸の畳み込み曲線を返す。"""
        sites = self.sites
        if len(sites) < 2:
            raise ValueError(f"周囲の LDOS がありません: {self.log.path}")
        start = self.inp.path.stat().st_mtime_ns
        paths = [self.log.path, self.raw.path, self.conv.path]
        paths.extend(site["path"] for site in sites.values())
        for path in paths:
            if path.stat().st_mtime_ns < start:
                raise ValueError(f"入力より古い出力です: {path}")
        if len(self.conv.get_eng()) < 2:
            raise ValueError(f"畳み込み XAS の点数が足りません: {self.conv.path}")
        shift, _ = self.energy_shift(fermi_position)
        return self.conv.get_eng() + shift, self.conv.get_xas()

    def compare_convolutions(self, green, *, fermi_position=None):
        """同じ入力条件の FDM と Green の畳み込み曲線と各 EF の表示位置を返す。"""
        self.check_inputs(fdm=self, green=green)
        curves = {"weight": self.multiplicity}
        for label, run in (("fdm", self), ("green", green)):
            curves[label] = run.checked_convolution(fermi_position=fermi_position)
            _, curves[f"{label}_fermi"] = run.energy_shift(fermi_position)
        return curves

    def spectra(self, sd, *, fermi=False, fermi_position=None, raw_column=None, per_absorber=False, scale=1.0):
        """指定した SD と生・畳み込み XAS の原格子を保ち、エネルギー基準をそろえる。"""
        if fermi and fermi_position is not None:
            raise ValueError("Specify either fermi or fermi_position")
        shift, marker = self.energy_shift(0.0 if fermi else fermi_position)
        raw, conv = AnalyzeFdmXas.xas_curves(
            self.raw, self.conv, raw_column=raw_column, shift=shift,
            per_absorber=per_absorber, scale=scale,
        )
        return XasLdosData(
            raw, conv, sd.get_eng() + shift, sd, marker, self.raw.has_efermi(),
        )

    @staticmethod
    def read_xas_ldos(
        inp,
        prefix,
        sd_path,
        *,
        format_year=None,
        ispin=1,
        fermi=False,
        fermi_position=None,
        raw_column=None,
        per_absorber=False,
    ):
        """単一計算の XAS と LDOS をそれぞれの格子で共通の基準に移す。

        prefix は Filout のパス。sd_path は選択済みの SD ファイル。
        raw_column を省略すると畳み込み前の強度列は取得しない。
        per_absorber は XAS のみに適用する。

        Returns:
            XasLdosData: 畳み込み前の曲線または None、畳み込み後の曲線、
                LDOS のエネルギー、SD リーダー、軸上のフェルミ準位、
                フェルミ準位の記録の有無。エネルギー単位は eV。
        """
        sd = FdmSd(sd_path, format_year=format_year, ispin=ispin).select_reader()
        return AnalyzeFdmXasLdos(inp, prefix).spectra(
            sd, fermi=fermi, fermi_position=fermi_position, raw_column=raw_column, per_absorber=per_absorber,
        )

    @staticmethod
    def orbital_components(sd, orbital, labels, *, spin=0):
        """指定スピンの射影成分を名前別に返し、成分和を同じ SD の軌道群と照合する。"""
        components = {label: sd.get_pdos(lm=label, spin=spin) for label in labels}
        density = sd.get_ldos(l=orbital, spin=spin)
        summed = np.zeros_like(density)
        for values in components.values():
            summed += values
        if not components or not np.allclose(summed, density, rtol=3e-5, atol=1e-9):
            raise ValueError(f"{sd.path} {orbital} と成分和が一致しません")
        return components

    @cached_property
    def sites(self):
        """対称化クラスタの ia と実際の SD を対応付ける。"""
        self.check_output()
        return self.log.get_ldos_sites(check_files=True)

    @cached_property
    def center(self):
        """原点にある吸収原子を一意に決める。"""
        return self.log.select_ldos_center(self.sites)

    @cached_property
    def center_sd(self):
        """吸収中心の SD。"""
        return FdmSd(self.center["path"], format_year=None, ispin=self.inp.get_ispin()).select_reader()

    def ldos_curves(self, orbitals, *, neighbors=(), projections=None, shift=0.0,
                    grid=None, bounds="raise", coordination=None, require_neighbors=False):
        """中心と指定した近接殻の LDOS を得る。距離は Å、軸の移動量は eV。

        neighbors の各要素は（曲線名、原子番号 Z、半径、軌道、殻内の添字）。
        添字 0 は最近接、-1 は最遠。coordination は Z ごとの期待配位数。
        grid がなければ各 SD の原格子を維持する。XAS の換算係数は掛けない。
        """
        curves = {}

        def add(label, sd, values):
            axis = sd.get_eng() + shift
            if grid is not None:
                values = AnalyzeFdmXas.interpolate(axis, values, grid, bounds=bounds)
                axis = grid
            curves[label] = np.column_stack((axis, values))

        for orbital in orbitals:
            add(f"center_{orbital}", self.center_sd, self.center_sd.get_ldos(l=orbital))
        for orbital, labels in (projections or {}).items():
            components = self.orbital_components(self.center_sd, orbital, labels)
            for label, values in components.items():
                add(label, self.center_sd, values)
        readers = {}
        for label, number, radius, orbital, index in neighbors:
            shell = self.log.select_ldos_shell(self.sites, number, radius)
            if coordination and number in coordination:
                count = sum(site["multiplicity"] for _, site in shell)
                if count != coordination[number]:
                    raise ValueError(f"配位数が異なります Z={number}: {self.prefix}")
            if not shell and not require_neighbors:
                continue
            if not shell:
                raise ValueError(f"近接原子がありません Z={number}: {self.prefix}")
            ia, site = shell[index]
            if ia not in readers:
                readers[ia] = FdmSd(site["path"], format_year=None, ispin=self.inp.get_ispin())
            add(label, readers[ia], readers[ia].get_ldos(l=orbital))
        return curves

    def site_spectra(self, *, orbitals, neighbors=(), projections=None, multiplicity=None,
                     raw_column="<xanes>", per_absorber=False, scale=1.0, name=None,
                     fermi_position=None, green=None):
        """一つの吸収サイトの指定軸、XAS、LDOS と平均用の情報を返す。"""
        if self.inp.get_energygpho():
            raise ValueError(f"相対軸の入力が必要です: {self.inp.path}")
        if green is not None:
            self.check_output(green=green)
        if raw_column is None:
            raise ValueError("A raw XAS column is required for site spectra")
        if multiplicity is None:
            multiplicity = self.multiplicity
        if multiplicity <= 0:
            raise ValueError("Multiplicity must be positive")
        data = self.spectra(
            self.center_sd, fermi_position=fermi_position, raw_column=raw_column, per_absorber=per_absorber, scale=scale,
        )
        edge = self.raw.get_eedge()
        shift, _ = self.energy_shift(fermi_position)
        curves = self.ldos_curves(orbitals, neighbors=neighbors, projections=projections, shift=shift)
        folder = self.inp.path.parent
        vector = self.inp.get_dpos() if self.inp.format_year == 2026 else None
        return SiteSpectra(
            name or folder.name, folder, float(np.linalg.norm(vector)) if vector is not None else 0.0,
            multiplicity, edge, np.column_stack(data.raw), np.column_stack(data.convolved),
            curves, self.center["point_group"],
            self.inp.get_absorber() if "absorber" in self.inp.tags else None,
            data.fermi_position, data.has_efermi, per_absorber, scale,
        )

    def on_grid(self, grid, *, shift, raw_column="<xanes>", scale=1.0, bounds="raise",
                orbitals=(), neighbors=(), coordination=None, named=False):
        """同じ格子で畳み込み後・前の XAS、中心と近接殻の LDOS を指定順に返す。

        吸収原子あたりの換算と scale は XAS のみに適用する。
        named=True では convolved、raw、軌道名をキーとする辞書を返す。
        指定した近接殻がない場合は列のずれを防ぐため停止する。
        """
        raw, conv = AnalyzeFdmXas.xas_curves(
            self.raw, self.conv, raw_column=raw_column, shift=shift,
            per_absorber=True, scale=scale, grid=grid, bounds=bounds,
        )
        rows = {"convolved": conv[1], "raw": raw[1]}
        if orbitals or neighbors:
            curves = self.ldos_curves(
                orbitals, neighbors=neighbors, coordination=coordination, require_neighbors=True,
                shift=shift, grid=grid, bounds=bounds,
            )
            if rows.keys() & curves.keys():
                raise ValueError("LDOS labels conflict with XAS columns")
            rows.update((name, curve[:, 1]) for name, curve in curves.items())
        return rows if named else np.asarray(list(rows.values()))

    def compare_transitions(self, total, *, grid, shift, edge, scale=1.0, bounds="raise",
                            green=None, expected_settings=None, orbitals=(), skip_incomplete_green=False, named=False):
        """同じ構造の有限差分法の双極子計算と四重極を含む計算を照合する。

        total は四重極を含む計算。green は任意の Green 法の双極子計算。
        計算条件・遷移項は補間前に検証し、成分は生の格子で返す。
        比較曲線だけを shift eV 移動して grid 上に補間する。scale は XAS のみ。
        skip_incomplete_green で終了記録のない Green 法だけを比較から外せる。
        """
        self.check_inputs(fdm=self, green=green, quadrupole=total)

        def checked(run, *, green=False, quadrupole=False):
            settings = run.check_output(edge=edge, same_grid=True, green=green, quadrupole=quadrupole)
            if run.inp.get_energygpho():
                raise ValueError(f"相対軸の入力が必要です: {run.inp.path}")
            for key, value in (expected_settings or {}).items():
                if settings[key] != value:
                    raise ValueError(f"{key} が異なります: {run.inp.path}")
            return settings

        reference = checked(self)
        if checked(total, quadrupole=True) != reference:
            raise ValueError(f"四重極以外の条件が異なります: {total.inp.path}")
        terms = AnalyzeFdmXas.transition_terms(total.log, total.raw, dipole=self.raw, scale=scale)
        curves = {"energy": total.raw.get_eng(), "terms": terms, "edge": edge}
        curves["weight"] = self.multiplicity
        if "absorber" in self.inp.tags:
            curves["absorber"] = self.inp.get_absorber()
        runs = {"dipole": self, "total": total}
        if green is not None and not (skip_incomplete_green and not green.log.has_total_time()):
            checked(green, green=True)
            runs["green"] = green
        for label, run in runs.items():
            curves[label] = run.on_grid(grid, shift=shift, scale=scale, bounds=bounds, named=named)
        curves["ldos"] = total.ldos_curves(orbitals, shift=shift, grid=grid, bounds=bounds)
        return curves
