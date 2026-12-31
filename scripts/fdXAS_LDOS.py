#!/usr/bin/env python
"""図1　畳み込み前後の XANES と吸収原子の p-LDOS を既存の出力から描く。"""

from pathlib import Path

from fdmnes_util.fdm_bav import FdmBav
from fdmnes_util.fdm_inp import FdmInp
from fdmnes_util.fdmfile import Fdmfile
from fdmnes_util.plot.plot_fdm_xas_ldos import PlotFdmXasLdos
from fdmnes_util.util.dos_plot_workflow import DosPlotWorkflow

# run_fdmnes.py が書いた単一ジョブの結果を使う。計算は起動しない。
DIRECTORY = Path(__file__).resolve().parent
OUTPUT = DIRECTORY / "01_xanes_ldos.png"
# この Ti K 端の例で使う表示区間と、縦軸を決める遷移先の区間 [eV]。
NEAR = (-3.0, 20.0)
XAS_SCALE = (2.0, 20.0)
LDOS_SCALE = (4.0, 20.0)


def main():
    """BAV と SD を照合し、各スペクトルの元のエネルギー格子を保つ。"""
    from matplotlib import rcParams

    jobs = Fdmfile(DIRECTORY / "fdmfile.txt")
    if len(jobs.filenames) != 1:
        raise ValueError("fdmfile.txt に計算入力を1件だけ指定してください。")
    input_path = DIRECTORY / jobs.filenames[0]
    inp = FdmInp(input_path, format_year=2026)
    filout = inp.get_filout()
    if inp.get_allsite() or not filout:
        raise ValueError("Filout を指定した単一サイトの入力を選んでください。")
    prefix = DIRECTORY / filout
    log = FdmBav(f"{prefix}_bav.txt")
    sd_path = log.get_center_ldos_path(require_complete=True)
    data = DosPlotWorkflow.read_xas_ldos(
        inp,
        prefix,
        sd_path,
        fermi=True,
        raw_column="<xanes>",
        per_absorber=True,
    )

    xlabel = "吸収端からのエネルギー (eV)"
    marker = None
    if data.has_efermi:
        xlabel = r"$E-E_\mathrm{F}$ (eV)"
        marker = data.fermi_position

    raw_energy, raw_intensity = data.raw
    conv_energy, conv_intensity = data.convolved
    density = data.sd.get_ldos(l="p")
    curves = [
        (raw_energy, raw_intensity, "畳み込み前"),
        (conv_energy, conv_intensity, "畳み込み後"),
    ]
    xas = dict(
        spectra=curves,
        xlabel=xlabel,
        ylabel="吸収原子あたりの吸収断面積 (Mb)",
        scale_range=XAS_SCALE,
        fermi_position=marker,
    )
    ldos = dict(
        spectra=[(data.dos_energy, density, "吸収原子の p 成分")],
        xlabel=xlabel,
        ylabel="LDOS (states/eV)",
        xlim=NEAR,
        scale_range=LDOS_SCALE,
        fermi_position=marker,
    )
    rcParams["font.sans-serif"] = [
        "Hiragino Sans",
        "Noto Sans CJK JP",
        "Yu Gothic",
        "DejaVu Sans",
    ]
    print(f"図1を保存します: {OUTPUT}", flush=True)
    near_xas = dict(xas, xlim=NEAR)
    panels = [
        [xas],
        [near_xas],
        [ldos],
    ]
    plotter = PlotFdmXasLdos()
    return plotter.plot_panels(
        panels,
        OUTPUT,
        title="図1　Ti K端のXANESと吸収TiのLDOS",
        figsize=(9, 10),
        show=True,
    )


if __name__ == "__main__":
    main()
