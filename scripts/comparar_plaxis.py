"""
Compara os ensaios do PLAXIS SoilTest (plaxis_soiltest/casos) com a referência Python e com
os estudos anteriores do projeto. Gera figuras, resumo_plaxis.csv e relatorio_plaxis.md.

    python comparar_plaxis.py
"""
from __future__ import annotations

import csv
import glob
import json
import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import mcc_cu  # noqa: E402

SAIDA = os.path.join(RAIZ, "plaxis_soiltest")
with open(os.path.join(RAIZ, "plaxis", "config_soiltest.json"), encoding="utf-8") as _f:
    CFG = json.load(_f)
FIG = os.path.join(RAIZ, "figuras")

# referências dos outros estudos do projeto (Python, implementação própria) (ver docs do projeto Artigo Dados)
REF_MODELOS_NA = {  # resultados-cu-modelos-constitutivos: (su/p'0, Af), CIU NA
    "MC": (0.492, 0.333), "HS": (0.345, 0.697), "HSsmall": (0.345, 0.697), "MCC": (0.283, 1.087)}
REF_SKEMPTON_B090 = {  # resultados-skempton-b: Su(0,90)/Su(1), du_f(0,90)/du_f(1)
    ("MC", 1): (1.034, 0.93), ("MCC", 1): (1.014, 0.99), ("MCC", 8): (0.994, 0.56)}

COR_OCR = {1: "#e8590c", 2: "#8a8a8a", 4: "#7fb0ec", 8: "#1566d1"}
COR_MOD = {"MCC": "#1566d1", "MC": "#f47230", "HS": "#00b894", "HSsmall": "#6a4ce2", "SSC": "#ee7fac"}
MK_MOD = {"MCC": "o", "MC": "s", "HS": "^", "HSsmall": "v", "SSC": "D"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e7e7e7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": "#c2c2c2",
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False})


def estilo(ax, titulo=None):
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    if titulo:
        ax.set_title(titulo, loc="left", fontweight="bold", color=INK)


# ------------------------------------------------------------------ leitura e normalização
def carregar():
    casos = []
    for js in sorted(glob.glob(os.path.join(SAIDA, "casos", "*.json"))):
        with open(js, encoding="utf-8") as f:
            c = json.load(f)
        if c.get("status") != "ok":
            continue
        c["params"] = CFG["modelos"][c["mkey"]]
        with open(js[:-5] + ".csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        c["raw"] = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
        casos.append(c)
    return casos


def normalizar(c):
    r = c["raw"]
    c["ea"], c["q"], c["p"] = r["eps_a_pct"], r["q_sinal_kPa"], r["p_kPa"]
    c["du"] = r["du_kPa"] - r["du_kPa"][0]
    q = c["q"]
    i_pk = int(np.argmax(q))
    c["q0"] = q[0]
    c["su_pico"] = q[i_pk] / 2
    c["su_fim"] = q[-1] / 2
    c["du_f"] = c["du"][-1]
    c["Af"] = c["du_f"] / (q[-1] - q[0]) if abs(q[-1] - q[0]) > 1e-9 else float("nan")
    c["pf"] = c["p"][-1]
    return c


def referencia_mcc(c):
    mp = c["params"]["valores"]
    return mcc_cu.simular(c["OCR"], lam=mp["lambda"], kap=mp["kappa"], M=mp["M"], nu=mp["nuur"],
                          pc0=c["pc_iso"], v_pc=c["params"]["v_pc"], ea_max=max(20.0, float(c["ea"][-1])))


# ------------------------------------------------------------------ análises
def analisar(casos):
    linhas = []
    for c in casos:
        L = dict(id=c["id"], bloco=c["bloco"], modelo=c["modelo"], mkey=c["mkey"], adens=c["adens"],
                 OCR=c["OCR"], p0=round(c["p0"], 3), sigp_aplicada=c.get("sigp_aplicada"),
                 su_pico_p0=c["su_pico"] / c["p0"], su_pico_sv0=c["su_pico"] / c["sigv0"], su_fim_p0=c["su_fim"] / c["p0"], du_f=c["du_f"],
                 Af=c["Af"], pf_p0=c["pf"] / c["p0"], ea_fim=float(c["ea"][-1]))
        if c["modelo"] == "MCC" and c["adens"] == "iso":
            mp = c["params"]["valores"]
            R = referencia_mcc(c)
            c["ref"] = R
            su_ref = R["q"][-1] / 2
            L["su_fim_python_p0"] = su_ref / c["p0"]
            L["erro_su_pct"] = 100 * (c["su_fim"] - su_ref) / su_ref
            L["du_f_python"] = R["du"][-1]
            L["erro_du_kPa"] = c["du_f"] - R["du"][-1]
            L["OCR_equivalente"] = mcc_cu.ocr_equivalente(c["su_fim"] / c["p0"], mp["lambda"], mp["kappa"], mp["M"])
        linhas.append(L)
    # efeito do B (bloco D): razão contra o B mais alto de cada (modelo, OCR)
    grupos = {}
    for c, L in zip(casos, linhas):
        if c["bloco"] == "D":
            grupos.setdefault((c["modelo"], c["OCR"]), []).append((c, L))
    for (mod, ocr), itens in grupos.items():
        base = max(itens, key=lambda t: t[0]["B"])[0]
        for c, L in itens:
            L["Su_sobre_SuB1"] = c["su_pico"] / base["su_pico"]
            L["du_sobre_duB1"] = c["du_f"] / base["du_f"] if abs(base["du_f"]) > 1e-9 else float("nan")
    return linhas


# ------------------------------------------------------------------ figuras
def fig_A(casos):
    A = [c for c in casos if c["bloco"] == "A"]
    if not A:
        return None
    fig, axs = plt.subplots(2, 2, figsize=(13, 10))
    axC, axM, axQ, axU = axs.ravel()
    M = A[0]["params"]["valores"]["M"]
    sphi = 3 * M / (6 + M)
    xmax = max(c["pc_iso"] for c in A) * 1.3
    axC.plot([0, xmax], [0, M * xmax], color=INK, lw=1.3, label=f"CSL (M = {M:.2f})")
    axM.plot([0, xmax], [0, sphi * xmax], color=INK, lw=1.3, label="Kf = CSL")
    for c in sorted(A, key=lambda c: c["OCR"]):
        cor = COR_OCR.get(int(c["OCR"]), MUTED)
        R = c["ref"]
        sR, tR = mcc_cu.to_mit(R["p"], R["q"])
        sP, tP = mcc_cu.to_mit(c["p"], c["q"])
        lab = f"OCR {c['OCR']:g}"
        axC.plot(R["p"], R["q"], color=cor, lw=2.2, label=f"{lab} Python")
        axC.plot(c["p"], c["q"], ls="none", marker="o", ms=4, mfc="white", mec=cor, mew=1.3,
                 markevery=max(1, len(c["p"]) // 25), label=f"{lab} PLAXIS")
        axM.plot(sR, tR, color=cor, lw=2.2)
        axM.plot(sP, tP, ls="none", marker="o", ms=4, mfc="white", mec=cor, mew=1.3,
                 markevery=max(1, len(sP) // 25))
        axQ.plot(R["ea"], R["q"], color=cor, lw=2.2, label=lab)
        axQ.plot(c["ea"], c["q"], ls="none", marker="o", ms=4, mfc="white", mec=cor, mew=1.3,
                 markevery=max(1, len(c["ea"]) // 25))
        axU.plot(R["ea"], R["du"], color=cor, lw=2.2, label=lab)
        axU.plot(c["ea"], c["du"], ls="none", marker="o", ms=4, mfc="white", mec=cor, mew=1.3,
                 markevery=max(1, len(c["ea"]) // 25))
    estilo(axC, "Cambridge  p' × q"); axC.set_xlabel("p' (kPa)"); axC.set_ylabel("q (kPa)")
    estilo(axM, "MIT (Lambe)  s' × t"); axM.set_xlabel("s' (kPa)"); axM.set_ylabel("t (kPa)")
    estilo(axQ, "q × εa"); axQ.set_xlabel("εa (%)"); axQ.set_ylabel("q (kPa)")
    estilo(axU, "Δu × εa"); axU.set_xlabel("εa (%)"); axU.set_ylabel("Δu (kPa)")
    axU.axhline(0, color="#c2c2c2", lw=1)
    qtop = max(float(np.max(c["q"])) for c in A) * 1.25
    axC.set_xlim(0, xmax * 0.8); axC.set_ylim(0, qtop)
    axM.set_xlim(0, xmax * 0.8); axM.set_ylim(0, qtop / 2)
    axC.legend(fontsize=7.5, frameon=False, ncol=2, loc="upper left")
    axQ.legend(fontsize=8, frameon=False, loc="lower right")
    fig.suptitle("Bloco A — MCC CIU: Python (linha) × PLAXIS SoilTest (círculos)", x=0.01, ha="left",
                 fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    arq = os.path.join(FIG, "plaxis_A_python_x_plaxis.png")
    fig.savefig(arq, dpi=160); plt.close(fig)
    return arq


def fig_B(casos):
    A = {c["OCR"]: c for c in casos if c["bloco"] == "A"}
    B = {c["OCR"]: c for c in casos if c["bloco"] == "B"}
    if not B:
        return None
    fig, ax = plt.subplots(figsize=(9, 6.5))
    c0 = next(iter(B.values()))
    M = c0["params"]["valores"]["M"]; sphi = 3 * M / (6 + M); phi = math.asin(sphi)
    xmax = 520
    ax.plot([0, xmax], [0, sphi * xmax], color=INK, lw=1.3, label="Kf (compressão)")
    k0nc = 1 - sphi
    ax.plot([0, xmax], [0, -(1 - k0nc) / (1 + k0nc) * xmax], color=MUTED, lw=1, ls=":", label="linha K0nc")
    for ocr in sorted(B):
        cor = COR_OCR.get(int(ocr), MUTED)
        s, t = mcc_cu.to_mit(B[ocr]["p"], B[ocr]["q"])
        ax.plot(s, t, color=cor, lw=2, ls="--", label=f"OCR {ocr:g} CK0U")
        if ocr in A:
            s, t = mcc_cu.to_mit(A[ocr]["p"], A[ocr]["q"])
            ax.plot(s, t, color=cor, lw=2, label=f"OCR {ocr:g} CIU")
    ax.axhline(0, color="#c2c2c2", lw=1)
    estilo(ax, "MCC no PLAXIS: CIU (cheia) × CK0U (tracejada) — espaço MIT (Lambe)")
    ax.set_xlabel("s' (kPa)"); ax.set_ylabel("t (kPa)  (t = (σ'v − σ'h)/2)")
    ax.legend(fontsize=8, frameon=False, ncol=2)
    fig.tight_layout()
    arq = os.path.join(FIG, "plaxis_B_CIU_x_CK0U.png")
    fig.savefig(arq, dpi=160); plt.close(fig)
    return arq


def fig_C(casos, linhas):
    C = [L for L in linhas if L["bloco"] in ("A", "B", "C")]
    if not any(L["bloco"] == "C" for L in C):
        return None
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.5))
    for mod in ["MCC", "MC", "HS", "HSsmall"]:
        for adens, ls in (("iso", "-"), ("k0", "--")):
            pts = sorted([L for L in C if L["modelo"] == mod and L["adens"] == adens], key=lambda L: L["OCR"])
            if not pts:
                continue
            x = [L["OCR"] for L in pts]
            kw = dict(color=COR_MOD[mod], ls=ls, marker=MK_MOD[mod], ms=6, lw=1.8,
                      label=f"{mod} {'CIU' if adens == 'iso' else 'CK0U'}")
            a1.plot(x, [L["su_pico_sv0"] for L in pts], **kw)
            a2.plot(x, [L["Af"] for L in pts], **kw)
    xs = np.geomspace(1, 8, 50)
    a1.plot(xs, 0.22 * xs ** 0.8, color=MUTED, lw=1, ls=":", label="SHANSEP S=0,22, m=0,8")
    for a in (a1, a2):
        a.set_xscale("log"); a.set_xticks([1, 2, 4, 8]); a.set_xticklabels(["1", "2", "4", "8"])
        a.minorticks_off()
        a.set_xlabel("OCR")
    a1.set_yscale("log"); a1.set_ylabel("su/σ'v0 (pico)")
    a2.axhline(0, color="#c2c2c2", lw=1); a2.set_ylabel("Af = Δu_f / Δq_f")
    estilo(a1, "Resistência não drenada × OCR"); estilo(a2, "Af × OCR")
    a1.legend(fontsize=7.5, frameon=False, ncol=2)
    fig.suptitle("PLAXIS SoilTest — modelos constitutivos × OCR (cheia: CIU; tracejada: CK0U)", x=0.01,
                 ha="left", fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    arq = os.path.join(FIG, "plaxis_C_modelos_x_OCR.png")
    fig.savefig(arq, dpi=160); plt.close(fig)
    return arq


def fig_D(linhas):
    D = [L for L in linhas if L["bloco"] == "D" and "Su_sobre_SuB1" in L]
    if not D:
        return None
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5))
    for (mod, ocr) in sorted({(L["modelo"], L["OCR"]) for L in D}):
        pts = sorted([L for L in D if L["modelo"] == mod and L["OCR"] == ocr], key=lambda L: L["B"])
        cor = COR_MOD[mod]; ls = "-" if ocr == 1 else "--"
        kw = dict(color=cor, ls=ls, marker=MK_MOD[mod], ms=6, lw=1.8, label=f"{mod} OCR {ocr:g}")
        a1.plot([L["B"] for L in pts], [L["Su_sobre_SuB1"] for L in pts], **kw)
        a2.plot([L["B"] for L in pts], [L["du_sobre_duB1"] for L in pts], **kw)
        ref = REF_SKEMPTON_B090.get((mod, int(ocr)))
        if ref:
            a1.plot(0.90, ref[0], marker="*", ms=13, color=cor, mec="white", ls="none")
            a2.plot(0.90, ref[1], marker="*", ms=13, color=cor, mec="white", ls="none")
    estilo(a1, "Su(B) / Su(B≈1)"); estilo(a2, "Δu_f(B) / Δu_f(B≈1)")
    for a in (a1, a2):
        a.set_xlabel("B de Skempton"); a.axhline(1, color="#c2c2c2", lw=1)
    a1.legend(fontsize=8, frameon=False)
    fig.suptitle("Bloco D — efeito do B no PLAXIS (★ = estudo Python dados-sim-skempton, B = 0,90)", x=0.01,
                 ha="left", fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    arq = os.path.join(FIG, "plaxis_D_efeito_B.png")
    fig.savefig(arq, dpi=160); plt.close(fig)
    return arq


# ------------------------------------------------------------------ relatório
def fmt(x, n=3):
    if x is None:
        return "—"
    if isinstance(x, float):
        return "—" if not math.isfinite(x) else f"{x:.{n}f}"
    return str(x)


def relatorio(linhas, figs):
    os.makedirs(SAIDA, exist_ok=True)
    cols = sorted({k for L in linhas for k in L}, key=lambda k: list(linhas[0].keys()).index(k)
                  if k in linhas[0] else 99)
    with open(os.path.join(SAIDA, "resumo_plaxis.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for L in linhas:
            w.writerow(L)
    out = ["# Conferência PLAXIS SoilTest × Python", ""]
    A = [L for L in linhas if L["bloco"] == "A"]
    if A:
        out += ["## Bloco A — MCC CIU (meta: |erro su| < 2 %)", "",
                "| OCR | su_fim/p'0 PLAXIS | Python | erro su (%) | Δu_f PLAXIS | Python | OCR equivalente | σ'p aplicada |",
                "|---|---|---|---|---|---|---|---|"]
        for L in sorted(A, key=lambda L: L["OCR"]):
            out.append(f"| {L['OCR']:g} | {fmt(L['su_fim_p0'])} | {fmt(L.get('su_fim_python_p0'))} | "
                       f"{fmt(L.get('erro_su_pct'), 2)} | {fmt(L['du_f'], 1)} | {fmt(L.get('du_f_python'), 1)} | "
                       f"{fmt(L.get('OCR_equivalente'), 2)} | {fmt(L.get('sigp_aplicada'), 1)} |")
        out += ["", "OCR equivalente: OCR isotrópico que o PLAXIS efetivamente usou, deduzido do su no estado "
                "crítico. Se ficar longe do nominal, o PLAXIS "
                "interpreta a PreconsolidationPressure do MCC de outro jeito (por exemplo, vertical com K0nc).", ""]
    C = [L for L in linhas if L["bloco"] == "C" and L["OCR"] == 1 and L["adens"] == "iso"]
    if C:
        out += ["## Bloco C — NA CIU contra o estudo CU × modelos constitutivos", "",
                "| Modelo | su/p'0 PLAXIS | Python (estudo) | Af PLAXIS | Python (estudo) |", "|---|---|---|---|---|"]
        for L in C:
            r = REF_MODELOS_NA.get(L["modelo"], (None, None))
            out.append(f"| {L['modelo']} | {fmt(L['su_pico_p0'])} | {fmt(r[0])} | {fmt(L['Af'])} | {fmt(r[1])} |")
        out.append("")
    nok = [L for L in linhas if L["bloco"] in ("B", "C")]
    if nok:
        out += ["## Todos os casos", "", "| Caso | su_pico/σ'v0 | su_pico/p'0 | Af | p'f/p'0 |", "|---|---|---|---|---|"]
        out += [f"| {L['id']} | {fmt(L['su_pico_sv0'])} | {fmt(L['su_pico_p0'])} | {fmt(L['Af'])} | {fmt(L['pf_p0'])} |" for L in nok] + [""]
    out += ["## Figuras", ""] + [f"- {os.path.relpath(f, RAIZ)}" for f in figs if f]
    with open(os.path.join(SAIDA, "relatorio_plaxis.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


def main():
    os.makedirs(FIG, exist_ok=True)
    casos = carregar()
    if not casos:
        print("Nenhum caso concluído em plaxis_soiltest/casos.")
        return 1
    for c in casos:
        normalizar(c)
    linhas = analisar(casos)
    figs = [fig_A(casos), fig_B(casos), fig_C(casos, linhas)]
    relatorio(linhas, figs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
