#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""``<Filout>.txt``、``*_conv.txt``、``*_sdN.txt`` などに由来する XAS と LDOS の数値配列を図にする。

PlotFdmXasLdos は独立したエネルギー格子を保持して上下のパネルに描き、指定された ``*.pdf`` などに保存する。
"""
from . import _PlotFigure


class PlotFdmXasLdos(_PlotFigure):
    """``<Filout>.txt``・``*_conv.txt``・``*_sdN.txt`` に由来する数値配列を使い、XAS と LDOS の図を保存する。"""
    def plot(self, xas, orbital_spectra, output, *, fermi_position=None, fermi=False):
        """XAS と軌道別 LDOS を並べた図を保存する。

        Args:
            xas: エネルギーと吸収強度の配列の組。
            orbital_spectra: 軌道名、エネルギー、LDOS の組の並び。
            output: 保存先ファイルのパス。拡張子で出力形式を指定する。
            fermi_position: 表示に用いる基準でのフェルミ準位（eV）。縦線の位置に使う。
            fermi: True の場合はフェルミ準位基準、False の場合は光子エネルギー基準。

        Returns:
            pathlib.Path: 保存したファイルのパス。

        Raises:
            ValueError: 軌道スペクトルが空の場合。
        """
        import matplotlib.pyplot as plt

        series = list(orbital_spectra)
        if not series:
            raise ValueError("At least one orbital spectrum is required")

        with plt.rc_context():
            plt.rcParams["font.family"] = "Times New Roman"
            # ラベル等のフォントサイズ
            plt.rcParams["font.size"] = 16
            # レジェンドのフォントサイズ
            plt.rcParams["legend.fontsize"] = 14
            # 軸の太さを設定。目盛りは変わらない
            plt.rcParams["axes.linewidth"] = 1.5
            # for portrait
            figure = plt.figure(figsize=(7.0, 9.89))
            orgx = 0.17
            orgy = 0.08
            off = 0.01
            xsize = 0.75
            ysize0 = 0.83
            norbit = len(series)
            ysize = ysize0 / (norbit + 1)
            num = 0
            plt.axes([orgx, orgy, xsize, ysize])
            engx, xas = xas
            label = "XAS"
            color = plt.cm.prism(float(num + 1) / float(norbit))
            plt.plot(engx, xas, linewidth=2, color=color, label=label)
            if fermi_position is not None:
                plt.axvline(x=fermi_position, color="black", linewidth=1)
            plt.ylim(ymin=0)
            leg = plt.legend(loc="lower right")
            leg.get_frame().set_alpha(0.5)
            if fermi:
                plt.xlabel("Energy above Fermi [eV]")
            else:
                plt.xlabel("Photon Energy [eV]")
            plt.ylabel("Absorption [arb. unit]")
            orgy = orgy + ysize + off
            for label, eng, dos in series:
                plt.axes([orgx, orgy, xsize, ysize])
                num += 1
                color = plt.cm.prism((num + 1) * 10)
                plt.plot(eng, dos, linewidth=2, color=color, label=label)
                if fermi_position is not None:
                    plt.axvline(x=fermi_position, color="black", linewidth=1)
                plt.ylim(ymin=0)
                plt.xticks([])
                leg = plt.legend(loc="upper right")
                leg.get_frame().set_alpha(0.5)
                orgy = orgy + ysize + off
            return self._save_figure(figure, output, show=True)

    def plot_experiment_ldos(
        self,
        *,
        calculated_energy,
        calculated_absorption,
        raw_energy,
        raw_absorption,
        observed_energy,
        observed_absorption,
        ldos_energy,
        ldos_density,
        fermi_energy,
        output,
        xmin=None,
        xmax=None,
    ):
        """SAE の計算・実験 XAS と LDOS を二段で比較する。

        上段は p-LDOS、下段は畳み込み XAS、生 XAS、Athena の測定値。各スペクトルはそれぞれの格子を使う。

        Args:
            calculated_energy: 計算の光子エネルギー（eV）。
            calculated_absorption: 計算の吸収強度。
            raw_energy: 生 XAS の光子エネルギー。
            raw_absorption: 生 XAS の吸収強度。
            observed_energy: 実測の光子エネルギー（eV）。
            observed_absorption: 実測の吸収強度。
            ldos_energy: LDOS 格子に対応する光子エネルギー。
            ldos_density: p 軌道の LDOS。
            fermi_energy: エネルギー軸の基準に対応するフェルミエネルギー（eV）。
            output: 保存先ファイルのパス。拡張子で出力形式を指定する。
            xmin: 省略可能な横軸の下限。
            xmax: 省略可能な横軸の上限。

        Returns:
            pathlib.Path: 保存したファイルのパス。

        Raises:
            ValueError: スペクトルのエネルギー軸と強度配列の長さが異なる場合。
        """
        import matplotlib.pyplot as plt

        spectra = [
            (calculated_energy, calculated_absorption),
            (raw_energy, raw_absorption),
            (observed_energy, observed_absorption),
            (ldos_energy, ldos_density),
        ]
        for energy, values in spectra:
            if len(energy) != len(values):
                raise ValueError("Energy and intensity grids have different lengths")

        with plt.rc_context():
            plt.rcParams["font.family"] = "Times New Roman"
            # ラベル等のフォントサイズ
            plt.rcParams["font.size"] = 16
            # レジェンドのフォントサイズ
            plt.rcParams["legend.fontsize"] = 14
            # 軸の太さを設定。目盛りは変わらない
            plt.rcParams["axes.linewidth"] = 1.5
            # for portrait
            figure = plt.figure(figsize=(7.0, 9.89))
            orgx = 0.17
            orgy = 0.08
            off = 0.01
            xsize = 0.75
            ysize = 0.83 / 2.0
            plt.axes([orgx, orgy, xsize, ysize])
            plt.plot(
                calculated_energy,
                calculated_absorption,
                color="black",
                linewidth=3,
                label="XAS with Broad",
            )
            plt.plot(
                raw_energy,
                raw_absorption,
                color="green",
                linewidth=1,
                label="XAS raw data",
            )
            plt.plot(
                observed_energy,
                observed_absorption,
                color="blue",
                linewidth=3,
                label="exp. BL14B2",
            )
            plt.axvline(x=fermi_energy, color="black", linewidth=1)
            plt.yticks([])
            plt.xlim(xmax=xmax, xmin=xmin)
            plt.ylim(ymin=0)
            plt.xlabel("Photon Energy [eV]")
            plt.ylabel("Absorption [arb. unit]")
            leg = plt.legend(fontsize=12, loc="lower right")
            leg.get_frame().set_alpha(0.5)
            orgy = orgy + ysize + off
            plt.axes([orgx, orgy, xsize, ysize])
            plt.plot(ldos_energy, ldos_density, color="red", linewidth=2, label="LDOS Cu-p")
            plt.axvline(x=fermi_energy, color="black", linewidth=1)
            plt.xticks([])
            plt.xlim(xmax=xmax, xmin=xmin)
            plt.ylim(ymin=0)
            plt.ylabel("LDOS [/eV]")
            leg = plt.legend(fontsize=12, loc="lower right")
            leg.get_frame().set_alpha(0.5)
            return self._save_figure(figure, output, show=True)

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    @staticmethod
    def mark_fermi(axis, position, *, color="0.35", height=0.98):
        """横軸と同じ基準のフェルミ準位に破線とラベルを置く。"""
        axis.axvline(position, color=color, ls="--", lw=0.9)
        axis.annotate(
            r"$E_\mathrm{F}$",
            (position, height),
            xycoords=axis.get_xaxis_transform(),
            xytext=(3, 0),
            textcoords="offset points",
            va="top",
            color=color,
        )
        axis.ticklabel_format(axis="x", useOffset=False, style="plain")

    @staticmethod
    def share_spectral_ylim(axes):
        """各パネルで評価した表示範囲の和集合を全パネルに適用する。"""
        axes = list(axes)
        lower, upper = zip(*(axis.get_ylim() for axis in axes))
        for axis in axes:
            axis.set_ylim(min(lower), max(upper))

    @staticmethod
    def spectral_window(energy, signal, limits, *, origin=0.0):
        """原点を引いた表示軸と強度を同じ閉区間で選ぶ。縦軸の評価範囲とは独立。"""
        import numpy as np

        axis = np.asarray(energy) - origin
        values = np.asarray(signal)
        if axis.ndim != 1 or values.shape != axis.shape:
            raise ValueError("Expected matching 1D energy and intensity")
        visible = (axis >= limits[0]) & (axis <= limits[1])
        return axis[visible], values[visible]

    @classmethod
    def windowed_spectra(cls, spectra, limits, *, origin=0.0):
        """重ね描きする各曲線を同じ基準と表示区間にそろえ、ラベルと線種を保つ。"""
        return [
            (*cls.spectral_window(x, y, limits, origin=origin), label, style)
            for x, y, label, style in spectra
        ]

    @staticmethod
    def set_spectral_ylim(axis, scale_range, *, keep_shared=False):
        """指定区間のスペクトルの最大値に5%の余白を加える。曲線自体は切らない。

        Args:
            axis: スペクトルを描いた Matplotlib の Axes。
            scale_range: 横軸と同じ基準の評価区間（下限、上限）。
            keep_shared: 共有軸で既に設定した上限を縮めない。
        """
        import numpy as np

        lower, upper = scale_range
        maximum = 0.0
        for line in axis.lines:
            # axvline の縦座標は強度ではない。
            if line.get_transform() is not axis.transData:
                continue
            energy, signal = line.get_data(orig=False)
            valid = (energy >= lower) & (energy <= upper) & np.isfinite(signal)
            if np.any(valid):
                maximum = max(maximum, np.max(signal[valid]))
        if maximum <= 0:
            raise ValueError(f"No positive spectral intensity in {scale_range}")
        top = 1.05 * maximum
        if keep_shared and not axis.get_autoscaley_on() and len(axis.get_shared_y_axes().get_siblings(axis)) > 1:
            top = max(top, axis.get_ylim()[1])
        axis.set_ylim(0, top)

    def plot_panel(
        self,
        axis,
        spectra,
        *,
        xlabel,
        ylabel,
        title="",
        xlim=None,
        scale_range=None,
        fermi_position=None,
        legend=True,
    ):
        """既存のパネルに、独立した格子の XAS または LDOS を重ねる。

        Args:
            axis: 描画先の Axes。
            spectra: （エネルギー、強度、凡例名）の列。各組の末尾に
                色や線種などの plot オプションの辞書を追加できる。
            xlabel: 横軸の物理量と単位。
            ylabel: 縦軸の物理量と単位。
            title: パネルの表題。
            xlim: 表示区間。省略時は全域。
            scale_range: 縦軸上限の評価区間。省略時は自動調整。
            fermi_position: 表示軸上のフェルミ準位。未指定の場合は描かない。
            legend: 凡例名を指定した曲線の凡例を表示するかどうか。
        """
        import numpy as np

        labelled = False
        count = 0
        for spectrum in spectra:
            style = {}
            if len(spectrum) == 4:
                style = spectrum[3]
            elif len(spectrum) != 3:
                raise ValueError("Expected energy, intensity, label and optional style")
            energy, values, label = spectrum[:3]
            energy = np.asarray(energy)
            values = np.asarray(values)
            if energy.ndim != 1 or values.shape != energy.shape or not energy.size:
                raise ValueError("Expected matching nonempty 1D energy and intensity")
            axis.plot(energy, values, label=label, **style)
            count += 1
            if label:
                labelled = True
        if not count:
            raise ValueError("At least one spectrum is required per panel")
        axis.set(title=title, xlabel=xlabel, ylabel=ylabel)
        axis.ticklabel_format(axis="x", useOffset=False, style="plain")
        for spine in axis.spines.values():
            spine.set_visible(True)
            spine.set_color("black")
            spine.set_linestyle("-")
            spine.set_linewidth(1.1)
        if fermi_position is not None:
            self.mark_fermi(axis, fermi_position)
        if xlim is not None:
            axis.set_xlim(xlim)
        if scale_range is not None:
            self.set_spectral_ylim(axis, scale_range)
        if legend and labelled:
            axis.legend(frameon=False)

    def plot_panels(
        self,
        panels,
        output=None,
        *,
        title,
        figsize=None,
        share_y_by_row=False,
        show=True,
        extra_outputs=(),
    ):
        """条件を列、比較するスペクトルを行に並べて一枚の図にする。

        Args:
            panels: 行ごとに plot_panel のキーワード引数の辞書を並べた二次元配列。
                各列の XAS と LDOS に異なる格子、表示区間、評価区間を指定できる。
            output: 保存先。省略時は保存・表示・終了を呼び出し側に任せる。
            title: 図番号を含む表題。
            figsize: 図の幅と高さ（インチ）。
            share_y_by_row: 同じ物理量を比べる行で全列の縦軸範囲をそろえる。
            show: 保存後に図を表示するかどうか。
            extra_outputs: 同じ図の追加保存先。

        Returns:
            pathlib.Path または tuple: 保存先、または Figure と二次元の Axes 配列。
        """
        import matplotlib.pyplot as plt

        rows = len(panels)
        if not rows or not len(panels[0]):
            raise ValueError("A nonempty panel grid is required")
        columns = len(panels[0])
        for row in panels:
            if len(row) != columns:
                raise ValueError("Panel rows must have equal lengths")
        if figsize is None:
            figsize = (6 * columns, 3.3 * rows + 0.55)
        figure, axes = plt.subplots(
            rows, columns, figsize=figsize, squeeze=False, constrained_layout=True,
        )
        try:
            figure.suptitle(title)
            figure.canvas.manager.set_window_title(title)
            for row, settings in zip(axes, panels):
                for axis, panel in zip(row, settings):
                    self.plot_panel(axis, **panel)
                if share_y_by_row:
                    self.share_spectral_ylim(row)
        except Exception:
            plt.close(figure)
            raise
        if output is None:
            return figure, axes
        return self._save_figure(
            figure, output, extra_outputs=extra_outputs, show=show,
        )

    def plot_parameter_panels(
        self,
        panels,
        output=None,
        *,
        parameter_label,
        title,
        cmap="viridis",
        figsize=None,
        share_y_by_row=False,
        show=True,
        extra_outputs=(),
    ):
        """各パネルの数値条件を共通の色尺度で示し、基準曲線を重ねる。

        Args:
            panels: plot_panels と同じ二次元配列。各辞書の series に
                （条件値、エネルギー、強度）の列を渡す。各組の末尾には
                色以外の描画設定の辞書を追加できる。spectra は任意の基準曲線。
                xlim は表示範囲、scale_range は縦軸の評価区間だけを指定する。
            output: 保存先。省略時は Figure と Axes 配列を返す。
            parameter_label: 単位を含むカラーバーの表題。
            title: 図番号を含む表題。
            cmap: 全パネルで使うカラーマップ。
            figsize: 図の幅と高さ（インチ）。
            share_y_by_row: 同じ行で縦軸範囲をそろえるかどうか。
            show: 保存後に表示するかどうか。
            extra_outputs: 同じ図の追加保存先。
        """
        import matplotlib.pyplot as plt
        import numpy as np

        grid = []
        values = set()
        styles = []
        for row in panels:
            settings = []
            for panel in row:
                options = dict(panel)
                lines = []
                for item in options.pop("series"):
                    if len(item) not in (3, 4):
                        raise ValueError("Expected a parameter, energy and signal")
                    value = float(item[0])
                    if not np.isfinite(value):
                        raise ValueError("Expected a finite parameter value")
                    style = {}
                    if len(item) == 4:
                        style.update(item[3])
                    if "color" in style or "c" in style:
                        raise ValueError("Series colors are set by the parameter scale")
                    values.add(value)
                    styles.append((value, style))
                    lines.append((item[1], item[2], None, style))
                lines.extend(options.get("spectra", ()))
                options["spectra"] = lines
                settings.append(options)
            grid.append(settings)

        if len(values) < 2:
            raise ValueError("A color scale requires at least two parameter values")
        scale = plt.cm.ScalarMappable(
            norm=plt.Normalize(min(values), max(values)),
            cmap=cmap,
        )
        for value, style in styles:
            style["color"] = scale.to_rgba(value)

        figure, axes = self.plot_panels(
            grid,
            title=title,
            figsize=figsize,
            share_y_by_row=share_y_by_row,
        )
        try:
            bar = figure.colorbar(scale, ax=axes, ticks=sorted(values), pad=0.02)
            bar.set_label(parameter_label)
        except Exception:
            plt.close(figure)
            raise
        if output is None:
            return figure, axes
        return self._save_figure(
            figure,
            output,
            extra_outputs=extra_outputs,
            show=show,
        )
