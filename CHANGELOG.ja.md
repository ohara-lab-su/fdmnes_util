# 変更履歴

[![lang-en](https://img.shields.io/badge/lang-en-red.svg)](CHANGELOG.md)
[![lang-ja](https://img.shields.io/badge/lang-ja-yellow.svg)](CHANGELOG.ja.md)
[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Ffdmnes_util-181717?logo=github)](https://github.com/ohara-lab-su/fdmnes_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/fdmnes_util/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

変更履歴は日本語版を正本とし、英語版をその内容に揃えます。

## v0.1.24 (2027-01-02)

- FdmStructure.render() が格子長・格子角・分率座標を小数点以下4桁で丸めていた問題を修正しました。出力を読み戻すと元の数値が復元されます。既存の入力ファイルは自動更新されません。

## v0.1.23 (2026-12-31)

- XAS と LDOS の表示で、光子エネルギー軸、フェルミ準位をゼロにした軸、指定位置に置く軸を選べます。配布スクリプト3本でも曲線と目印の位置を共通の処理で決めます。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `average_sites()` は独立サイト数と等価原子の総数を確認して多重度平均を求めます。`on_grid()` と `compare_transitions()` では `named=True` で曲線を名前で取得できます。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `windowed_spectra()` で複数の曲線の表示区間をそろえ、`save_figure()` で同じ図を閉じずに保存できます。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.22 (2026-12-31)

- `AnalyzeFdmXasLdos` で、同じ計算の畳み込み前後の XAS と吸収原子・近接原子の
  LDOS を取得できます。元のエネルギー格子を保つ方法と、指定した格子に補間する方法を選べます。
  <!-- K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `compare_transitions()` は双極子だけの計算と四重極を含む計算の入力条件、多重度、
  実行記録を照合し、補間前の格子で遷移項を検証します。`compare_convolutions()` で
  有限差分法と Green 法の畳み込み結果も比較できます。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- 配布スクリプト4本で、エネルギー基準の変換、SD の列を照合した平均、XAS と LDOS の
  読み出しを共通化し、生 XAS の再読み込みを減らしました。`PlotFdmXasLdos` で
  表示区間と縦軸の評価区間を分け、複数の図の縦軸をそろえられます。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.21 (2026-12-31)

- 2026年11月5日版の計算ログから、実際の計算法、エネルギー条件、偏光別の吸収強度を読み取れるようにしました。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `AnalyzeFdmXas.transition_terms()` で双極子項、干渉項、四重極項の和を畳み込み前の全吸収と照合し、吸収原子あたりの各項を取得できます。双極子だけの計算とも照合できます。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `FdmInp.get_dpos()` で吸収原子の変位を読み、`FdmBav.select_ldos_shell()` で元素と距離から近接原子を選べます。`AnalyzeFdmXas.average()` は同じ格子のエネルギーと強度の配列を組にした入力にも対応します。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.20 (2026-12-31)

- 試料ごとに編集する `fdXAS_LDOS.py` を配布スクリプトに追加しました。畳み込み前後の XANES と吸収原子の p-LDOS を1枚に描き、PNG を保存して表示します。
- 2026年形式の単一サイト計算で、BAV の原子対応表と SD ファイルを照合し、欠落、余分なファイル、空ファイルを検出できるようにしました。計算例は `Density_all` を有効にし、終了記録と SD 出力を確認します。
- 複数パネルの描画、指定区間による縦軸の設定、吸収原子あたりの強度換算を追加しました。各スクリプトから SD の形式選択、エネルギー基準の変換、構造出力の共通処理を呼び出します。

## v0.1.19 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.18 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.17 (2026-12-22)

- Python ファイルを直接実行するときに、`python` で選ばれた Python を使う。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.1.16 (2026-12-22)

- パッケージの `__version__` と `version.py` の `version()` で、
  インストールした配布物の版を取得できる。版番号は pyproject.toml で管理する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.1.15（2026-12-18）

### 型注釈の修正

- 計算入力、BAV 解析、構造ファイル、結果ファイルの整理、CLI で使う型注釈を
  `typing` の表記に揃えました。`FdmBav.select_reader()` の戻り値の型では、
  版ごとのリーダークラスを前方参照で示します。
- v0.1.13 から引数の渡し方、戻り値、ファイル形式に変更はありません。
  Python の対応範囲は引き続き 3.10 以上です。

## v0.1.13（2026-12-07）

### 変更

- `FdmInp.set_green()` を引数なしに変更しました。多重散乱法を選ぶ場合に呼び出します。新規入力で通常の有限差分法を使う場合は、この呼び出しを省きます。保存済み入力を編集して `Green` を除く場合は `remove_block("Green")` を使います。
- 同梱のルチル TiO₂ 入力作成例は通常の有限差分法を既定とし、多重散乱法を選ぶための `set_green()` をコメント付きで残しました。
- 入出力と実行ログを扱う処理を整理しました。コマンド引数の解決や、解析・描画に使うデータの選択処理も明確にしました。

## v0.1.12（2026-12-05）

### 追加

- `FdmInp.set_dpos(dx, dy, dz)` を追加しました。2026形式の入力で、吸収原子の変位の3成分（Å）を `Dpos` に設定し、`Absorber` と `Crystal` または `Molecule` を保持します。
- `fdmnes_util install example` でルチル TiO₂ の入力作成・実行例をコピーできます。

### ドキュメント

- README、Pages の利用ガイド・API リファレンス・トラブルシューティングを日英で更新し、ルチル TiO₂ の入力作成例にコメント付きの変位設定を追加しました。

## v0.1.11（2026-12-04）

### バグ修正

- ルチル TiO₂ の実行例は、固定の `R7A.inp` を選ぶ代わりに、`make_input.py` の現在の設定で入力を作り直します。作成側は同名の入力を上書きし、そのパスを返します。実行側は選んだパスを表示して `FdmRun` に渡します。保存済みの入力を使う場合は、実行スクリプト内のコメントで切り替えられます。
- 日英の Pages 利用ガイドで、Sphinx が解決できない見出しアンカーへのリンクを、API リファレンスへの文書リンクに修正しました。

### ドキュメント

- 日英の README、Pages 利用ガイドとスクリプトガイドに、実行時の入力再生成、上書き、保存済み入力への切り替えを記載しました。

## v0.1.10（2026-12-04）

### 追加

- 吸収元素と遷移を設定する `set_z_absorber()`、`set_quadrupole()`、サイト別スペクトルと内殻正孔モデルを切り替える `set_allsite()`、`set_nonexc()` を追加しました。
- 自己無撞着計算の `set_scf()`、`set_scf_exc()`、`set_r_self()`、`set_n_self()`、`set_p_self()`、`set_delta_e_conv()`、有限差分格子の `set_adimp()`、偏光の `set_polarize()`、光子エネルギー出力の `set_energpho()` を追加しました。
- 状態密度と出力ヘッダーの `set_density()`、`set_density_all()`、`set_density_comp()`、`set_lmax_dosout()`、`set_header()` と、幅付けの `set_gamma_hole()`、`set_gaussian()`、`set_ecent()`、`set_elarg()`、`set_gamma_max()` を追加しました。

### ドキュメントと使用例

- `FdmInp` の docstring、日英 README、利用ガイドと API リファレンスに、各設定の使い方を記載しました。ルチル TiO₂ の POSCAR から入力を作成する `example/make_input.py` と、保存済み入力を実行する `example/run_fdmnes.py` を追加しました。

## v0.1.9（2026-11-23）

### バグ修正

- Python から FDMNES の計算入力を組み立てる際に、エネルギー格子、吸収端、吸収サイト、出力接頭辞を、それぞれ専用のメソッドで設定できるようにしました。README と同梱の計算例も専用メソッドを使う形に揃えました。
- README に入力編集メソッドの使い分けを記載しました。結晶や分子の構造節には `set_structure()` を使い、専用メソッドが用意されていない項目には `set_keyword()` でキーワードとデータ行を指定します。
- README に SAE 由来のスクリプト命名規則を記載しました。大文字の `FD` はそのまま使えるコマンド、小文字の `fd` は試料や解析条件に合わせて編集するスクリプトです。小口先生の HiLAPW の支援ツールに倣った経緯と、Python への移行で処理を再利用できる形にした経緯も説明しました。

### ドキュメント

- 日英の README と利用ガイドで、新規入力は `FdmInp(None, format_year=2026)` から組み立てる例に揃えました。保存時に終端の `End` が自動で補われることと、`from_text()` は入力本文をすでに文字列で持っている場合に使うことを明記しました。

## v0.1.8（2026-11-23）

### バグ修正

- FDMNES 本体の標準出力を実行中に画面へ表示し、同じ内容を作業ディレクトリの `fdmnes-*.log` に保存します。

## v0.1.7（2026-11-23）

### バグ修正

- 引数なしの `./FDrun.py` は、カレントディレクトリにある `fdmfile.txt` をそのまま使います。一覧がなければ、起動前にエラーを返します。
- `./FDrun.py Cu_inp.txt` のように入力名を指定した場合だけ、カレントの `fdmfile.txt` にその入力を1件登録して FDMNES を起動します。一覧があれば書き換え、なければ作成します。`fdmfile.txt` は実行後も残ります。
- FDMNES 本体の標準出力と標準エラーを呼び出し元に直接流します。計算結果ファイルは本体が `Filout` に従って書き出し、相対パスは `fdmfile.txt` のある作業ディレクトリを基準とします。`FdmRun` が実行時に書くファイルは `fdmfile.txt` だけです。
- `FdmRun.run()` と `run_fdmfile()` は本体の終了結果を `subprocess.CompletedProcess` で返します。`run_inputs()` は各実行の終了結果を入力順に返します。

## v0.1.6（2026-11-23）

### バグ修正

- `FDrun.py` で計算中の標準出力が表示されない問題を修正しました。本体の標準出力を実行中に画面に表示し、同じ内容を `fdmnes-*.log` に保存します。

## v0.1.5（2026-11-23）

### バグ修正

- Linux でコピーしたスクリプトを直接実行できるよう、`fdmnes_util install` が所有者の実行権限を付けるようにしました。
- `FDrun.py` の使用例を `./FDrun.py Cu_inp.txt` に修正し、位置引数で指定した入力を実行時の `fdmfile.txt` に1件だけ登録することを明記しました。

## v0.1.4（2026-11-23）

### バグ修正

- `install script list` と `install list` で説明の開始位置が揃わない問題を修正しました。スクリプト名と短い日本語の説明を2列に揃え、1本につき1行で表示します。

## v0.1.3（2026-11-23）

### バグ修正

- `fdmnes_util install script list` が引数エラーになる問題を修正しました。`install list` と同じ一覧を表示します。
- ハイフン付きの `fdmnes-util` でも実行できるようにコマンド登録を修正しました。`fdmnes_util` と同じ操作を使えます。

## v0.1.2（2026-11-23）

### 計算の実行

- `FdmRun.run()` は既定の `inp.txt` を1件だけ実行します。`run("Cu.inp")` のように入力名も指定できます。入力が存在しない場合は起動前にエラーを返します。Python が入力1件の `fdmfile.txt` を一時的に用意し、終了時に元の状態へ戻します。
- 既存の一覧を使う場合は `FdmRun.run_fdmfile()`、コマンドでは `FDrun.py --fdmfile` を明示します。一覧に記載された入力の存在を確認し、一覧をそのまま使って本体を起動します。
- `FdmRun.run_inputs()` は Python 側で入力順を管理し、入力ごとに FDMNES を起動します。戻り値は実行順のログパスのリストです。制限時間は一連の実行全体に適用します。

### 使用例と配布ファイル

- `fdmnes_util install` と `install script` は全サンプルをカレントディレクトリにコピーします。`install FDplot_XAS` のようにスクリプト名で1本を指定できます。`install list` は個別指定に使う名前と日本語の説明を1行ずつ表示します。
- `FDrun.py` と `FDmanual_examples.py` の冒頭に、入力名を指定する例、既存一覧を使う例、入力を保存してから実行する例、POSCAR からの入力作成例を追加しました。日英の利用ガイドも実行方法に合わせて更新しました。 [使い方](docs/ja/usage.md)
- v0.1.1 タグ以降にリポジトリへ追加された Apache License 2.0 の `LICENSE` を収録しています。

## v0.1.1（2026-11-22）

### 入力の準備と順次実行

- `FdmInp` から2026年形式の `*.inp` を作成・編集できます。`from_text()` で入力本文を開き、`from_poscar()` では `vasp_util` と `FdmStructure` で POSCAR の構造を取り込みます。キーワードブロックの追加・置換・削除や、切替エネルギーごとの計算半径の指定ができ、`save()` で保存します。読み込み形式の既定は2016年のままです。
- `FdmRun.run_inputs()` は Python で指定した順に複数の入力を実行します。一時的に使った `fdmfile.txt` は、終了時に以前の内容へ戻します。マニュアルの FCC 銅・磁鉄鉱・FeO₆ と POSCAR からの入力作成を例示する `FDmanual_examples.py` を収録しました。 [使い方](docs/ja/usage.md)
- v0.1.0 の変更履歴で案内した `FDrun.py`、`FDconv_sites.py`、`FDplot_SD.py`、`FDplot_SCF.py` を配布対象に収録しました。これらのスクリプトは v0.1.0 タグに含まれていませんでした。

### スクリプトの共通処理とドキュメント

- `FDmakeCconvAllsite.py` が使う `FdmConvolutionInputs` を `fdmnes_util.util.site_convolution_job_preparer.SiteConvolutionJobPreparer` に移し、改名しました。番号付きの生 XAS からサイト別の `conv_N.inp` と `fdmfile.txt` をまとめて準備します。
- `DosPlotSample` は `fdmnes_util.util.dos_plot_workflow.DosPlotWorkflow` に、`FdmResultFiles` は `fdmnes_util.util.result_file_operations.ResultFileOperations` に移し、改名しました。前者は LDOS・PDOS 描画の準備、後者は計算結果の一括整理を担当します。各コマンドの呼び出し先を更新しました。
- クラスとモジュールの docstring を日本語で整え、対応する入力・出力ファイルの名前やパターンを明記しました。日英の API リファレンスとコマンド監査表を更新しました。 [API リファレンス](docs/ja/manual_reference.md) · [コマンド監査表](scripts/COMMAND_AUDIT.md)

## v0.1.0（2026-11-22）

FDMNES の暫定的な順次実行機能と、2026年11月5日版で確認した入出力形式への対応を追加しました。

### 計算の実行（暫定・順次実行）

- `FdmRun.run()` は、指定した入力1件または作業フォルダの `fdmfile.txt` にあるジョブを、FDMNES 本体で実行します。一覧がなければ `read_pdb.inp` を使います。ジョブ一覧を使う場合の実行順は一覧の記載順です。`FdmRun` による同じ作業フォルダでの同時起動を防ぎます。
- 標準出力と標準エラーを実行ごとのログに保存します。時間制限を指定でき、終了コードが非ゼロの場合や本体が `STOP` を報告した場合はエラーを返します。入力1件の実行で `fdmfile.txt` を一時的に差し替えた場合は、終了時に元の内容を復元します。

### 2026年版の入出力

- **BAV**。改訂行が2026年11月5日版と一致する場合に `FdmBav2026` を選びます。`FdmBav.get_scf_history()` でサイクル番号と全エネルギー（eV）の組を取得でき、未記録のエネルギーは `None` で表します。従来の `get_n_scf_loop()` と `get_scf_toten()` でも同版の記録を取得できます。
- **SD**。`FdmSd` は列名から複素球面調和関数の射影や f 軌道列を検出し、`FdmSd2026` に委譲します。`format_year=2026` でも選択できます。通常の列構成には従来の2016・2020リーダーを使います。
- **計算入力**。`FdmInp` の既定は従来の実装を移した `FdmInp2016` です。`format_year=2026` を指定すると、複数の吸収サイトと畳み込みの各入力ファイル・重み・シフト・カットオフを取得できます。また、`Density_comp` と `Lmax_DOSout` を指定して計算入力を生成できます。
- **畳み込み XAS**。`FdmInp.write_convolution()` は重みとシフトを指定した複数サイトの畳み込み入力を生成し、`E_step_conv` で出力間隔、`Per_atom` で吸収原子一個あたりの強度を指定できます。`FdmConv` は `Header` が書いた2026年11月5日版の改訂行を検出すると `FdmConv2026` を選び、吸収端・畳み込み条件・シフトを読み取ります。通常の出力は `FdmConv2016` が読みます。

### 実行例と検証

- 2026年版の実行例は `FDrun.py`（本体の起動）、`FDconv_sites.py`（畳み込み入力の生成）、`FDplot_SD.py`（軌道射影の描画）、`FDplot_SCF.py`（SCF 全エネルギーの描画）です。日英の利用ガイドと API リファレンスを更新しました。[使い方](docs/ja/usage.md) · [スクリプトガイド](docs/ja/scripts.md)
- 2026年版本体で Au の f 軌道の射影値を出力列と照合し、Fe の2サイト畳み込みで 0.25 eV 刻みの出力と、`Per_atom` 指定時に強度が合計の半分になることを確認しました。2026年11月5日版以外の2022年以降の BAV 改訂日は自動選択の対象外です。

## v0.0.1（2026-11-22）

v0.0.0 のバグ修正版です。クラス化の際に書き換えた処理を SAE 原本と照合し、原本のコードやコメントを再利用できる箇所を復元しました。読み取りと描画の不具合は、実ファイルの値や書式を根拠に修正しました。

### 読み取り・書き出しの修正

- BAV は `FDMNES II program` と、年の末尾が切れた2016年9月1日版の見出しを認識します。複数のクラスタ座標表や結晶基底の変換行列がある場合は、SAE と同じく最後の表を採用します。
- `FdmSd(..., format_year=None)` は SD 自身の列名で2016形式と2020形式を選びます。BAV の改訂年から誤判定していた2019年 Cu の出力を読めます。2016形式は SAE の列配置に従って列数を検査します。2021年・2026年 Ni で確認した31列の磁性形式では、上下スピンの軌道列と、両スピン共通の `total`・`Int(total)` を読みます。対応する描画コマンドでは `--year` の省略と2016・2020の明示指定を利用できます。
- `FdmInp` は `File_out` などを `Filout` として認識し、`Filout`・`Absorber`・`Conv_out`・`Calculation` が繰り返された場合は最後の定義を使います。`get_calculation()` と `get_conv_out()` はファイル名を返します。`Calculation` 行の重みやシフトはファイル名に含めません。
- 生 XAS の見出しにある `E_edge` と `Z` を項目名で読み取ります。平均 XAS、光子エネルギーに変換したスペクトル、XYZ、`fdmfile.txt` の見出し・空行・固定幅などを SAE の書式に合わせました。

### 構造処理と公開 API の整理

- 結晶・分子の組み立て、FDMNES 構造節の書き出し、POSCAR 出力用の構造変換を `FdmStructure` に集約しました。`StructureConversion` の `fdm_to_atoms()` と `poscar_to_atoms()` は `FdmStructure` に移動しました。汎用読み取りの `other_to_atoms()` 相当は ASE の `ase.io.read()` を使います。
- `VaspPoscarFile` を廃止し、`FDvasp2fdm.py` は外部の `vasp_util.vasp_poscar.VaspPoscar` を直接使います。SAE の位置引数と `--ipput` を復元し、`-i` と `--input` も引き続き使えます。
- `AnalyzeFdmLog(...).positions()` は年別 BAV リーダーの `get_atoms_index_j()` と `get_position()` に置き換えました。年別リーダーの共通処理は一か所にまとめ、既存の公開メソッド名を維持しました。`FdmXyz.render()` と `FdmXyz.write()` は標準 XYZ の読み取りと同じ `fdmnes_util.xyz.Xyz` に統合しました。

### 描画コマンドの互換性修正

- XAS・LDOS・PDOS の例で、SAE のパネル配置、曲線、凡例、フェルミ準位の縦線を復元しました。`fdLDOS.py` は計算入力、サイト番号、軌道番号の指定を受け付け、既定でサイト1の p-LDOS を描きます。`fdLDOS_color.py` は占有側の塗り分けを多段 LDOS・TDOS・XAS と組み合わせられます。
- `fdLDOS0_specified.py` は入力省略時に原本どおり Pd6 の5サイトを合計して6で割ります。`fdMulti_3.py` と `fdPDOS_XAS_av.py` は入力省略時に原本の試料パスを使います。`fdPDOS_XAS_av.py` のフェルミ準位の縦線は表示軸の基準に合わせます。
- `FDplot_XASs.py` と `fdLDOSmulti.py` は保存先の指定を省略すると、SAE と同じ EPS・PDF・PNG を出力します。同じ図を複数形式で保存する処理は図を再利用します。
- `FDplot_XAS_LDOS.py` は位置引数で計算入力を指定できます。入力指定を省略すると `fdmfile.txt` の先頭ジョブを使い、`fdmfile.txt` がない場合は `read_pdb.inp` を使います。

### 検証と既知の制限

- 配布スクリプト28本を起動し、26本の予定した出力・操作と、歴史的な BUG 版2本の変換を行わない終了を確認しました。Fe の XYZ と畳み込みジョブファイルは SAE 原本とバイト単位で一致しました。主要 XAS・LDOS・PDOS の3コマンドでは、比較した8パネルの配置、10本の曲線、フェルミ準位の位置が一致しました。pytest は134件通過し、Sphinx は日英とサイトルートの3版をビルドできました。各コマンドの差と検証範囲は[コマンド監査表](scripts/COMMAND_AUDIT.md)を参照してください。
- 2022年以降の BAV の自動選択と、2021年・2026年の実出力で確認した SCF の履歴形式は未対応です。`Absorber` や `Calculation` の単値 getter は一つのブロックから複数値を返しません。詳細は[開発引き継ぎ書](FDMNES_CODEX_HANDOFF.ja.md)を参照してください。
- 日英の API リファレンスとスクリプト説明を更新しました。旧作業記録 `.PROGRESS/` は Git の追跡対象から外しました。

## v0.0.0（2026-11-21）

初版。Structural Analysis Environment（SAE）のFDMNES関連プログラムを、Python 3.10以降で使えるクラスライブラリと編集用サンプルに再構成しました。

- `FdmInp` と `Fdmfile` で計算入力とジョブ一覧を扱い、BAV、SD、生・畳み込みXASにはファイル形式ごとのクラスを用意しました。BAVとSDは2016形式と2020形式のリーダーを分け、SDは形式を明示して選択します。
- XASの吸収端・フェルミ準位を基準としたエネルギー変換、複数計算のXAS・PDOSの平均化、XAS・LDOS・PDOSの描画をライブラリにまとめました。Athenaの実験スペクトルとの比較や、サイト別の畳み込み入力の生成にも対応しました。
- CIF・PDB・XYZ・VASP POSCARとFDMNESの構造を扱う変換サンプルを収録しました。VASP POSCARの読み込みには別パッケージの `vasp_util`、CIFの読み込みやPOSCARの書き出しにはASEを利用します。
- SAEの `FD*` / `fd*` に対応する28本の編集用サンプルを収録しました。`fdmnes_util install script` で作業ディレクトリへコピーできます。元のスクリプトにある各オプションや出力の再現状況は[コマンド監査表](scripts/COMMAND_AUDIT.md)に記録しています。
- 日英の利用ガイド、スクリプトの実行例、手書きAPIリファレンス、Sphinxによる自動生成APIを整備しました。[日本語README](README.ja.md)
