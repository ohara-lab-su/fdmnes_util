#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""ルチル TiO₂ の Ti K 端 XANES 入力を作成する。"""

from pathlib import Path

from fdmnes_util.fdm_inp import FdmInp


def make_input() -> Path:
    """現在の計算条件で FDMNES 入力を保存する。同名の入力は上書きする。

    Returns:
        Path: 作成または更新した計算入力のパス。
    """
    directory = Path(__file__).resolve().parent
    structure = directory / "rutile-TiO2_Meagher-Lager-1979_25C.vasp"
    # radius = 7.0
    radius = 6.0

    # POSCAR の周期単位胞を Crystal 節として読み込む。
    inp = FdmInp.from_poscar(structure)

    # 出力ファイルの接頭辞。別条件を保存する場合はここを変更する。
    prefix = f"rutile_TiO2_TiK_R{radius:g}A"
    inp.set_filout(prefix)

    # 個別サイトを選ぶ場合は Crystal 内の1始まりの原子行番号を指定し、
    # set_z_absorber() をコメントアウトする。
    # inp.set_absorber(1)

    # 吸収サイト別のスペクトルを出力する場合に使う。
    # inp.set_allsite()

    # Crystal に非等価原子だけを渡す場合は空間群を指定する。
    # inp.set_spgroup(136)

    # 吸収元素は Ti（原子番号 22）。
    inp.set_z_absorber(22)

    # K 端は 1s からの吸収。
    inp.set_edge("K")

    # 吸収原子を中心とするクラスタ半径 [Å]。
    inp.set_radius(radius)

    # 吸収原子だけの変位を調べる場合に、構造節の位置からの変位の3成分 [Å] を指定する。
    # inp.set_dpos(0.0, 0.0, 0.05)

    # 光電子エネルギー [eV]。計算のエネルギー軸での下限、刻み、上限。
    # 15 eV と 35 eV で刻みを切り替える。
    inp.set_range(-10, 0.1, 15, 0.25, 35, 0.5, 80)

    # 全ポテンシャル有限差分法で実空間格子間隔 [Å] を指定する場合に使う。
    # inp.set_adimp(0.20)

    # マフィンティンポテンシャルを使う多重散乱法を選ぶ場合に有効にする。
    # inp.set_green()

    # 単結晶の偏光依存性を調べる場合に使う。
    # 各行は偏光 E と波数ベクトル k の3成分ずつで、E は順に c 軸と b 軸、
    # k はいずれも a 軸に平行。
    # inp.set_polarize(
    #     (0, 0, 1, 1, 0, 0),
    #     (0, 1, 0, 1, 0, 0),
    # )

    # 前吸収端などで四重極寄与を含める場合に使う。
    # inp.set_quadrupole()

    # 内殻正孔を設けない計算と比較する場合に使う。
    # inp.set_nonexc()

    # 自己無撞着ポテンシャルで計算する場合に使う。
    # inp.set_scf()

    # SCF またはフェルミ準位評価用のクラスタ半径 [Å]。
    # inp.set_r_self(5.0)

    # SCF の最大反復回数。
    # inp.set_n_self(60)

    # SCF の電子密度の初期混合係数。
    # inp.set_p_self(0.05)

    # SCF の原子当たりのエネルギー収束閾値 [eV]。
    # inp.set_delta_e_conv(0.01)

    # 内殻励起状態で SCF を行う場合に使う。
    # inp.set_scf_exc()

    # アークタンジェントモデルによる幅付けを有効にする。
    inp.set_convolution()

    # 内殻正孔幅 [eV] を設定する場合の例。
    # inp.set_gamma_hole(1.0)

    # 装置分解能によるガウス幅 [eV] を加える場合の例。
    # inp.set_gaussian(0.5)

    # アークタンジェントモデルの中心エネルギー [eV]。
    # inp.set_ecent(30.0)

    # アークタンジェントモデルで幅が変化するエネルギー幅 [eV]。
    # inp.set_elarg(30.0)

    # 高エネルギー側の最終状態の最大幅 [eV]。
    # inp.set_gamma_max(15.0)

    # スペクトルの出力軸に光子エネルギーを使う場合に指定する。
    # inp.set_energpho()

    # 吸収原子だけに限定する場合は下の set_density_all() と切り替える。
    # inp.set_density()

    # 吸収原子と周囲の原子の LDOS を比較できるように SD を出力する。
    inp.set_density_all()

    # 複素球面調和関数で状態密度を出力する場合に使う。
    # inp.set_density_comp()

    # 状態密度の出力に含める方位量子数の上限。
    # inp.set_lmax_dosout(3)

    # 出力ヘッダーに FDMNES の版と計算日時を記録する場合に使う。
    # inp.set_header()

    # 同名の入力があれば、現在の計算条件で上書きする。
    return inp.save(directory / f"{prefix}.inp", overwrite=True)


if __name__ == "__main__":
    print(make_input())
