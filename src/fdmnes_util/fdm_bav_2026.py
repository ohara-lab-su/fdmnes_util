#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
#
# SAE原本: sae/fdmnes/bav_2020.py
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
# 2020.08.11: lmax 関係の 2020対応が場合寄っては機能しなかったのを修正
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
# sys.path.append('../..')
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
"""FDMNES 2026年11月5日版の計算ログ ``*_bav.txt`` を読む。

FdmBav2026 はクラスタ座標や吸収端に加え、SCF のサイクル番号と記録された全エネルギーを取得する。
"""
from typing import List, Optional, Tuple
import re
from functools import cached_property
from pathlib import Path

import numpy as np

from .fdm_structure import ElementTable


class FdmBav2026:
    """FDMNES の出力 `*_bav.txt` を2026年形式で読み、SCF 履歴を取得する。"""
    REVISION = "FDMNES program, Revision 5th of November 2026"

    def __init__(self, filename, *, _lines=None):
        """計算ログを読み込む。

        Args:
            filename: FDMNES 計算ログのパス。
        """
        self.path = Path(filename)
        if _lines is None:
            self.lines = self.path.read_text(errors="replace").splitlines()
        else:
            self.lines = _lines.copy()
        self.revision = ""
        for line in self.lines:
            if re.search(r"FDMNES.*program,", line):
                self.revision = line.strip()
                break

    def get_edge(self):
        """ログにある吸収端のラベルを返す。"""
        for line in reversed(self.lines):
            if "Threshold:" in line:
                return line.partition("Threshold:")[2].strip()
        return ""

    def get_nspin(self):
        """FDMNES が報告したスピン数を返す。"""
        for line in self.lines:
            if "Magnetic calculation" in line and "Non-" not in line:
                return 2
        return 1

    def is_self_consistent(self) -> bool:
        """自己無撞着計算の記録があるかを返す。"""
        return any("Self consistent calculation" in line for line in self.lines)

    def get_max_scf_iterations(self) -> Optional[int]:
        """記録された SCF の反復上限を返す。記録がなければ None。"""
        for line in reversed(self.lines):
            match = re.search(r"Maximum number of iterations?\s*[:=]?\s*(\d+)", line)
            if match:
                return int(match.group(1))
        return None

    def get_n_scf_loop(self) -> int:
        """最後の SCF サイクル番号を返す。"""
        if self._scf_history:
            return self._scf_history[-1][0]
        return 0

    def get_scf_toten(self):
        """記録されている SCF 全エネルギーを順に返す。"""
        energies = []
        for _, energy in self._scf_history:
            if energy is not None:
                energies.append(energy)
        return energies

    def _get_scf_history(self) -> List[Tuple[int, Optional[float]]]:
        """サイクル番号と全エネルギー（eV）の組を返す。未記録の値は None。"""
        return self._scf_history.copy()

    @cached_property
    def _scf_history(self):
        """XANES 計算開始までの各 SCF サイクルを、未記録のエネルギーも含めて保持する。"""
        if not self.is_self_consistent():
            return []

        # この版の実出力では、Fermi energy 行の次に全エネルギーが続く。
        # 初回など、全エネルギーが書かれないサイクルも履歴では保持する。
        cycle_pattern = re.compile(r"\s*Cycle\s+(\d+),\s*Fermi energy\s*=", re.I)
        energy_pattern = re.compile(
            r"\s*Total energy\s*=\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[EeDd][+-]?\d+)?)"
            r"\s+eV,\s*Delta energy\s*="
        )
        history = []
        in_cycle = False
        for line in self.lines:
            if line.lstrip().startswith("Last cycle, XANES calculation"):
                in_cycle = False
                continue
            cycle = cycle_pattern.match(line)
            if cycle:
                history.append((int(cycle.group(1)), None))
                in_cycle = True
                continue
            if in_cycle:
                energy = energy_pattern.match(line)
                if energy:
                    value = float(energy.group(1).upper().replace("D", "E"))
                    history[-1] = (history[-1][0], value)
        return history

    def get_position(self):
        """ログのクラスタ節から原子の直交座標を返す。"""
        return self._cluster[1].copy()

    def get_atoms_index_j(self):
        """ログに記録された原子順で元素記号を返す。"""
        return self._cluster[0].copy()

    def get_natom(self):
        """クラスタ節の原子数を返す。"""
        return len(self._cluster[0])

    def get_e_edge(self):
        """記録があれば吸収端のエネルギーを返す。"""
        for line in reversed(self.lines):
            if not line.lstrip().startswith("E_edge"):
                continue
            parts = line.split()
            if len(parts) < 3:
                return None
            try:
                return float(parts[2])
            except ValueError:
                return None
        return None

    def get_ngroup(self):
        """記録があれば原子グループ数を返す。"""
        for line in reversed(self.lines):
            if re.match(r"^\s*ngroup\s*=", line):
                match = re.search(r"ngroup\s*=\s*(\d+)", line)
                if match is not None:
                    return int(match.group(1))
        return None

    def get_t(self):
        """結晶基底の 3×3 変換行列を返す。"""
        lines = self.lines
        # absorber を原点とした時の基本並進ベクトル
        r2_reg = re.compile(".*Transformation Crystal Bases.*Bases R2.*")
        for i in range(len(lines) - 1, -1, -1):
            if r2_reg.match(lines[i]):
                break
        else:
            return None

        t1_x = float(lines[i + 1].split()[0])
        t1_y = float(lines[i + 1].split()[1])
        t1_z = float(lines[i + 1].split()[2])
        t2_x = float(lines[i + 2].split()[0])
        t2_y = float(lines[i + 2].split()[1])
        t2_z = float(lines[i + 2].split()[2])
        t3_x = float(lines[i + 3].split()[0])
        t3_y = float(lines[i + 3].split()[1])
        t3_z = float(lines[i + 3].split()[2])
        t = np.zeros((3, 3))
        t[0, 0] = t1_x
        t[1, 0] = t1_y
        t[2, 0] = t1_z
        t[0, 1] = t2_x
        t[1, 1] = t2_y
        t[2, 1] = t2_z
        t[0, 2] = t3_x
        t[1, 2] = t3_y
        t[2, 2] = t3_z
        return t

    @cached_property
    def _cluster(self):
        """最後のクラスタ座標表から元素記号と直交座標を読み、再利用する。"""
        lines = self.lines
        # SAE は座標表を読むたびに上書きするため、最後の表を使う。
        for index in range(len(lines) - 1, -1, -1):
            if "Cluster: atom positions in order" in lines[index]:
                break
        else:
            raise ValueError("Cluster: atom positions section is missing")

        # positon (絶対座標系)
        # SAE は見出しと列名に続く行から、次の空行までを座標表として読む。
        position = []
        atoms_index_j = []
        for line in lines[index + 2 :]:
            columns = line.split()
            if not columns:
                break
            if len(columns) < 4:
                raise ValueError(f"Incomplete atom position: {line}")
            zz = int(columns[0])
            atoms_index_j.append(ElementTable.get_atomic_symbol0(zz))
            px = float(columns[1].replace("D", "E"))
            py = float(columns[2].replace("D", "E"))
            pz = float(columns[3].replace("D", "E"))
            position.append([px, py, pz])
        if not atoms_index_j:
            raise ValueError("No atom positions in log cluster")
        return atoms_index_j, np.array(position)

    def get_lmax(self):
        """原子リストの最大軌道角運動量を返す。"""
        for begin in range(len(self.lines) - 1, -1, -1):
            if self.lines[begin].lstrip().startswith("Excited atom,"):
                break
        else:
            return None
        levels = []
        for line in self.lines[begin + 2 :]:
            if line.lstrip().startswith("Excited atom total energy"):
                break
            parts = line.split()
            if len(parts) < 4:
                continue
            try:
                levels.append(int(parts[1]))
            except ValueError:
                continue
        if levels:
            return max(levels)
        return None

    def _get_ldos_sites_atoms(self):
        """同一の Atom_selec 節で対称化原子の座標と等価原子表を照合する。"""
        atoms = {}
        counts = {}
        found = False
        table = None
        for line in self.lines:
            if line.lstrip().startswith("---- Atom_selec "):
                if found:
                    raise ValueError(f"Multiple Atom_selec sections: {self.path}")
                found = True
                table = "section"
                continue
            if table is None:
                continue
            if line.lstrip().startswith("---- "):
                table = None
                continue
            fields = line.split()
            if not fields:
                table = "section"
                continue
            if fields[:6] == ["ia", "Z", "it", "igr", "ipr", "iap"]:
                table = "positions"
            elif fields[:3] == ["Atom", "ia_eq", "is_eq"]:
                table = "equivalents"
            elif table == "positions":
                ia = int(fields[0])
                if ia in atoms or len(fields) < 11:
                    raise ValueError(f"Invalid Atom_selec row: {line}")
                position = (float(fields[6]), float(fields[7]), float(fields[8]))
                atoms[ia] = {
                    "atomic_number": int(fields[1]),
                    "igr": int(fields[3]),
                    "position": position,
                    "distance": float(np.linalg.norm(position)),
                    "point_group": fields[10],
                }
            elif table == "equivalents":
                ia = int(fields[0])
                if ia in counts or len(fields) < 3 or len(fields) % 2 == 0:
                    raise ValueError(f"Invalid equivalent atoms: {line}")
                # 各等価原子に ia_eq と is_eq の一組が対応する。
                pairs = np.asarray(fields[1:], dtype=int).reshape(-1, 2)
                counts[ia] = len(pairs)
        if not atoms or atoms.keys() != counts.keys():
            raise ValueError(f"Incomplete Atom_selec tables: {self.path}")
        for ia, atom in atoms.items():
            atom["multiplicity"] = counts[ia]
        return atoms

    def _get_ldos_sites(self):
        """SD 出力行に記録された ia と Z を使い、出力のある原子だけを返す。"""
        atoms = self._get_ldos_sites_atoms()
        pattern = re.compile(
            r"Z\s*=\s*(\d+),\s*ia\s*=\s*(\d+),\s*ipr\s*=\s*\d+:\s+"
            r"(\S+_sd\d+)(?:\.txt)?\s*$",
        )
        sites = {}
        paths = set()
        for line in self.lines:
            match = pattern.search(line)
            if not match:
                continue
            ia = int(match[2])
            if ia not in atoms or atoms[ia]["atomic_number"] != int(match[1]):
                raise ValueError(f"Inconsistent LDOS atom: {line.strip()}")
            # 吸収原子の ia と SD の連番は一致するとは限らない。
            path = self.path.parent / f"{Path(match[3]).name}.txt"
            if ia in sites or path in paths:
                raise ValueError(f"Duplicate LDOS mapping: {line.strip()}")
            paths.add(path)
            sites[ia] = dict(atoms[ia], path=path)
        if not sites:
            raise ValueError(f"No LDOS output records: {self.path}")
        return sites

    @cached_property
    def _quadrupole(self):
        for line in self.lines:
            if "Quadrupole component" in line:
                return True
        return False

    @cached_property
    def _xas_conditions(self):
        """実行された解法、遷移項と二つの E_cut をそれぞれの出力行から読む。"""
        text = "\n".join(self.lines)
        green = "Multiple scattering calculation (Green)" in text
        fdm = "Finite difference method calculation" in text
        if green == fdm:
            raise ValueError(f"計算法を一つに特定できません: {self.path}")
        number = r"([+-]?[\d.]+(?:[Ee][+-]?\d+)?)"
        levels = re.search(
            rf"E_cut\s*=\s*{number} eV,\s*E_Fermi\s*=\s*{number}", text,
        )
        width = re.search(
            rf"Gamma_hole\s*=\s*{number},\s*E_cut\s*=\s*{number},\s*Shift\s*=\s*{number}",
            text,
        )
        if levels is None or width is None:
            raise ValueError(f"準位または畳み込み条件がありません: {self.path}")
        return {
            "green": green,
            "dipole": "Dipole component" in text,
            "quadrupole": self._quadrupole,
            "cut": float(levels[1]),
            "fermi": float(levels[2]),
            "gamma_hole": float(width[1]),
            "convolution_cut": float(width[2]),
            "shift": float(width[3]),
        }

    def _get_xas_components(self):
        """エネルギーごとに繰り返される偏光表を列名と遷移項でまとめる。"""
        columns = None
        energy = []
        values = {"total": []}
        if self._quadrupole:
            for tag in ("E1E1", "E1E2", "E2E2"):
                values[tag] = []
        for index, line in enumerate(self.lines):
            if "<xanes>" not in line or not line.lstrip().startswith("Energy "):
                continue
            labels = line.split()[1:]
            if columns is None:
                if len(labels) != len(set(labels)):
                    raise ValueError(f"重複した偏光列があります: {self.path}")
                columns = labels
            elif labels != columns:
                raise ValueError(f"偏光列が途中で変わりました: {self.path}")
            for offset, (tag, rows) in enumerate(values.items(), start=1):
                if index + offset >= len(self.lines):
                    raise ValueError(f"{tag} の行がありません: {self.path}")
                fields = self.lines[index + offset].split()
                if len(fields) != len(columns) + 1:
                    raise ValueError(f"{tag} の列数が一致しません: {self.path}")
                if tag == "total":
                    energy.append(float(fields[0]))
                elif fields[0] != tag:
                    raise ValueError(f"{tag} の行がありません: {self.path}")
                rows.append(fields[1:])
        if not energy:
            raise ValueError(f"偏光別の XANES がありません: {self.path}")
        result = {}
        for tag, rows in values.items():
            matrix = np.asarray(rows, dtype=float)
            if not np.isfinite(matrix).all():
                raise ValueError(f"{tag} の強度が有限値ではありません: {self.path}")
            result[tag] = dict(zip(columns, matrix.T))
        return np.asarray(energy), result
