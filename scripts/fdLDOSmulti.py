#!/usr/bin/env python
# -*- coding: utf-8 -*-
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# SAE original: sae/commands/fdLDOSmulti.py
# K.NAKADA, kengo.nakada@gmail.com
# FDMNES sd*.txt plot program, multiplot version.
# 2015.08.18 startup
# 2018.08.17 Python2/3 両対応
# Copyright 2015, Kengo NAKADA. MIT license.
"""生 XAS ``<Filout>.txt`` と3サイトの ``*_sdN.txt`` を読み、LDOS を並べた図を保存する。

SAE 原版の三段 p-LDOS を再現する。入力の接頭辞と出力名をサンプルで変更できる。
"""

import argparse
from pathlib import Path

from fdmnes_util.fdm_bav import FdmBav
from fdmnes_util.fdm_structure import ElementTable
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
    """3サイトのファイルを読み、複数パネルの LDOS 図を保存する。

    Args:
        argv: コマンド名を除いた引数列。省略時はコマンドライン引数を使う。

    Returns:
        pathlib.Path: 保存したファイルのパス。
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="BaTiO3_R3m")
    DosPlotWorkflow.add_sd_year_argument(parser)
    parser.add_argument("--emin", type=float)
    parser.add_argument("--emax", type=float)
    parser.add_argument("--output")
    parser.add_argument(
        "--all-formats",
        action="store_true",
        help="Save EPS, PDF, and PNG, as in the SAE original.",
    )
    parser.add_argument("--orbital", default="p")
    options = parser.parse_args(argv)

    # The original script compares sd0, sd1, and sd2 from one calculation.
    prefix = Path(options.input)
    spectrum = FdmTxt(f"{prefix}.txt")
    labels = []

    # SAE の従来の3出力がない場合、SD 番号の連続性を仮定しない。
    paths = []
    for index in range(3):
        path = Path(f"{prefix}_sd{index}.txt")
        if not path.is_file():
            break
        paths.append(path)
    if len(paths) == 3:
        atoms = ("Ba", "Ba", "Ti")
        for index in range(3):
            if prefix.name == "BaTiO3_R3m":
                labels.append(f"sd{index}, {atoms[index]}-{options.orbital}")
            else:
                labels.append(f"sd{index}, {options.orbital}")
    else:
        log = FdmBav(f"{prefix}_bav.txt")
        sites = log.get_ldos_sites(check_files=True)
        if len(sites) < 3:
            parser.error("Three distinct LDOS sites are required")
        paths = []
        for ia in sorted(sites)[:3]:
            site = sites[ia]
            paths.append(site["path"])
            symbol = ElementTable.get_atomic_symbol0(site["atomic_number"])
            labels.append(f"ia={ia}, {symbol}-{options.orbital}")

    readers = DosPlotWorkflow.read_sd_files(paths, format_year=options.year)

    plotter = PlotFdmDos()
    output = options.output
    save = plotter.plot_multiple_sites
    if options.all_formats or output is None:
        # The suffix is replaced by each requested image format.
        save = plotter.save_multiple_formats
        if not output:
            output = "LDOSmulti.pdf"

    return save(
        readers,
        labels,
        output,
        edge_energy=spectrum.get_eedge(),
        fermi_energy=spectrum.get_efermi(),
        orbital=options.orbital,
        emin=options.emin,
        emax=options.emax,
    )


if __name__ == "__main__":
    main()
