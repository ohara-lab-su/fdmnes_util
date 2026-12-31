#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
#
# SAE原本: sae/fdmnes/bav.py
# 以下はSAE原本の冒頭コメントを原文のまま保存したものです。
# 原本に記された旧仕様・旧クラス名は現在のAPI仕様を意味しません。
# ---- SAE original header (verbatim) ----
# -*- coding: utf-8 -*-
###############################################################################
# K.NAKADA, kengo.nakada@gmail.com
#
# FDMNES
# *_bav.txt ファイル
#
###############################################################################
#
# 2020.08.11: バージョン切り替えのバグフィックス
#
# 2020.07.17
#  2016.08.01 以降に sd? のナンバリングルールが変わったのでそれに対する対応
#  - バージョンチェック(ReadFdmBav.py) のための改修
#  - バージョン切り替えのために ReadFdmBav2016()
#  - バージョン切り替えのために ReadFdmBav2020() 切り替え
#
# 2018.08.15
#  Python2/3 両対応
#
# 2015.09.11
#  scf ループ関係の情報吸い出しを追加
#
# 2015.06.25
#  R2 bases に対応した cluster: atom positions 吸い出しに対応
#
# 2015.06.23 startup
#
###############################################################################
# トップディレクトリ関係のエラーは ImportError ではキャッチ出来ない
###############################################################################
# import gzip
# import StructureAnalysisEnvironment as SAE
# import SpaceGroupEnvironment as SGE
###############################################################################
#   name = 'POSCAR.txt'
###############################################################################
#   for i in range(natom):
#       print "%s %10.6f %10.6f %10.6f" \
#         % (atoms_index_j[i], position[i, 0], position[i, 1], position[i, 2])
#       print position[i][0],position[i][1],position[i][2]
# Copyright Kengo NAKADA; SAE class library.
# ---- End of SAE original header ----
"""FDMNES の計算ログ ``*_bav.txt`` を読み、改訂行に対応するリーダーを選ぶ。

FdmBav は既存形式と確認済みの2026年11月5日版を振り分ける。クラスタ座標や SCF の取得処理は選択した年別リーダーに委譲する。
"""

import re
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, List, Optional, Tuple, Union

from .util.result_file_operations import ResultFileOperations

if TYPE_CHECKING:
    from .fdm_bav_2016 import FdmBav2016
    from .fdm_bav_2020 import FdmBav2020
    from .fdm_bav_2026 import FdmBav2026


class FdmBav:
    """FDMNES の計算ログ `*_bav.txt` の改訂行から年別リーダーを選ぶ。"""

    def __init__(self, filename):
        """計算ログの改訂行を読み込む。

        Args:
            filename: FDMNES 計算ログのパス。

        Raises:
            ValueError: 改訂行またはその年を特定できない場合。
        """
        self.path = Path(filename)
        self.lines = self.path.read_text(errors="replace").splitlines()
        self.revision = None
        for line in self.lines:
            if re.search(r"FDMNES.*program,", line):
                self.revision = line.strip()
                break
        if self.revision is None:
            raise ValueError("Missing FDMNES revision line")
        years = re.findall(r"\b(?:19|20)\d{2}\b", self.revision)
        if years:
            self.year = int(years[-1])
        elif self.revision == "FDMNES II program, Revision 1st of September 20":
            # 2016年9月1日版の main.f90 は50文字固定長で、年の末尾を切り落とす。
            self.year = 2016
        else:
            raise ValueError(f"Unknown FDMNES version: {self.revision}")

    def select_reader(self) -> Union["FdmBav2016", "FdmBav2020", "FdmBav2026"]:
        """改訂年と改訂行に対応するリーダーを返す。

        Returns:
            FdmBav2016 | FdmBav2020 | FdmBav2026: 改訂行に対応するリーダー。

        Raises:
            ValueError: 2022年以降の未検証の改訂版の場合。
        """
        if self.year >= 2022:
            from .fdm_bav_2026 import FdmBav2026

            if self.revision == FdmBav2026.REVISION:
                return FdmBav2026(self.path, _lines=self.lines)
            raise ValueError(f"Unverified BAV layout for revision {self.year}")

        # SAE と同様、版の判定に使った本文を選択先に渡す。
        if self.year <= 2016:
            from .fdm_bav_2016 import FdmBav2016

            return FdmBav2016(self.path, _lines=self.lines)
        from .fdm_bav_2020 import FdmBav2020

        return FdmBav2020(self.path, _lines=self.lines)

    @cached_property
    def _reader(self) -> Union["FdmBav2016", "FdmBav2020", "FdmBav2026"]:
        """直接呼び出された取得メソッドが共有する年別リーダーを返す。"""
        return self.select_reader()

    def get_edge(self):
        """ログに記録された吸収端のラベルを返す。"""
        return self._reader.get_edge()

    def get_nspin(self):
        """スピン数を返す。"""
        return self._reader.get_nspin()

    def is_self_consistent(self) -> bool:
        """自己無撞着計算の記録があるか返す。"""
        return self._reader.is_self_consistent()

    def get_max_scf_iterations(self) -> Optional[int]:
        """SCF の反復上限を返す。"""
        return self._reader.get_max_scf_iterations()

    def get_n_scf_loop(self) -> int:
        """最後の SCF サイクル番号を返す。"""
        return self._reader.get_n_scf_loop()

    def get_scf_toten(self):
        """記録された SCF 全エネルギーを返す。"""
        return self._reader.get_scf_toten()

    def get_scf_history(self) -> List[Tuple[int, Optional[float]]]:
        """対応する版の SCF サイクル番号と全エネルギー（eV）を返す。"""
        read_history = getattr(self._reader, "_get_scf_history", None)
        if read_history is None:
            return []
        return read_history()

    def get_position(self):
        """クラスタの直交座標を返す。"""
        return self._reader.get_position()

    def get_atoms_index_j(self):
        """クラスタの原子順に元素記号を返す。"""
        return self._reader.get_atoms_index_j()

    def get_natom(self):
        """クラスタの原子数を返す。"""
        return self._reader.get_natom()

    def get_e_edge(self):
        """吸収端エネルギーを返す。"""
        return self._reader.get_e_edge()

    def get_ngroup(self):
        """原子グループ数を返す。"""
        return self._reader.get_ngroup()

    def get_t(self):
        """結晶基底の変換行列を返す。"""
        return self._reader.get_t()

    def get_lmax(self):
        """原子リストにある軌道角運動量の最大値を返す。"""
        return self._reader.get_lmax()

    def has_total_time(self) -> bool:
        """ログ末尾に Total time の記録があるかを返す。各出力の有無は別に確認する。"""
        remaining = 4096
        for line in reversed(self.lines):
            remaining -= len(line) + 1
            if remaining < 0:
                break
            if re.match(r"\s*Total time\s*=", line, re.I):
                return True
        return False

    def get_xas_conditions(self):
        """BAV で実際に使われた解法・遷移項とエネルギー条件を返す。

        Returns:
            dict: green、dipole、quadrupole の真偽値と、cut、fermi、
                gamma_hole、convolution_cut、shift（いずれも eV）。
                fermi は計算内部の値で、光子エネルギー軸の原点とは区別する。
        """
        conditions = getattr(self._reader, "_xas_conditions", None)
        if conditions is None:
            raise NotImplementedError(f"Unsupported XAS conditions: {self.revision}")
        return conditions.copy()

    def get_xas_components(self):
        """畳み込み前の偏光別 XANES と遷移項を BAV の出力単位で返す。

        Returns:
            tuple: エネルギー配列と、項名、偏光列名の順で強度配列を引く辞書。
                total は全吸収、四重極を含む出力には E1E1、E1E2、E2E2 も入る。
                等方平均の列名は <xanes>。
        """
        read = getattr(self._reader, "_get_xas_components", None)
        if read is None:
            raise NotImplementedError(f"Unsupported XAS components: {self.revision}")
        return read()

    @staticmethod
    def select_ldos_shell(sites, atomic_number, radius):
        """get_ldos_sites の結果から、中心を除く指定元素を距離、原子番号 ia の順に返す。

        Args:
            sites: BAV の原子と SD 出力の対応表。
            atomic_number: 対象元素の原子番号 Z。
            radius: 吸収原子からの距離の上限（Å）。

        Returns:
            list: (ia, 原子の情報) の並び。等価な原子は個別に展開しない。
        """
        shell = []
        for ia, site in sites.items():
            if site["atomic_number"] == atomic_number and 0 < site["distance"] <= radius:
                shell.append((ia, site))
        shell.sort(key=lambda pair: (pair[1]["distance"], pair[0]))
        return shell

    def get_ldos_sites(self, *, check_files=False, require_complete=False):
        """対称化クラスタの原子番号 ia をキーに LDOS 出力の情報を返す。

        Args:
            require_complete: True なら計算終了の Total time を必須とする。
            check_files: 同じ出力接頭辞の SD ファイルをログと照合し、欠落・余分・空を検出する。

        Returns:
            dict: 値は atomic_number、igr（元構造の原子番号）、position（Å）、
                distance（原点からの距離、Å）、point_group、multiplicity、
                path（SD ファイルの Path）を持つ辞書。

        Raises:
            NotImplementedError: 原子対応表の書式を確認していない版の場合。
            ValueError: ログの対応が不明、または余分なファイルや空ファイルがある場合。
            FileNotFoundError: 確認対象のファイルが存在しない場合。
        """
        if require_complete and not self.has_total_time():
            raise ValueError(f"Total time がありません: {self.path}")
        reader = self._reader
        read_sites = getattr(reader, "_get_ldos_sites", None)
        if read_sites is None:
            raise NotImplementedError(f"Unsupported Atom_selec layout: {self.revision}")
        sites = read_sites()
        if check_files:
            self._get_ldos_sites_check_files(sites)
        return sites

    def get_center_ldos_path(self, *, require_complete=False, ia=None):
        """SD 一式を照合し、原点の原子に対応するファイルを返す。

        ia を指定した場合はその原子が中心か確認し、異なれば None を返す。
        未指定なら中心が一意に決まらない場合に ValueError を送出する。
        """
        sites = self.get_ldos_sites(
            check_files=True,
            require_complete=require_complete,
        )
        center = self.select_ldos_center(sites, ia=ia)
        return center["path"] if center is not None else None

    @staticmethod
    def select_ldos_center(sites, *, ia=None):
        """読取済みの対称化クラスタで中心を選ぶ。ia は元構造の Absorber と区別する。"""
        if ia is not None:
            if ia not in sites or sites[ia]["distance"] != 0:
                return None
            return sites[ia]
        centers = [site for site in sites.values() if site["distance"] == 0]
        if len(centers) != 1:
            raise ValueError("BAV から中心原子を一意に特定できません。")
        return centers[0]

    def _get_ldos_sites_check_files(self, sites):
        """件数が同じでも名前の入れ違いがあれば両方の差分を示す。"""
        expected = set()
        for site in sites.values():
            expected.add(site["path"])

        # 別名で保存したログでは、記録された SD 名から出力接頭辞を得る。
        stem = self.path.name.removesuffix("_bav.txt")
        if stem == self.path.name:
            stem = min(expected).name.rsplit("_sd", 1)[0]
        outputs = ResultFileOperations(self.path.parent / stem)
        actual = set(outputs.sd_outputs())
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing or extra:
            detail = (
                f"{self.path}: expected {len(expected)} SD files, found {len(actual)}"
                f", missing={missing}, extra={extra}"
            )
            if missing:
                raise FileNotFoundError(detail)
            raise ValueError(detail)
        for path in expected:
            if not path.is_file() or not path.stat().st_size:
                raise ValueError(f"Empty LDOS file: {path}")
