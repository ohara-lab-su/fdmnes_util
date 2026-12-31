#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""``*.inp`` の接頭辞に対応する ``<Filout>.txt``・``*_conv.txt``・``*_sdN.txt`` を読み、XAS と LDOS の図を保存する。"""
import argparse
from pathlib import Path

from fdmnes_util.plot.plot_fdm_xas_ldos import PlotFdmXasLdos
from fdmnes_util.analyze_fdm_xas_ldos import AnalyzeFdmXasLdos
from fdmnes_util.fdm_inp import FdmInp
from fdmnes_util.util.dos_plot_workflow import DosPlotWorkflow
from fdmnes_util.fdmfile import Fdmfile

__author__ = "Kengo NAKADA"
__maintainer__ = "Kengo NAKADA"
__credits__ = ["Kengo NAKADA"]
__email__ = "kengo.nakada@gmail.com"
__copyright__ = "Copyright 2015, Kengo NAKADA"
__license__ = "MIT"


def main(argv=None):
    """SAE の `FDplot_XAS_LDOS.py` に従って XAS と LDOS の縦並び図を描く。

    Args:
        argv: コマンド名を除いた引数列。省略時はコマンドライン引数を使う。

    Returns:
        pathlib.Path: 保存したファイルのパス。
    """
    parser = argparse.ArgumentParser(
        description="Plot FDMNES XAS and site-resolved orbital LDOS"
    )
    parser.add_argument("input", nargs="?")
    parser.add_argument("-i", "--inpname")
    parser.add_argument("-f", "--filout")
    parser.add_argument("-a", "--atom", type=int, default=0)
    # SAE accepts --orbit, but this example always draws all the orbital panels.
    parser.add_argument("-l", "--orbit", help=argparse.SUPPRESS)
    parser.add_argument("--fermi", action="store_true")
    DosPlotWorkflow.add_sd_year_argument(parser)
    parser.add_argument("--output")
    options = parser.parse_args(argv)

    input_name = options.input
    if not input_name:
        input_name = options.inpname
    inp_path = Fdmfile.select_input(input_name)
    inp = FdmInp(inp_path)
    filout = options.filout
    if not filout:
        filout = inp.get_filout()
    if not filout:
        parser.error("Filout is absent; specify --filout")

    prefix = inp_path.parent / filout
    sd_path = Path(f"{prefix}_sd{options.atom}.txt")
    data = AnalyzeFdmXasLdos.read_xas_ldos(
        inp,
        prefix,
        sd_path,
        format_year=options.year,
        ispin=inp.get_ispin(),
        fermi=options.fermi,
    )
    orbital_series = []
    lmax = data.sd.get_lmax()
    orbitals = ("s", "p", "d")
    for orbital_index, orbital in enumerate(orbitals):
        if orbital_index > lmax:
            continue

        density = data.sd.get_ldos(orbital)
        label = f"{options.atom}-{orbital}"
        orbital_series.append((label, data.dos_energy, density))

    output = options.output
    if not output:
        output = f"XAS_LDOS{options.atom}.pdf"

    plotter = PlotFdmXasLdos()
    return plotter.plot(
        data.convolved,
        orbital_series,
        output,
        fermi_position=data.fermi_position,
        fermi=options.fermi,
    )


if __name__ == "__main__":
    main()
