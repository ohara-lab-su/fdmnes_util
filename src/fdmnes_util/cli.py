#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""同梱の解析スクリプトと計算例を作業フォルダへコピーする。

ScriptInstaller が配布先または開発ツリーからサンプルを探す。コマンドの実行時に計算データは読み込まない。

配布コマンドは編集可能な Python スクリプトを作業フォルダにコピーする。コピー後はパッケージのインストール先を意識せず、計算ごとに編集できる。
"""

import argparse
import ast
import platform
import shutil
import stat
import sysconfig
from importlib.metadata import PackageNotFoundError, distribution
from operator import attrgetter
from pathlib import Path
from typing import Optional, Sequence, List, Tuple


_SCRIPT_SUMMARIES = {
    "FDbav2xyz": "BAV のクラスタ座標を XYZ に変換",
    "FDcif2fdm": "CIF を FDMNES の構造節に変換",
    "FDclean": "FDMNES の計算出力を削除",
    "FDconv_e2photoe": "畳み込み XAS を光子エネルギー軸に変換",
    "FDconv_sites": "複数サイトを合成・畳み込みする入力を作成",
    "FDfdm2vasp": "FDMNES の構造を POSCAR に変換",
    "FDgetfermi": "フェルミ準位と吸収端を表示",
    "FDmakeCconvAllsite": "全サイトの畳み込みジョブを準備",
    "FDmanual_examples": "マニュアルの計算例の入力を作成・実行",
    "FDmove": "FDMNES の計算出力を移動・改名",
    "FDpbd2fdm": "PDB を FDMNES の構造節に変換",
    "FDplot_LDOS": "LDOS を描画",
    "FDplot_PDOS": "軌道別の PDOS を描画",
    "FDplot_SCF": "SCF の全エネルギーの推移を描画",
    "FDplot_SD": "SD の軌道群や軌道射影を描画",
    "FDplot_XAS": "生 XAS と畳み込み XAS を描画",
    "FDplot_XAS_LDOS": "XAS と LDOS を同じ図に描画",
    "FDplot_XASs": "複数サイトの XAS を比較",
    "FDrun": "入力1件または既存のジョブ一覧を実行",
    "FDvasp2fdm": "POSCAR から FDMNES 入力を作成",
    "FDvasp2fdm_BUG": "SAE の旧版（変換は停止）",
    "FDvasp2fdm_NEW_20151125_BUGversion": "SAE の旧版（変換は停止）",
    "FDxyz2fdm": "XYZ を FDMNES の分子構造節に変換",
    "fdExp_comp_XAS": "計算 XAS と実験 XAS を比較",
    "fdLDOS": "サイトを指定して LDOS を描画",
    "fdLDOS0_specified": "指定サイトの p-LDOS を描画",
    "fdLDOS_color": "占有領域を色分けして LDOS を描画",
    "fdLDOSmulti": "3サイトの LDOS を並べて描画",
    "fdMulti_2_XAS+LDOS+EXP": "計算・実験 XAS と p-LDOS を描画",
    "fdMulti_3": "3計算をフェルミ準位で揃えて比較",
    "fdPDOS_XAS_av": "サイト平均の PDOS と XAS を描画",
    "fdXAS": "畳み込み XAS を描画",
    "fdXAS_LDOS": "畳み込み前後の XANES と吸収原子の p-LDOS を描画",
    "fdXAS_specified": "フェルミ準位基準で XAS を描画",
}


class ScriptInstaller:
    """解析スクリプトと計算例を作業フォルダへ配置する。"""

    @staticmethod
    def _script_sources() -> List[Path]:
        """インストール記録または開発ツリーから配布スクリプトをファイル名順に取得する。"""
        return ScriptInstaller._sources("scripts")

    @staticmethod
    def _sources(resource: str) -> List[Path]:
        """配布記録または開発ツリーから、指定された分類の Python ファイルを探す。

        Args:
            resource: 配布元のディレクトリ名。

        Returns:
            ファイル名順のコピー元。

        Raises:
            FileNotFoundError: 対象の配布ファイルが見つからない場合。
        """
        share_path = ("share", "fdmnes_util", resource)
        try:
            package = distribution("fdmnes-util")
        except PackageNotFoundError:
            package = None
        entries = None
        if package is not None:
            entries = package.files
        if entries is not None:
            # RECORD を使うと --user で導入した場合も配布ファイルを見つけられる。
            recorded = []
            for entry in entries:
                if entry.parts[-4:-1] == share_path and entry.suffix == ".py":
                    path = Path(package.locate_file(entry))
                    if path.is_file():
                        recorded.append(path)
            if recorded:
                return sorted(recorded, key=attrgetter("name"))

        installed = Path(sysconfig.get_path("data")).joinpath(*share_path)
        checkout = Path(__file__).resolve().parents[2] / resource
        for directory in (installed, checkout):
            sources = []
            for path in directory.glob("*.py"):
                if path.is_file():
                    sources.append(path)
            if sources:
                return sorted(sources, key=attrgetter("name"))
        raise FileNotFoundError(f"Bundled Python files were not found: {resource}")

    @staticmethod
    def list_scripts() -> List[Tuple[str, str]]:
        """インストール時に指定するスクリプト名と短い日本語の説明を返す。"""
        scripts = []
        for path in ScriptInstaller._script_sources():
            summary = _SCRIPT_SUMMARIES.get(path.stem)
            if summary is None:
                source = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                docstring = ast.get_docstring(source)
                summary = "説明なし"
                if docstring:
                    summary = docstring.strip().splitlines()[0].replace("``", "")
            scripts.append((path.stem, summary))
        return scripts

    @staticmethod
    def install_scripts(
        directory: Path,
        overwrite: bool = False,
        *,
        name: Optional[str] = None,
    ) -> Tuple[List[Path], List[Path]]:
        """同梱サンプルを指定フォルダへコピーする。

        overwrite を明示した場合にだけ既存ファイルを上書きする。サンプルは通常の Python ソースとして保存する。
        Linux ではコピーしたファイルに所有者の実行権限も付ける。

        Args:
            directory: 対象ディレクトリ。通常は作業ディレクトリ。
            overwrite: True の場合は既存スクリプトを置き換える。
            name: 個別にコピーするスクリプト名。拡張子は含めない。

        Returns:
            tuple[list[Path], list[Path]]: コピーしたファイルのパスと、スキップしたパス。

        Raises:
            FileNotFoundError: 配布先または指定したスクリプトが見つからない場合。
            NotADirectoryError: 保存先がディレクトリではない場合。
        """
        destination = Path(directory)
        if not destination.is_dir():
            raise NotADirectoryError(f"Destination is not a directory: {destination}")

        source_files = ScriptInstaller._script_sources()
        if name is not None:
            selected = []
            for source in source_files:
                if source.stem == name:
                    selected.append(source)
            source_files = selected
            if not source_files:
                raise FileNotFoundError(f"Unknown bundled script: {name}")
        return ScriptInstaller._copy_files(source_files, destination, overwrite)

    @staticmethod
    def install_examples(
        directory: Path,
        overwrite: bool = False,
    ) -> Tuple[List[Path], List[Path]]:
        """相互に読み込む計算例を指定先の example ディレクトリに配置する。

        Args:
            directory: example ディレクトリの作成先となる既存ディレクトリ。
            overwrite: True の場合は既存の計算例を置き換える。

        Returns:
            コピーしたパスとスキップしたパス。

        Raises:
            FileNotFoundError: 配布用の計算例が見つからない場合。
            NotADirectoryError: 指定先または example がディレクトリではない場合。
        """
        directory = Path(directory)
        if not directory.is_dir():
            raise NotADirectoryError(f"Destination is not a directory: {directory}")
        source_files = ScriptInstaller._sources("example")
        destination = directory / "example"
        if destination.exists() and not destination.is_dir():
            raise NotADirectoryError(f"Destination is not a directory: {destination}")
        destination.mkdir(exist_ok=True)
        return ScriptInstaller._copy_files(source_files, destination, overwrite)

    @staticmethod
    def _copy_files(
        sources: List[Path],
        destination: Path,
        overwrite: bool,
    ) -> Tuple[List[Path], List[Path]]:
        """コピーと実行権限の設定を、解析スクリプトと計算例で共用する。

        Args:
            sources: コピー元ファイル。
            destination: コピー先の既存ディレクトリ。
            overwrite: 既存ファイルを置き換えるかどうか。

        Returns:
            コピーしたパスとスキップしたパス。
        """
        copied = []
        skipped = []
        linux = platform.system() == "Linux"

        for source in sources:
            target = destination / source.name
            if target.exists():
                if not overwrite or target.samefile(source):
                    skipped.append(target)
                    continue

            shutil.copy2(source, target)
            if linux:
                target.chmod(target.stat().st_mode | stat.S_IXUSR)
            copied.append(target)

        return copied, skipped


install_scripts = ScriptInstaller.install_scripts


def main(argv: Optional[Sequence[str]] = None) -> int:
    """`fdmnes_util` 管理コマンドを実行する。

    Args:
        argv: コマンド名を除いた引数列。省略時はコマンドライン引数を使う。

    Returns:
        int: 正常終了時は0。
    """
    parser = argparse.ArgumentParser(
        prog="fdmnes_util",
        description="FDMNES Python library example-script installer",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    install_parser = subcommands.add_parser("install", help="Copy or list bundled files")
    install_parser.add_argument(
        "resource",
        nargs="?",
        default="script",
        metavar="script|example|list|NAME",
        help=(
            "Copy scripts (default), copy calculation examples, list scripts, "
            "or give a name without .py"
        ),
    )
    install_parser.add_argument(
        "action",
        nargs="?",
        choices=["list"],
        help="Use 'script list' as another way to list scripts",
    )
    install_parser.add_argument(
        "--directory",
        "-d",
        type=Path,
        default=Path.cwd(),
        help="Destination directory (default: current directory)",
    )
    install_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files with the bundled examples",
    )
    args = parser.parse_args(argv)

    if args.action == "list" and args.resource != "script":
        install_parser.error("The second argument 'list' requires 'script'")

    if args.resource == "list" or args.action == "list":
        try:
            scripts = ScriptInstaller.list_scripts()
        except FileNotFoundError as error:
            install_parser.error(str(error))
        heading = "スクリプト名"
        # 見出しの日本語は全角、配布スクリプト名は半角。
        heading_width = 2 * len(heading)
        name_width = max(heading_width, *(len(name) for name, _ in scripts))
        print(f"{heading}{' ' * (name_width - heading_width + 2)}説明")
        print(f"{'-' * name_width}  {'-' * 34}")
        for name, summary in scripts:
            print(f"{name:<{name_width}}  {summary}")
        return 0

    try:
        if args.resource == "example":
            copied, skipped = ScriptInstaller.install_examples(
                args.directory,
                overwrite=args.force,
            )
        else:
            name = None
            if args.resource != "script":
                name = args.resource
            copied, skipped = ScriptInstaller.install_scripts(
                args.directory,
                overwrite=args.force,
                name=name,
            )
    except (FileNotFoundError, NotADirectoryError) as error:
        install_parser.error(str(error))
    for path in copied:
        print(f"Installed: {path}")
    for path in skipped:
        print(f"Skipped (already exists): {path}")
    print(f"Installed {len(copied)} script(s), skipped {len(skipped)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
