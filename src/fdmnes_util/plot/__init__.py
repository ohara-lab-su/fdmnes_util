#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""FDMNES データの描画と、``*.pdf``・``*.eps``・``*.png`` などへの図の保存を扱う。

各描画クラスは上位処理から数値配列やリーダーを受け取る。ここにある共通処理は Matplotlib の図を保存・表示し、終了時に閉じる。
"""
from pathlib import Path


class _PlotFigure:
    """Matplotlib の図を ``*.pdf``・``*.eps``・``*.png`` などに保存し、表示と終了を管理する。"""
    @staticmethod
    def save_figure(figure, output, *, vector_layout=False, **options):
        """同じ図を表示・PDF 出力に続けて使えるよう、閉じずに保存する。"""
        path = Path(output)
        if vector_layout:
            # 文字の寸法だけをベクトル形式で求める。中間ファイルは作らない。
            from matplotlib.backends.backend_svg import FigureCanvasSVG

            canvas, dpi = figure.canvas, figure.dpi
            try:
                FigureCanvasSVG(figure)
                figure.set_dpi(72)
                figure.draw_without_rendering()
            finally:
                figure.set_dpi(dpi)
                figure.set_canvas(canvas)
        figure.savefig(path, **options)
        return path

    @staticmethod
    def _save_figure(
        figure,
        output,
        *,
        extra_formats=False,
        extra_outputs=(),
        show=False,
    ):
        """図を保存し、必要に応じて表示して描画リソースを解放する。

        Args:
            figure: 保存する Matplotlib の図。
            output: 保存先ファイルのパス。拡張子で出力形式を指定する。
            extra_formats: 同じ図を PDF・EPS・PNG でも保存する指定。
            extra_outputs: 同じ図を追加保存するパスの並び。
            show: 保存後に描画バックエンドで図を表示する指定。

        Returns:
            Path: 保存したファイルのパス。
        """
        import matplotlib.pyplot as plt

        path = Path(output)
        try:
            _PlotFigure.save_figure(figure, path)
            if extra_formats:
                for suffix in (".pdf", ".eps", ".png"):
                    extra = path.with_suffix(suffix)
                    if extra != path:
                        figure.savefig(extra)
            for extra in extra_outputs:
                figure.savefig(extra)
            if show:
                plt.show()
            return path
        finally:
            plt.close(figure)
