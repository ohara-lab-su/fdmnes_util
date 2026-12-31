#!/usr/bin/env python
# -*- coding: utf-8 -*-
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# SAE original: sae/commands/fdMulti_3.py
# K.NAKADA, kengo.nakada@gmail.com
# FDMNES sd*.txt plot program, multiplot version.
# 2015.08.18 startup
# 2018.08.17 Python2/3 両対応
# Copyright 2015, Kengo NAKADA. MIT license.
"""独立した三つの計算の ``<Filout>.txt`` と ``*_sdN.txt`` を読み、フェルミ準位を揃えて図を保存する。

SAE の例では Pd55_1、Pd55_5、FCC/Pd を比較した。接頭辞は利用者の計算結果に変更できる。各スペクトルは計算ごとのフェルミエネルギーで移動する。
"""

import argparse
from pathlib import Path

from fdmnes_util.fdm_sd import FdmSd
from fdmnes_util.util.dos_plot_workflow import DosPlotWorkflow
from fdmnes_util.fdm_txt import FdmTxt
from fdmnes_util.plot.plot_fdm_dos import PlotFdmDos

__author__ = "Kengo NAKADA"
__maintainer__ = "Kengo NAKADA"
__credits__ = ["Kengo NAKADA"]
__email__ = "kengo.nakada@gmail.com"
__copyright__ = "Copyright 2015, Kengo NAKADA"
__license__ = "MIT"


def main(argv=None):
    """三つの計算結果を読み、フェルミ準位を揃えた LDOS 図を保存する。

    Args:
        argv: コマンド名を除いた引数列。省略時はコマンドライン引数を使う。

    Returns:
        list[pathlib.Path]: EPS・PDF・PNG の保存先パス。
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefixes", nargs="*", help="Three calculation prefixes")
    DosPlotWorkflow.add_sd_year_argument(parser)
    parser.add_argument("--site", type=int, default=0)
    parser.add_argument("--orbital", default="p")
    parser.add_argument("--emin", type=float)
    parser.add_argument("--emax", type=float)
    parser.add_argument("--dmax", type=float, default=5.0)
    parser.add_argument("--output", default="LDOSmulti")
    options = parser.parse_args(argv)

    if not options.prefixes:
        options.prefixes = ("Pd55_1", "Pd55_5", "FCC/Pd")
    if len(options.prefixes) != 3:
        parser.error("Specify three calculation prefixes")

    readers = []
    fermi_energies = []
    labels = []
    for prefix in options.prefixes:
        # The SD and TXT files must belong to the same calculation.
        sd_path = f"{prefix}_sd{options.site}.txt"
        txt_path = f"{prefix}.txt"
        sd_file = FdmSd(sd_path, format_year=options.year)
        reader = sd_file.select_reader()
        spectrum = FdmTxt(txt_path)
        readers.append(reader)
        fermi_energy = spectrum.get_efermi()
        fermi_energies.append(fermi_energy)
        name = Path(prefix).name
        labels.append(f"{name}: {options.orbital}")

    plotter = PlotFdmDos()
    output = Path(options.output)
    paths = []
    for extension in (".eps", ".pdf", ".png"):
        path = output.with_suffix(extension)
        paths.append(path)
    plotter.plot_three_calculations(
        readers,
        fermi_energies,
        labels,
        paths[0],
        orbital=options.orbital,
        emin=options.emin,
        emax=options.emax,
        density_max=options.dmax,
        extra_outputs=paths[1:],
    )
    return paths


if __name__ == "__main__":
    main()
