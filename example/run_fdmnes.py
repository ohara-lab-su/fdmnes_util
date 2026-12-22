#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""ルチル TiO₂ の計算入力を用意して FDMNES を実行する。"""

from pathlib import Path

from fdmnes_util.fdm_run import FdmRun
from make_input import make_input


def main() -> None:
    """入力を作り直し、このスクリプトと同じディレクトリで実行する。"""
    directory = Path(__file__).resolve().parent

    # make_input.py の現在の設定で入力を作り直し、そのファイルを使う。
    input_file = make_input()

    # 保存済みの入力を使う場合は上の行をコメントアウトし、次の行を有効にする。
    # input_file = directory / "rutile_TiO2_TiK_R6A.inp"

    # PATH 上の FDMNES を使う。実行ファイルを指定する場合はパスに変更する。
    executable = "fdmnes"

    runner = FdmRun(executable)

    # fdmfile.txt に入力1件を登録し、このディレクトリで FDMNES を実行する。
    print(f"Input: {input_file}", flush=True)
    runner.run(input_file, directory=directory)


if __name__ == "__main__":
    main()
