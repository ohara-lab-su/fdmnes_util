#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""``*.inp``・``fdmfile.txt`` から ``*_sdN.txt`` と対応する XAS のパスを解決するDOS 描画の準備処理。

DosPlotWorkflow は ``<Filout>.txt`` や ``*_conv.txt`` を各リーダーに渡し、指定された軌道・スピン・エネルギー基準で図を組み立てる。保存は描画クラスに委譲する。
"""
import argparse
from pathlib import Path
from typing import NamedTuple, Optional

from ..analyze_fdm_average import AnalyzeFdmAverage
from ..fdm_conv import FdmConv
from ..fdm_inp import FdmInp
from ..fdm_sd import SD_FORMAT_YEARS, FdmSd
from ..fdm_txt import FdmTxt
from ..fdmfile import Fdmfile
from .spectrum import divide_intensity


class XasLdosData(NamedTuple):
    """各曲線の独立した格子と、共通のエネルギー基準の情報。"""

    raw: Optional[tuple]
    convolved: tuple
    dos_energy: object
    sd: object
    fermi_position: float
    has_efermi: bool


class DosPlotWorkflow:
    """``*.inp``・``fdmfile.txt`` を手掛かりに ``*_sdN.txt``、生 XAS ``<Filout>.txt``、必要に応じて ``*_conv.txt`` を選び、描画に渡す。"""

    def __init__(self, *, projected, shade_occupied=False):
        """軌道の描画方法と占有領域の塗り分けを指定する。

        Args:
            projected: True のとき磁気量子数ごとの PDOS を描く。
            shade_occupied: フェルミ準位より下の LDOS を塗り分ける。
        """
        self._projected = projected
        self._shade_occupied = shade_occupied
        self._kind = "LDOS"
        if projected:
            self._kind = "PDOS"

    @staticmethod
    def add_sd_year_argument(parser):
        """SD 形式年を明示する引数を登録する。省略時は列から判定する。"""
        parser.add_argument("--year", type=int, choices=SD_FORMAT_YEARS)

    @staticmethod
    def read_sd_files(
        paths,
        *,
        format_year,
        ispin=None,
        weight=None,
        reader_class=FdmSd,
    ):
        """ファイルごとに SD 形式を選び、入力順にリーダーを返す。"""
        options = {"format_year": format_year}
        if ispin is not None:
            options["ispin"] = ispin
        if weight is not None:
            options["weight"] = weight
        readers = []
        for path in paths:
            sd_file = reader_class(path, **options)
            reader = sd_file.select_reader()
            readers.append(reader)
        return readers

    @staticmethod
    def projected_groups(orbitals):
        """指定順に軌道をまとめる。sp の場合だけ p_z を独立させる。"""
        components = {
            "s": [("s",)],
            "p": [("p_y", "p_z", "p_x")],
            "d": [("d_xy", "d_yz", "d_3z2-r2", "d_xz", "d_x2-y2")],
        }
        if orbitals == "sp":
            components["p"] = [("p_z",), ("p_y", "p_x")]
        groups = []
        for orbital in orbitals:
            groups.extend(components[orbital])
        return groups

    @staticmethod
    def read_xas_ldos(
        inp,
        prefix,
        sd_path,
        *,
        format_year=None,
        ispin=1,
        fermi=False,
        raw_column=None,
        per_absorber=False,
    ):
        """単一計算の XAS と LDOS をそれぞれの格子で共通の基準に移す。

        prefix は Filout のパス。sd_path は選択済みの SD ファイル。
        raw_column を省略すると畳み込み前の強度列は取得しない。
        per_absorber は XAS のみに適用する。

        Returns:
            XasLdosData: 畳み込み前の曲線または None、畳み込み後の曲線、
                LDOS のエネルギー、SD リーダー、軸上のフェルミ準位、
                フェルミ準位の記録の有無。エネルギー単位は eV。
        """
        raw = FdmTxt(f"{prefix}.txt")
        conv = FdmConv(f"{prefix}_conv.txt")
        sd_file = FdmSd(sd_path, format_year=format_year, ispin=ispin)
        sd = sd_file.select_reader()
        analyzer = AnalyzeFdmAverage()
        shift, marker = analyzer.energy_reference(inp, raw, fermi=fermi)
        if fermi:
            marker = 0.0

        raw_curve = None
        if raw_column is not None:
            signal = raw.get_xas_by_name(raw_column)
            if per_absorber:
                signal = raw.xas_per_absorber(signal)
            raw_curve = (raw.get_eng() + shift, signal)

        intensity = conv.get_xas()
        if per_absorber:
            intensity = raw.xas_per_absorber(intensity)
        conv_curve = (conv.get_eng() + shift, intensity)
        dos_energy = sd.get_eng() + shift
        return XasLdosData(
            raw=raw_curve,
            convolved=conv_curve,
            dos_energy=dos_energy,
            sd=sd,
            fermi_position=marker,
            has_efermi=raw.has_efermi(),
        )

    def build_parser(self):
        """DOS 描画コマンドの SAE 共通オプションを定義する。

        Returns:
            argparse.ArgumentParser: 原版のオプション名を採用したパーサー。
        """
        parser = argparse.ArgumentParser(description=f"Plot FDMNES {self._kind}")
        parser.add_argument(
            "source",
            nargs="?",
            help="FDMNES input or direct SD text file",
        )
        parser.add_argument("-i", "--inp", "--inpname", dest="input_file")
        parser.add_argument("-f", "--filout", "--filoutname")
        parser.add_argument("-c", "--conv", "--convname")
        parser.add_argument("-t", "--txt", "--txtname")
        parser.add_argument("-s", "--sd", "--sdname")
        parser.add_argument("--filbav", "--bavname", dest="bav")
        parser.add_argument("--name")
        parser.add_argument("-o", "--output", "--head")
        parser.add_argument("--label")
        parser.add_argument("--outsuffix", default="")
        parser.add_argument("-a", "--atom", type=int)
        self.add_sd_year_argument(parser)
        for name in (
            "emin",
            "emax",
            "ymax",
            "dmax",
            "weight",
            "xasweight",
            "txtweight",
            "dosweight",
        ):
            parser.add_argument(f"--{name}", type=float)
        parser.add_argument("-b", "--broad", action="store_true")
        parser.add_argument("-x", "--xas", action="store_true")
        for name in (
            "total",
            "intdos",
            "fermi",
            "s",
            "p",
            "sp",
            "spd",
            "up",
            "spin",
            "pdf",
            "nw",
        ):
            parser.add_argument(f"--{name}", action="store_true")
        parser.add_argument("--dn", "--down", action="store_true")
        if not self._projected:
            parser.add_argument("--d", action="store_true")
            parser.add_argument("--spdf", action="store_true")
            for orbital in "spdf":
                parser.add_argument(f"--dmax_{orbital}", type=float)
        return parser

    def plot(self, plotter, options):
        """DOS 描画に使うファイルを決定して複合図を描く。

        Args:
            plotter: 図を作る PlotFdmDos インスタンス。
            options: オプション解析で得た Namespace。

        Returns:
            pathlib.Path: 保存したファイルのパス。

        Raises:
            ValueError: 指定されたスピンまたはファイル形式に対応できない場合。
        """
        input_path = options.source
        if not input_path:
            input_path = options.input_file
        if (
            options.source
            and options.input_file is None
            and self._is_sd_table(options.source)
        ):
            reader = FdmSd(options.source, format_year=options.year).select_reader()
            output = options.output
            if not output:
                output = f"{self._kind}.pdf"
            return plotter.plot(reader, output, integrated=options.intdos)

        input_file = FdmInp(Fdmfile.select_input(input_path))
        prefix = options.filout
        if not prefix:
            prefix = input_file.get_filout()
        atom = options.atom
        if atom is None:
            atom = int(input_file.get_nonexc())
        sd_suffix = f"_sd{atom}.txt"
        sd_name = options.name
        if not sd_name:
            sd_name = options.sd
        if not sd_name:
            sd_name = prefix
        if not sd_name.endswith(".txt"):
            sd_name += sd_suffix
        ispin = input_file.get_ispin()
        if options.spin or options.dn:
            ispin = 2
        reader = FdmSd(
            sd_name, format_year=options.year, ispin=ispin, weight=options.dosweight
        ).select_reader()
        spins = (0,)
        spin_labels = ("", "")
        spin_suffix = ""
        if options.up:
            spin_labels = ("_up", "")
            spin_suffix = "_up"
        elif options.dn:
            spins = (1,)
            spin_labels = ("", "_dn")
            spin_suffix = "_dn"
        elif ispin == 2:
            spins = (1, 0)
            spin_labels = ("_up", "_dn")
            spin_suffix = "_spin"
        if max(spins) >= reader.get_ispin():
            raise ValueError("The selected SD layout has no requested spin channel")

        available = "spdf"
        if self._projected:
            available = "spd"
        available = available[: reader.get_lmax() + 1]
        orbitals = available
        for selection in ("s", "p", "d", "sp", "spd", "spdf"):
            if getattr(options, selection, False):
                orbitals = selection
        if any(orbital not in available for orbital in orbitals):
            raise ValueError("The requested orbital group is absent from the SD file")

        groups = []
        if options.total:
            groups.append(("total",))
        if self._projected:
            orbital_groups = self.projected_groups(orbitals)
            groups.extend(reversed(orbital_groups))
        else:
            groups.extend((orbital,) for orbital in orbitals)

        raw_name = options.name
        if not raw_name:
            raw_name = options.txt
        if not raw_name:
            raw_name = prefix
        raw = FdmTxt(raw_name.removesuffix(".txt") + ".txt")
        shift, fermi_position = AnalyzeFdmAverage().energy_reference(
            input_file, raw, options.fermi
        )
        xlabel = "Photon Energy [eV]"
        fermi_suffix = ""
        if options.fermi:
            fermi_position = 0.0
            xlabel = "Energy above Fermi [eV]"
            fermi_suffix = "_fermi"

        xas = []
        if options.xas or options.broad:
            conv_name = options.name
            if not conv_name:
                conv_name = options.conv
            if not conv_name:
                conv_name = prefix
            conv_name = conv_name.removesuffix("_conv.txt") + "_conv.txt"
            conv = FdmConv(conv_name)
            conv_weight = options.weight
            if conv_weight is None:
                conv_weight = options.xasweight
            raw_weight = options.weight
            if raw_weight is None:
                raw_weight = options.txtweight
            xas.append(
                (
                    conv.get_eng() + shift,
                    self._divide(conv.get_xas(), conv_weight),
                    "XAS (with broadening)",
                )
            )
            if options.broad:
                for spin in spins:
                    xas.append(
                        (
                            raw.get_eng() + shift,
                            self._divide(raw.get_xas(spin), raw_weight),
                            "XAS" + spin_labels[spin],
                        )
                    )

        output = Path(
            f"{self._kind}{atom}{options.outsuffix}{spin_suffix}{fermi_suffix}.pdf"
        )
        if options.output:
            output = Path(options.output)
            if output.suffix.lower() not in (".pdf", ".eps", ".png"):
                output = Path(
                    f"{output}_{atom}{options.outsuffix}{spin_suffix}{fermi_suffix}.pdf"
                )
        orbital_max = {}
        for orbital in "spdf":
            maximum = getattr(options, f"dmax_{orbital}", None)
            if maximum is not None:
                orbital_max[orbital] = maximum

        label = options.label
        if not label:
            label = str(atom)

        # SAE PDOS parses --intdos but draws component projections only. The
        # 2020 format has group integrals, with no per-component integral columns.
        return plotter.plot_composite(
            reader,
            output,
            groups=groups,
            spins=spins,
            spin_labels=spin_labels,
            projected=self._projected,
            integrated=options.intdos and not self._projected,
            xas=xas,
            shift=shift,
            fermi_position=fermi_position,
            xlabel=xlabel,
            limits=(options.emin, options.emax),
            density_max=options.dmax,
            orbital_max=orbital_max,
            xas_max=options.ymax,
            label=label,
            extra_formats=options.pdf,
            show=not options.nw,
            shade_occupied=self._shade_occupied,
        )

    @staticmethod
    def _divide(values, weight):
        """エネルギー格子を保持したまま SAE の係数で強度を割る。

        Args:
            values: 数値データの配列。
            weight: 正の除数。省略時は値を変更しない。

        Returns:
            numpy.ndarray: 換算後の強度。

        Raises:
            ValueError: 除数が正の有限値ではない場合。
        """
        if weight is None:
            return values
        return divide_intensity(values, weight)

    @staticmethod
    def _is_sd_table(filename):
        """位置引数の `.txt` が SD 表か SAE の計算入力かを判別する。

        Args:
            filename: 対象ファイルのパス。

        Returns:
            bool: 先頭行が SD のエネルギー見出しなら True。
        """
        stream = Path(filename).open(encoding="utf-8", errors="replace")
        try:
            header = stream.readline().lower().split()
        finally:
            stream.close()
        if not header:
            return False
        return header[0] in ("e", "energy")
