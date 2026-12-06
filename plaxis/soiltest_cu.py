# -*- coding: utf-8 -*-
"""
Lote de triaxiais CU no PLAXIS SoilTest — trajetórias de tensões NA × PA.

Usa as funções do plaxis_soiltest_auto.py (repositório plaxis3d-automacao/soiltest, validado no PLAXIS
real): criar_material, abrir_soiltest, aplicar, sigma0, ler_triaxial e fechar_soiltest. Este arquivo só
monta a matriz de casos, confere cada ajuste pela leitura de volta e grava os resultados.

    python soiltest_cu.py listar               # mostra a matriz
    python soiltest_cu.py lote [--blocos A,B]  # roda (pula casos já concluídos)
    python soiltest_cu.py lote --refazer       # refaz tudo

Senha: variável de ambiente PLAXIS_PASSWORD (o .bat lê do senha_plaxis.txt).
Para parar no meio: crie PARAR.txt na pasta do estudo.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
MODULO = os.path.join(AQUI, "plaxis_soiltest_auto.py")


# ------------------------------------------------------------------ módulo validado
def carregar_auto():
    """Carrega o plaxis_soiltest_auto.py como biblioteca (mesmo jeito do soiltest_campanha.py)."""
    ns = {"__name__": "soiltest_auto", "__file__": MODULO, "__builtins__": __builtins__}
    with open(MODULO, "rb") as f:
        exec(compile(f.read(), MODULO, "exec"), ns, ns)
    return ns


# ------------------------------------------------------------------ matriz de casos
def phi_cs(mp):
    if mp["modelo"] == "MCC":
        M = mp["valores"]["M"]
        return math.degrees(math.asin(3 * M / (6 + M)))
    return mp["valores"].get("phi", 25.0)


def fator_pc_mcc(M):
    """p'c / sigma'p,v que o PLAXIS usa no MCC (medido em 05/12/2026: o SoilTest leva a sigma'p vertical
    até a elipse pelo K0nc do próprio MCC, eta = (-3 + sqrt(9 + 4M²))/2, e não por Jaky)."""
    eta = (-3 + math.sqrt(9 + 4 * M * M)) / 2
    k0 = (3 - eta) / (3 + 2 * eta)
    return (1 + 2 * k0) / 3 + 3 * (1 - k0) ** 2 / (M * M * (1 + 2 * k0))


def gerar_casos(cfg, blocos=None):
    casos = []
    for bid, b in cfg["blocos"].items():
        if blocos and bid not in blocos:
            continue
        for mkey in b["modelos"]:
            mp = cfg["modelos"][mkey]
            s = math.sin(math.radians(phi_cs(mp)))
            for adens in b["adensamento"]:
                for ocr in b["ocr"]:
                    ocr = float(ocr)
                    c = dict(bloco=bid, mkey=mkey, modelo=mp["modelo"], adens=adens, OCR=ocr)
                    if adens == "iso":
                        pc = b["pc_iso"]
                        sp = pc
                        if mp["modelo"] == "MCC" and cfg.get("precons_iso") == "k0nc_mcc":
                            sp = pc / fator_pc_mcc(mp["valores"]["M"])
                        c.update(sigma3=pc / ocr, K0=1.0, sigv0=pc / ocr, p0=pc / ocr, pc_iso=pc,
                                 sigp=(sp if ocr > 1 else 0.0))
                    else:
                        sp = b["sigp_vertical"]
                        sv0 = sp / ocr
                        K0 = (1 - s) * ocr ** s                    # Mayne & Kulhawy (1982)
                        c.update(sigma3=K0 * sv0, K0=round(K0, 4), sigv0=sv0, p0=sv0 * (1 + 2 * K0) / 3,
                                 sigp=(sp if ocr > 1 else 0.0))
                    if mp["modelo"] == "MCC":
                        c["eInit"] = round(mp["v_pc"] - 1 + mp["valores"]["kappa"] * math.log(ocr), 5)
                    if mp["modelo"] == "MC":
                        c["sigp"] = 0.0                            # somente leitura no MC
                    c["id"] = "{}_{}_{}_OCR{:g}".format(bid, mkey, adens, ocr)
                    casos.append(c)
    return casos


# ------------------------------------------------------------------ conferência pela leitura de volta
def ler_num(A, obj, nome):
    try:
        return float(A["valor"](getattr(obj, nome)))
    except Exception:
        return None


def conferir(A, t, caso, cfg):
    """Lê do SoilTest o que ficou valendo. Devolve (lista de problemas, dict lido)."""
    txt = ""
    try:
        txt = str(t.echo())
    except Exception:
        pass
    lido = {"echo": txt[:1500]}
    prob = []

    def enum(nome):
        m = re.search(r"\b{}:\s*([A-Za-z0-9 ]+?)\s*\(".format(nome), txt)
        return m.group(1).strip() if m else None

    lido["Behaviour"] = enum("Behaviour")
    lido["Consolidation"] = enum("Consolidation")
    lido["Direction"] = enum("Direction")
    if not (lido["Behaviour"] or "").lower().startswith("undrained"):
        prob.append("Behaviour = {} (esperado Undrained)".format(lido["Behaviour"]))
    esperado_cons = "isotropic" if caso["adens"] == "iso" else "k0"
    if (lido["Consolidation"] or "").lower() != esperado_cons:
        prob.append("Consolidation = {} (esperado {})".format(lido["Consolidation"], esperado_cons))
    for nome, alvo in (("CellPressure", caso["sigma3"]), ("MaximumStrain", cfg["eps_max_pct"]),
                       ("Steps", cfg["passos"]), ("PreconsolidationPressure", caso.get("sigp_aplicada", 0.0))):
        v = ler_num(A, t, nome)
        lido[nome] = v
        if v is None or abs(v - alvo) > 1e-3 * max(1.0, abs(alvo)):
            prob.append("{} = {} (esperado {:.4g})".format(nome, v, alvo))
    if caso["adens"] == "k0":
        v = ler_num(A, t, "K0")
        lido["K0"] = v
        if v is None or abs(v - caso["K0"]) > 1e-3:
            prob.append("K0 = {} (esperado {})".format(v, caso["K0"]))
    return prob, lido


# ------------------------------------------------------------------ um ensaio
def rodar_caso(A, g, caso, cfg, pasta):
    t = g.Triaxial
    if caso["modelo"] == "MCC":
        ok, _ = A["tentar"]("eInit = {}".format(caso["eInit"]), lambda: g.Material.setproperties("eInit", caso["eInit"]))
        if not ok:
            raise RuntimeError("eInit recusado no SoilTest")
    cons = "Isotropic" if caso["adens"] == "iso" else "K0"
    pares = [("Behaviour", "Undrained"), ("Consolidation", cons), ("Direction", "Compression"),
             ("CellPressure", caso["sigma3"]), ("MaximumStrain", cfg["eps_max_pct"]), ("Steps", cfg["passos"])]
    if not A["aplicar"](t, caso["id"], pares):
        raise RuntimeError("configuração do Triaxial recusada (ver log)")
    if cons == "K0" and not A["aplicar"](t, "K0", [("K0", caso["K0"])]):
        raise RuntimeError("K0 recusado")
    s0 = A["sigma0"](t)                                   # compressão positiva
    caso["sigma0_lido"] = s0
    sp = caso["sigp"]
    if caso["adens"] == "k0" and sp > 0 and s0.get("syy"):
        sp = caso["OCR"] * s0["syy"]                      # OCR × sigma'y0 lido (como no _auto.py)
    caso["sigp_aplicada"] = sp
    if caso["modelo"] != "MC":
        ok, _ = A["tentar"]("PreconsolidationPressure = {:.3f}".format(sp),
                            lambda: t.setproperties("PreconsolidationPressure", sp))
        if not ok:
            raise RuntimeError("PreconsolidationPressure recusada")
    prob, lido = conferir(A, t, caso, cfg)
    caso["conferencia"] = {k: v for k, v in lido.items() if k != "echo"}
    if prob:
        raise RuntimeError("SoilTest não ficou como pedido: " + "; ".join(prob))
    A["tentar"]("validate", lambda: g.validate(g.Material))
    ok, r = A["tentar"]("calculate", lambda: g.calculate(t))
    if not ok:
        raise RuntimeError("calculate falhou: {}".format(r))
    d = A["ler_triaxial"](t)
    n = len(d["q_kPa"])
    if n < 10:
        raise RuntimeError("só {} pontos lidos".format(n))
    d["q_sinal_kPa"] = [a - b for a, b in zip(d["sig_a_kPa"], d["sig_r_kPa"])]   # com sinal (K0 > 1 começa negativo)
    cols = ["eps_a_pct", "q_sinal_kPa", "q_kPa", "p_kPa", "du_kPa", "sig_a_kPa", "sig_r_kPa", "ev_pct"]
    with open(os.path.join(pasta, caso["id"] + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for i in range(n):
            w.writerow([d[c][i] for c in cols])
    caso["n_pontos"] = n
    caso["eps_final_pct"] = d["eps_a_pct"][-1]
    if abs(caso["eps_final_pct"] - cfg["eps_max_pct"]) > 0.05:
        raise RuntimeError("deformação final {:.2f} % (esperado {} %)".format(caso["eps_final_pct"], cfg["eps_max_pct"]))
    if caso["modelo"] != "MC" and max(abs(v) for v in d["du_kPa"]) < 1e-6:
        raise RuntimeError("Δu = 0 em todo o ensaio: rodou drenado")
    return caso


# ------------------------------------------------------------------ Input com projeto ativo
def conectar_input(A, porta, espera=180):
    """Conecta no Input e garante um projeto ativo (o PLAXIS recém-aberto vem sem projeto)."""
    from plxscripting.easy import new_server
    senha = os.environ.get("PLAXIS_PASSWORD", "")
    limite, ultimo = time.time() + espera, None
    s_i = g_i = None
    while time.time() < limite:
        try:
            s_i, g_i = new_server("localhost", int(porta), password=senha)
            break
        except Exception as e:
            ultimo = e
            time.sleep(3)
    if g_i is None:
        A["log"]("Sem conexão com o PLAXIS Input na porta {} ({}).".format(porta, ultimo))
        return None
    try:
        g_i.Soils                                      # falha com "No active project" se não houver projeto
        A["log"]("Input conectado (projeto já aberto; os materiais CU_* serão criados ou atualizados nele).")
    except Exception as e:
        if "triaxial" in str(e).lower() or "soiltest" in str(e).lower():
            raise
        A["log"]("Input sem projeto ativo ({}): criando projeto novo.".format(str(e)[:80]))
        ok, _ = A["tentar"]("s_i.new()", lambda: s_i.new())
        if not ok:
            return None
    try:
        if "Triaxial" in dir(g_i):
            A["log"]("A porta {} é de uma janela do SoilTest, não do Input.".format(porta))
            return None
    except Exception:
        pass
    return g_i


# ------------------------------------------------------------------ principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["listar", "lote"])
    ap.add_argument("--blocos", default="")
    ap.add_argument("--refazer", action="store_true")
    a = ap.parse_args()

    with open(os.path.join(AQUI, "config_soiltest.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    blocos = [b.strip() for b in a.blocos.split(",") if b.strip()] or None
    casos = gerar_casos(cfg, blocos)
    saida = os.path.join(RAIZ, cfg["saida"])
    pasta = os.path.join(saida, "casos")
    os.makedirs(pasta, exist_ok=True)

    if a.modo == "listar":
        for c in casos:
            print("{:24s} sigma'3={:8.2f}  sigma'v0={:8.2f}  K0={:.3f}  sigma'p={:8.2f}".format(
                c["id"], c["sigma3"], c["sigv0"], c["K0"], c["sigp"]))
        print(len(casos), "casos")
        return 0

    A = carregar_auto()
    arq_log = os.path.join(saida, "log_soiltest.txt")

    def salvar_log():
        with open(arq_log, "w", encoding="utf-8") as f:
            f.write("\n".join(A["_linhas"]))

    gi = conectar_input(A, cfg["porta_input"])
    if gi is None:
        salvar_log()
        return 2

    pendentes = []
    for c in casos:
        js = os.path.join(pasta, c["id"] + ".json")
        if not a.refazer and os.path.exists(js):
            with open(js, encoding="utf-8") as f:
                if json.load(f).get("status") == "ok":
                    continue
        pendentes.append(c)
    A["log"]("{} casos na matriz; {} pendentes.".format(len(casos), len(pendentes)))

    feitos = falhas = 0
    parar = False
    for mkey in dict.fromkeys(c["mkey"] for c in pendentes):
        if parar:
            break
        mp = cfg["modelos"][mkey]
        grupo = [c for c in pendentes if c["mkey"] == mkey]
        A["log"]("\n==================== {} ({} casos) ====================".format(mkey, len(grupo)))
        mat = A["criar_material"](gi, mp["ident"], mp["modelo"], cfg["drenagem_material"], dict(mp["valores"]), None)
        if mat is None:
            A["log"]("Material {} não foi criado; pulando o modelo.".format(mkey))
            falhas += len(grupo)
            continue
        g, porta = A["abrir_soiltest"](gi, mat, cfg["espera_soiltest_s"], cfg["porta_input"], mp["modelo"])
        if g is None:
            falhas += len(grupo)
            salvar_log()
            continue
        try:
            for c in grupo:
                if os.path.exists(os.path.join(RAIZ, "PARAR.txt")):
                    A["log"]("PARAR.txt encontrado: parando. Apague o arquivo e rode de novo para continuar.")
                    parar = True
                    break
                A["log"]("\n-- {} --".format(c["id"]))
                t0 = time.time()
                js = os.path.join(pasta, c["id"] + ".json")
                try:
                    rodar_caso(A, g, c, cfg, pasta)
                    c.update(status="ok", tempo_s=round(time.time() - t0, 1), porta_soiltest=porta)
                    feitos += 1
                    A["log"]("   ok: {} pontos, {:.1f} s".format(c["n_pontos"], c["tempo_s"]))
                except Exception as e:
                    falhas += 1
                    c.update(status="falhou", erro=str(e), trace=traceback.format_exc()[-2000:])
                    A["log"]("   FALHOU: {}".format(e))
                with open(js, "w", encoding="utf-8") as f:
                    json.dump(c, f, ensure_ascii=False, indent=1)
                salvar_log()
        finally:
            A["restaurar_preadensamento"](g, {"Triaxial"})
            A["fechar_soiltest"](g)
    A["log"]("\nLote terminado: {} concluídos, {} falhas.".format(feitos, falhas))
    salvar_log()
    return 0 if falhas == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
