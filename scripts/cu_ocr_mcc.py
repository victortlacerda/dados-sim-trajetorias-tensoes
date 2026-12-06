"""
Ensaios CU (compressão triaxial, adensamento isotrópico) com OCR = 1, 2, 4 e 8
pelo Cam Clay Modificado (MCC). Trajetórias de tensões efetivas e totais nos
espaços MIT (Lambe) s'-t e Cambridge p'-q.

Integração exata da condição não drenada (εv = 0):
  - fase elástica: dp' = 0 (trajetória vertical em p'-q)
  - fase plástica: p'c · p'^r = const, r = κ/(λ-κ); q² = M² p' (p'c - p')
Deformação distorcional: dεq = dq/3G + dεq^p, com fluxo associado do MCC.
"""
import numpy as np
import matplotlib.pyplot as plt
import csv

# ---------------- parâmetros ----------------
phi = 25.0                      # φ' de estado crítico (graus)
lam, kap, nu = 0.20, 0.04, 0.30
pc0 = 400.0                     # tensão de pré-adensamento isotrópica (kPa)
v0_NC = 2.6                     # volume específico do corpo de prova NA em p'c0 (só p/ K e G)
OCRs = [1, 2, 4, 8]

sphi = np.sin(np.radians(phi))
M = 6 * sphi / (3 - sphi)
r = kap / (lam - kap)

def simulate(OCR, n=4000):
    p0 = pc0 / OCR
    v = v0_NC + kap * np.log(OCR)           # descarregamento elástico na linha κ
    K = lambda p: v * p / kap
    G = lambda p: 3 * K(p) * (1 - 2 * nu) / (2 * (1 + nu))

    # --- fase elástica: p' constante
    qy = M * p0 * np.sqrt(max(OCR - 1, 0.0))   # q no escoamento
    q_el = np.linspace(0, qy, 400) if qy > 0 else np.array([0.0])
    p_el = np.full_like(q_el, p0)
    e_el = q_el / (3 * G(p0))

    # --- fase plástica: p' vai de p0 até p'cs
    pcs = (pc0 * p0**r / 2) ** (1 / (1 + r))
    if abs(pcs - p0) < 1e-9:
        p_pl = np.array([p0]); q_pl = np.array([qy]); e_pl = np.array([e_el[-1]])
    else:
        # malha refinada perto do estado crítico
        t = 1 - np.geomspace(1, 1e-6, n)
        t = np.concatenate([[0], t])
        p_pl = p0 + (pcs - p0) * t
        pc_pl = pc0 * (p0 / p_pl) ** r
        q_pl = M * np.sqrt(np.clip(p_pl * (pc_pl - p_pl), 0, None))
        eta = q_pl / p_pl
        dp = np.diff(p_pl); dq = np.diff(q_pl)
        pm = 0.5 * (p_pl[1:] + p_pl[:-1]); etam = 0.5 * (eta[1:] + eta[:-1])
        dev_p = -kap * dp / (v * pm)                    # εv^p = -εv^e
        deq_p = dev_p * 2 * etam / (M**2 - etam**2)
        deq = dq / (3 * G(pm)) + deq_p
        e_pl = e_el[-1] + np.concatenate([[0], np.cumsum(deq)])
    p = np.concatenate([p_el, p_pl[1:]]); q = np.concatenate([q_el, q_pl[1:]])
    ea = np.concatenate([e_el, e_pl[1:]]) * 100      # εa = εq (εv = 0), em %
    if ea[-1] < 20:                                   # deformação contínua no estado crítico
        p = np.append(p, p[-1]); q = np.append(q, q[-1]); ea = np.append(ea, 20.0)
    pt = p0 + q / 3                                   # total (contrapressão descontada)
    du = pt - p
    return dict(OCR=OCR, p0=p0, p=p, q=q, ea=ea, pt=pt, du=du, pcs=pcs)

def to_mit(p, q):
    s1 = p + 2 * q / 3; s3 = p - q / 3
    return (s1 + s3) / 2, (s1 - s3) / 2

res = [simulate(o) for o in OCRs]

# eventos: 1º cruzamento de η = M, pico de q, estado crítico
for R in res:
    eta = R["q"] / R["p"]
    i_cross = int(np.argmax(eta >= M * (1 - 1e-4)))
    R["i_cross"] = i_cross
    R["i_peak"] = int(np.argmax(R["q"]))
    R["i_cs"] = int(np.argmax(np.isclose(R["p"], R["pcs"], rtol=1e-5) & np.isclose(R["q"], M * R["pcs"], rtol=1e-4)))

# envoltória de pico (tipo Hvorslev) pelos picos de OCR 4 e 8, no espaço MIT
pk = [to_mit(R["p"][R["i_peak"]], R["q"][R["i_peak"]]) for R in res if R["OCR"] >= 4]
(s_a, t_a), (s_b, t_b) = pk
tan_a = (t_b - t_a) / (s_b - s_a); a_pk = t_a - tan_a * s_a
phi_pk = np.degrees(np.arcsin(tan_a)); c_pk = a_pk / np.cos(np.radians(phi_pk))
# mesma envoltória em p'-q (compressão triaxial)
spk = np.sin(np.radians(phi_pk))
M_pk = 6 * spk / (3 - spk); g_pk = 6 * c_pk * np.cos(np.radians(phi_pk)) / (3 - spk)

# ---------------- figura ----------------
ORANGE, GRAY, LBLUE, BLUE = "#e8590c", "#8a8a8a", "#7fb0ec", "#1566d1"
col = {1: ORANGE, 2: GRAY, 4: LBLUE, 8: BLUE}
lab = {1: "OCR 1 (NA)", 2: "OCR 2", 4: "OCR 4", 8: "OCR 8 (PA)"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e7e7e7"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5,
                     "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False})

fig, axs = plt.subplots(2, 2, figsize=(13, 11.5))
axC, axM, axQ, axU = axs.ravel()

def style(ax):
    ax.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)

# --- Cambridge
xx = np.linspace(0, 520, 50)
axC.plot(xx, M * xx, color=INK, lw=1.4, label=f"CSL = envoltória φ'cs={phi:.0f}° (M={M:.2f})")
th = np.linspace(0, pc0, 300)
axC.plot(th, M * np.sqrt(th * (pc0 - th)), color="#b5b5b5", lw=1, ls=":",
         label="Superfície de escoamento inicial (p'c=400)")
for R in res:
    c = col[R["OCR"]]
    axC.plot(R["pt"], R["q"], color=c, lw=1.2, ls="--", alpha=0.8)
    axC.plot(R["p"], R["q"], color=c, lw=2.2, label=lab[R["OCR"]])
style(axC); axC.set_xlim(0, 520); axC.set_ylim(0, 300)
axC.set_xlabel("p' (kPa)  —  tracejado: trajetória total (1:3)")
axC.set_ylabel("q (kPa)")
axC.set_title("Espaço Cambridge  p' × q", loc="left", fontweight="bold", color=INK)

# --- MIT
for R in res:
    c = col[R["OCR"]]
    s, t = to_mit(R["p"], R["q"]); st, _ = to_mit(R["pt"], R["q"])
    R["s"], R["t"], R["st"] = s, t, st
    axM.plot(st, t, color=c, lw=1.2, ls="--", alpha=0.8)
    axM.plot(s, t, color=c, lw=2.2, label=lab[R["OCR"]])
xs = np.linspace(0, 520, 50)
axM.plot(xs, sphi * xs, color=INK, lw=1.4, label=f"Linha Kf (a'=0, α'={np.degrees(np.arctan(sphi)):.1f}°) = CSL")
style(axM); axM.set_xlim(0, 520); axM.set_ylim(0, 160)
axM.set_xlabel("s' = (σ'1+σ'3)/2 (kPa)  —  tracejado: trajetória total (45°)")
axM.set_ylabel("t = (σ'1−σ'3)/2 (kPa)")
axM.set_title("Espaço MIT (Lambe)  s' × t", loc="left", fontweight="bold", color=INK)

# marcadores de eventos (anel branco de 2px)
mk = dict(markeredgecolor="white", markeredgewidth=1.5, zorder=5)
for R in res:
    c = col[R["OCR"]]
    for key, m, ms in (("i_cross", "o", 9), ("i_peak", "D", 8), ("i_cs", "*", 15)):
        i = R[key]
        if key == "i_cross" and R["OCR"] <= 2: continue   # coincide com o estado crítico
        if key == "i_peak" and R["OCR"] <= 2: continue
        axC.plot(R["p"][i], R["q"][i], m, color=c, ms=ms, **mk)
        axM.plot(R["s"][i], R["t"][i], m, color=c, ms=ms, **mk)

# rótulos diretos
for R in res:
    i = R["i_cs"]
    off = {1: (-8, 8), 2: (-8, 6), 4: (8, 4), 8: (8, -10)}[R["OCR"]]
    axC.annotate(lab[R["OCR"]], (R["p"][i], R["q"][i]), xytext=off, textcoords="offset points",
                 color=INK, fontsize=9, ha="right" if off[0] < 0 else "left")
    axM.annotate(lab[R["OCR"]], (R["s"][i], R["t"][i]), xytext=off, textcoords="offset points",
                 color=INK, fontsize=9, ha="right" if off[0] < 0 else "left")

# legenda de eventos
from matplotlib.lines import Line2D
ev = [Line2D([], [], marker="o", ls="", color=MUTED, ms=8, label="cruza a CSL/Kf (η = M) — PA"),
      Line2D([], [], marker="D", ls="", color=MUTED, ms=7, label="pico de q (acima da CSL, lado seco)"),
      Line2D([], [], marker="*", ls="", color=MUTED, ms=13, label="chega ao estado crítico")]
hC, lC = axC.get_legend_handles_labels(); hM, lM = axM.get_legend_handles_labels()
hs = hC + [hM[-1]] + ev; ls_ = lC + [lM[-1]] + [e.get_label() for e in ev]
fig.legend(hs, ls_, loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=4, fontsize=8.5, frameon=False)

# --- q × εa e Δu × εa
for R in res:
    c = col[R["OCR"]]
    axQ.plot(R["ea"], R["q"], color=c, lw=2.2, label=lab[R["OCR"]])
    axU.plot(R["ea"], R["du"], color=c, lw=2.2, label=lab[R["OCR"]])
    axU.annotate(f"{R['du'][-1]:+.0f}", (R["ea"][-1], R["du"][-1]),
                 xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
for ax in (axQ, axU):
    style(ax); ax.set_xlim(0, 20); ax.set_xlabel("εa (%)")
    ax.legend(loc="best", fontsize=8, frameon=False)
axU.axhline(0, color="#c2c2c2", lw=1)
axQ.set_ylabel("q (kPa)"); axU.set_ylabel("Δu (kPa)")
axQ.set_title("Desviador × deformação axial", loc="left", fontweight="bold", color=INK)
axU.set_title("Excesso de poropressão × deformação axial", loc="left", fontweight="bold", color=INK)

fig.suptitle(f"Ensaios CU simulados — Cam Clay Modificado (λ={lam}, κ={kap}, φ'={phi:.0f}°, "
             f"p'c={pc0:.0f} kPa, adensamento isotrópico)", x=0.01, ha="left",
             fontsize=12, fontweight="bold", color=INK)
fig.text(0.01, 0.005, "Dados simulados (modelo constitutivo), não ensaios de laboratório. "
         "Δu = p − p' (contrapressão descontada). OCR 2 é a fronteira úmido/seco do MCC isotrópico.", fontsize=8, color=MUTED)
fig.tight_layout(rect=(0, 0.015, 1, 0.915))
fig.savefig("/home/claude/trajetorias_CU_OCR.png", dpi=170)

# ---------------- tabela ----------------
rows = []
for R in res:
    i, ic, ip = R["i_cs"], R["i_cross"], R["i_peak"]
    qf, pf = R["q"][i], R["p"][i]
    Af = R["du"][i] / qf                       # Δu / Δ(σ1−σ3)
    rows.append(dict(OCR=R["OCR"], p0=R["p0"], p_cs=pf, q_cs=qf, su=qf / 2,
                     su_sigv=qf / 2 / R["p0"], du_f=R["du"][i], Af=Af,
                     p_cross=R["p"][ic], q_cross=R["q"][ic], ea_cross=R["ea"][ic],
                     q_peak=R["q"][ip], p_peak=R["p"][ip], ea_peak=R["ea"][ip],
                     ea_cs=R["ea"][i]))
with open("/home/claude/resultados_CU_OCR.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader()
    for r_ in rows: w.writerow({k: round(v, 3) for k, v in r_.items()})
for r_ in rows:
    print({k: round(v, 2) for k, v in r_.items()})
print("envoltória de pico: c'=%.1f φ'=%.1f a'=%.1f" % (c_pk, phi_pk, a_pk))
print("eps monotônico?", [bool(np.all(np.diff(R['ea']) >= -1e-9)) for R in res])

# ---------------- verificação com a solução fechada do MCC ----------------
# su/p'0 = (M/2)·(OCR/2)^Λ, Λ = (λ−κ)/λ  (adensamento isotrópico)
Lam = (lam - kap) / lam
for R, r_ in zip(res, rows):
    su_ex = M / 2 * (R["OCR"] / 2) ** Lam
    err = abs(r_["su_sigv"] - su_ex) / su_ex
    print(f"OCR {R['OCR']}: su/p'0 sim = {r_['su_sigv']:.4f}  fechada = {su_ex:.4f}  erro = {err:.1e}")
    assert err < 1e-3
