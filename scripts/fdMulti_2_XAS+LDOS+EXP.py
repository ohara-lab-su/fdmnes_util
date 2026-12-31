#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# SAE source: sae/commands/fdMulti_2_XAS+LDOS+EXP.py
# ---- Original SAE header (verbatim, including original shebang) ----
# #!/usr/bin/env python
# # Copyright Kengo NAKADA; SAE class library.
# #   print "NAME",name
# from __future__ import print_function
# from sae.athena.nor import ReadAthenaNor
# from sae.fdmnes.conv import ReadFdmConv
# from sae.fdmnes.sd import ReadFdmSd
# from sae.fdmnes.txt import ReadFdmTxt
#
# #!/usr/bin/env python
# # -*- coding: utf-8 -*-
# ################################################################################
# # K.NAKADA, kengo.nakada@gmail.com
# #
# # FDMNES
# # *_conv.txt plot program
# #
# # Athena のデーターと一緒に比較する
# #
# ################################################################################
# #
# # 2015.06.30
# #  == None --> is None
# #
# # 2015.05.21 startup
# #
# ################################################################################
# ################################################################################
# __author__ = "Kengo NAKADA"
# __maintainer__ = "Kengo NAKADA"
# __credits__ = ["Kengo NAKADA"]
# __email__ = "kengo.nakada@gmail.com"
# __copyright__ = "Copyright 2015, Kengo NAKADA"
# __license__ = "MIT"
# ---- End of original SAE header ----
"""``<Filout>.txt``、``*_conv.txt``、``*_sdN.txt``、``*.nor`` を読み、計算・実験 XAS と p-LDOS の二段図を保存する。

Cu 専用だった SAE の例を一般化した。実測強度係数 1/39、縦軸移動量 0.015、計算光子エネルギーの移動量 4.5 eV を指定で変更できる。
"""

import argparse
from pathlib import Path

from fdmnes_util.analyze_fdm_xas import AnalyzeFdmXas
from fdmnes_util.athena_nor import AthenaNor
from fdmnes_util.fdm_conv import FdmConv
from fdmnes_util.fdm_sd import FdmSd
from fdmnes_util.util.dos_plot_workflow import DosPlotWorkflow
from fdmnes_util.fdm_txt import FdmTxt
from fdmnes_util.plot.plot_fdm_xas_ldos import PlotFdmXasLdos


def main() -> None:
    """四つの入力を読み、XAS と LDOS の比較図を保存する。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conv", type=Path, default=Path("Cu_conv.txt"))
    parser.add_argument("--txt", type=Path, default=Path("Cu.txt"))
    parser.add_argument("--sd", type=Path, default=Path("Cu_sd0.txt"))
    parser.add_argument(
        "--experiment",
        type=Path,
        default=Path("Cu_K_Cu_foil_Si311_50ms_140625.txt.nor"),
    )
    DosPlotWorkflow.add_sd_year_argument(parser)
    parser.add_argument("--energy-offset", type=float, default=4.5)
    parser.add_argument("--experiment-scale", type=float, default=39.0)
    parser.add_argument("--experiment-offset", type=float, default=0.015)
    parser.add_argument("--xmin", type=float, default=8968.0)
    parser.add_argument("--xmax", type=float, default=9015.0)
    parser.add_argument("--output", type=Path, default=Path("XAS.pdf"))
    args = parser.parse_args()

    if args.experiment_scale == 0:
        parser.error("--experiment-scale must not be zero")

    conv = FdmConv(args.conv)
    raw = FdmTxt(args.txt)
    sd_file = FdmSd(args.sd, format_year=args.year)
    sd = sd_file.select_reader()
    measured = AthenaNor(args.experiment)

    # 畳み込み前後と LDOS は元のエネルギー格子を個別に保持する。
    calculated_energy, absorption = AnalyzeFdmXas.photon_energy(conv, raw)
    raw_energy = AnalyzeFdmXas.energy_reference(
        raw.get_eng(),
        raw,
        input_is_photon=False,
        fermi=False,
    )
    ldos_energy = AnalyzeFdmXas.energy_reference(
        sd.get_eng(),
        raw,
        input_is_photon=False,
        fermi=False,
    )
    # 実験との位置合わせは全計算曲線とフェルミ準位に同じ量を加える。
    offset = args.energy_offset
    absolute_fermi = raw.get_eedge() + raw.get_efermi()
    scaled_absorption = measured.get_nor() / args.experiment_scale
    measured_absorption = scaled_absorption + args.experiment_offset

    plotter = PlotFdmXasLdos()
    output = plotter.plot_experiment_ldos(
        calculated_energy=calculated_energy + offset,
        calculated_absorption=absorption,
        raw_energy=raw_energy + offset,
        raw_absorption=raw.get_xas(),
        observed_energy=measured.get_eng(),
        observed_absorption=measured_absorption,
        ldos_energy=ldos_energy + offset,
        ldos_density=sd.get_ldos(l="p"),
        fermi_energy=absolute_fermi + offset,
        output=args.output,
        xmin=args.xmin,
        xmax=args.xmax,
    )
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
