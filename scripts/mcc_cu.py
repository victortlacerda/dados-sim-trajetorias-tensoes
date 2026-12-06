"""
Cam Clay Modificado — ensaio CU (compressão triaxial, adensamento isotrópico), integração exata.

Usado como referência Python para conferir o PLAXIS SoilTest (comparar_plaxis.py).
Fase elástica: dp' = 0. Fase plástica: p'c · p'^r = cte, r = κ/(λ−κ); q² = M² p'(p'c − p').
"""
import numpy as np


def m_de_phi(phi_graus):
    s = np.sin(np.radians(phi_graus))
    return 6 * s / (3 - s)


def phi_de_m(M):
    return np.degrees(np.arcsin(3 * M / (6 + M)))


def su_fechada(OCR, lam, kap, M):
    """su/p'0 no estado crítico, adensamento isotrópico."""
    Lam = (lam - kap) / lam
    return M / 2 * (OCR / 2) ** Lam


def ocr_equivalente(su_p0, lam, kap, M):
    """OCR isotrópico que dá o su/p'0 informado (inverte su_fechada)."""
    Lam = (lam - kap) / lam
    return 2 * (2 * su_p0 / M) ** (1 / Lam)


def simular(OCR, lam=0.20, kap=0.04, M=None, phi=25.0, nu=0.30, pc0=400.0, v_pc=2.6,
            ea_max=20.0, n=4000):
    """Devolve dict com p, q, ea (%), pt, du (kPa) e p0, pcs."""
    if M is None:
        M = m_de_phi(phi)
    r = kap / (lam - kap)
    p0 = pc0 / OCR
    v = v_pc + kap * np.log(OCR)

    def G(p):
        K = v * p / kap
        return 3 * K * (1 - 2 * nu) / (2 * (1 + nu))

    qy = M * p0 * np.sqrt(max(OCR - 1, 0.0))
    q_el = np.linspace(0, qy, 400) if qy > 0 else np.array([0.0])
    p_el = np.full_like(q_el, p0)
    e_el = q_el / (3 * G(p0))

    pcs = (pc0 * p0 ** r / 2) ** (1 / (1 + r))
    if abs(pcs - p0) < 1e-9 * p0:
        p_pl, q_pl, e_pl = np.array([p0]), np.array([qy]), np.array([e_el[-1]])
    else:
        t = np.concatenate([[0], 1 - np.geomspace(1, 1e-6, n)])
        p_pl = p0 + (pcs - p0) * t
        pc_pl = pc0 * (p0 / p_pl) ** r
        q_pl = M * np.sqrt(np.clip(p_pl * (pc_pl - p_pl), 0, None))
        eta = q_pl / p_pl
        dp, dq = np.diff(p_pl), np.diff(q_pl)
        pm = 0.5 * (p_pl[1:] + p_pl[:-1])
        etam = 0.5 * (eta[1:] + eta[:-1])
        dev_p = -kap * dp / (v * pm)
        deq_p = dev_p * 2 * etam / (M ** 2 - etam ** 2)
        e_pl = e_el[-1] + np.concatenate([[0], np.cumsum(dq / (3 * G(pm)) + deq_p)])

    p = np.concatenate([p_el, p_pl[1:]])
    q = np.concatenate([q_el, q_pl[1:]])
    ea = np.concatenate([e_el, e_pl[1:]]) * 100
    if ea[-1] < ea_max:
        p, q, ea = np.append(p, p[-1]), np.append(q, q[-1]), np.append(ea, ea_max)
    keep = ea <= ea_max + 1e-9
    p, q, ea = p[keep], q[keep], ea[keep]
    pt = p0 + q / 3
    return dict(OCR=OCR, p0=p0, pc0=pc0, M=M, p=p, q=q, ea=ea, pt=pt, du=pt - p, pcs=pcs)


def to_mit(p, q):
    """Compressão triaxial: s' e t a partir de p' e q."""
    s1, s3 = p + 2 * q / 3, p - q / 3
    return (s1 + s3) / 2, (s1 - s3) / 2
