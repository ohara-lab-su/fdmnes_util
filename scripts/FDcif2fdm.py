#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# SAE source: sae/commands/FDcif2fdm.py.
# ---- Original SAE header (verbatim, comment text) ----
# VASP to FDMNES crystal 情報
#
# using ASE version
#
# (注意)
#  1) ASE のルーチン(cellconst) を使っている
#  2) ASE のmodule を呼び出している
#
# 2018.08.17
#  Python2/3 両対応
#
# 2015.05.18 startup
# ---- End of original SAE header ----
# Original author: Kengo NAKADA; Copyright 2015, MIT.
"""``*.cif`` を読み、FDMNES の Crystal または Molecule 節を ``*.fdmnes`` などへ書き出す。

SAE 原版は CIF 読み込み後に bug version と表示して終了した。この例では公開クラスを使って構造節まで生成する。
"""

import argparse
from pathlib import Path

from fdmnes_util.cif import Cif
from fdmnes_util.fdm_structure import FdmStructure


def main() -> None:
    """CIF ファイルを読み、FDMNES 構造節として保存する。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("-i", "--ipput", dest="input_option", type=Path)
    parser.add_argument("-m", "--mol", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    input_path = Path("POSCAR.cif")
    if args.input is not None:
        input_path = args.input
    if args.input_option is not None:
        input_path = args.input_option

    structure = Cif(input_path)
    converter = FdmStructure(structure)
    output_path = converter.write_converted(
        input_path,
        args.output,
        cartesian=args.mol,
    )
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
