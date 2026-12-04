#!/usr/bin/env python3
"""保存済みのルチル TiO₂ の入力で FDMNES を実行する。"""

from pathlib import Path

from fdmnes_util.fdm_run import FdmRun


def main() -> None:
    """このスクリプトと同じディレクトリで計算を実行する。"""
    directory = Path(__file__).resolve().parent

    # make_input.py で作成した計算入力。別の入力を使う場合はここを変更する。
    input_file = "rutile_TiO2_TiK_R7A.inp"

    # PATH 上の FDMNES を使う。実行ファイルを指定する場合はパスに変更する。
    executable = "fdmnes"

    runner = FdmRun(executable)

    # fdmfile.txt に入力1件を登録し、このディレクトリで FDMNES を実行する。
    runner.run(input_file, directory=directory)


if __name__ == "__main__":
    main()
