#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# SAE source: sae/commands/FDplot_XASs.py
# fmt: off
# ---- SAE original header ----
# Copyright Kengo NAKADA; SAE class library.
################################################################################
# K.NAKADA, kengo.nakada@gmail.com
#
# FDMNES
#   *_{1,2,3,,,}_conv.txt plot program
#
#  allsite で出力した XAS の結果(_conv.txt) をまとめてプロット
#
#
################################################################################
#
# 2018.08.17
#  Python2/3 両対応
#
# 2015.07.01 fdXAS startup
#
################################################################################
################################################################################
# ---- End of SAE original header ----
"""``*.inp`` を基に複数サイトの ``*_conv.txt`` と生 XAS ``<Filout>_N.txt`` を読み、必要に応じて ``*.nor`` を重ねて図を保存する。"""
# fmt: on

import argparse
from pathlib import Path

from fdmnes_util.analyze_fdm_average import AnalyzeFdmAverage
from fdmnes_util.analyze_fdm_xas import AnalyzeFdmXas
from fdmnes_util.plot.plot_fdm_xas import PlotFdmXas
from fdmnes_util.athena_nor import AthenaNor
from fdmnes_util.fdm_inp import FdmInp
from fdmnes_util.fdm_txt import FdmTxt
from fdmnes_util.fdmfile import Fdmfile

__author__ = "Kengo NAKADA"
__maintainer__ = "Kengo NAKADA"
__credits__ = ["Kengo NAKADA"]
__email__ = "kengo.nakada@gmail.com"
__copyright__ = "Copyright 2015, Kengo NAKADA"
__license__ = "MIT"


def main(argv=None):
    """複数サイトの XAS 描画を実行する。

    Args:
        argv: コマンド名を除いた引数列。省略時はコマンドライン引数を使う。

    Returns:
        pathlib.Path: 保存したファイルのパス。
    """
    parser = argparse.ArgumentParser(
        description="Plot FDMNES all-site convolved XAS spectra"
    )
    parser.add_argument("-i", "--input")
    parser.add_argument(
        "-a",
        "--average",
        nargs="+",
        type=int,
        required=True,
        metavar="SITE",
    )
    parser.add_argument("--emin", type=float)
    parser.add_argument("--emax", type=float)
    parser.add_argument("--ymax", type=float)
    parser.add_argument("-f", "--fermi", action="store_true")
    # In the original FDplot_XASs.py, -o means 'observed'. It is a switch,
    # not the output filename. Keep that meaning.
    parser.add_argument("-o", "--obs", action="store_true")
    parser.add_argument("--output")
    options = parser.parse_args(argv)

    input_path = Fdmfile.select_input(options.input)
    input_file = FdmInp(input_path)
    filout = input_file.get_filout()
    if not filout:
        parser.error("The input file does not contain the Filout keyword")

    base = input_path.parent / filout
    first_site = options.average[0]
    raw_xas_path = Path(f"{base}_{first_site}.txt")
    raw_xas = FdmTxt(raw_xas_path)

    spectra = AnalyzeFdmXas.site_spectra(
        base,
        options.average,
        input_is_photon=input_file.get_energygpho(),
        fermi=options.fermi,
    )

    observed = None
    if options.obs:
        observed = []
        for site in options.average:
            # Athena measurements follow the file name used in SAE.
            observed_path = Path(f"{base}_{site}_obs.txt.nor")
            reader = AthenaNor(observed_path)
            energy = reader.get_eng()
            intensity = reader.get_nor()
            observed.append((energy, intensity, f"obs. {site}"))

    analyzer = AnalyzeFdmAverage()
    _, fermi_position = analyzer.energy_reference(input_file, raw_xas)
    if options.fermi:
        fermi_position = 0.0

    plotter = PlotFdmXas()
    output = options.output
    if not output:
        output = "XAS.pdf"
    return plotter.plot_sites(
        spectra,
        output,
        observed=observed,
        xmin=options.emin,
        xmax=options.emax,
        ymax=options.ymax,
        fermi=options.fermi,
        fermi_position=fermi_position,
        extra_formats=options.output is None,
    )


if __name__ == "__main__":
    main()
