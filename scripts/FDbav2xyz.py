#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# SAE source: sae/commands/FDbav2xyz.py
# fmt: off
# ---- SAE original header ----
# Copyright Kengo NAKADA; SAE class library.
################################################################################
#
# *_bav.txt to xyz format
#
#
################################################################################
#
# 2018.08.21
#  Python2/3 両対応
#
# 2015.06.24 startup
#
################################################################################
################################################################################
# ---- End of SAE original header ----
"""``*_bav.txt`` のクラスタ座標を読み、``*.xyz`` へ保存するか標準出力に表示する。

FdmBav でログの形式を判定し、Xyz で元素記号と直交座標を書き出す。
"""
# fmt: on

import argparse
from pathlib import Path

from fdmnes_util.fdm_bav import FdmBav
from fdmnes_util.xyz import Xyz


def main(argv=None):
    """計算ログを読み、XYZ を保存または標準出力に書く。

    Args:
        argv: コマンド名を除いた引数列。省略時はコマンドライン引数を使う。
    """
    parser = argparse.ArgumentParser(description="Convert FDMNES log to XYZ")
    parser.add_argument("name", nargs="?", help="Output prefix or *_bav.txt file")
    parser.add_argument("-i", "--input", help="Output prefix or *_bav.txt file")
    parser.add_argument("-s", "--std", action="store_true")
    options = parser.parse_args(argv)

    name = options.name
    if not name:
        name = options.input
    if name:
        log_path = Path(name)
        if log_path.suffix != ".txt":
            log_path = Path(f"{name}_bav.txt")
    else:
        log_path = Path("Cu_bav.txt")
        if not log_path.is_file():
            candidates = []
            for path in Path.cwd().glob("*_bav.txt"):
                if path.is_file():
                    candidates.append(path)
            candidates.sort()
            if len(candidates) != 1:
                parser.error("Specify --input when there is no unique BAV file")
            log_path = candidates[0]

    # The log reader handles year-specific output formats.
    log = FdmBav(log_path).select_reader()
    symbols = log.get_atoms_index_j()
    coordinates = log.get_position()

    if options.std:
        print(Xyz.render(symbols, coordinates), end="")
    else:
        output_name = f"{str(log_path).removesuffix('_bav.txt')}.xyz"
        output_path = Xyz.write(symbols, coordinates, output_name)
        print(output_path)


if __name__ == "__main__":
    main()
