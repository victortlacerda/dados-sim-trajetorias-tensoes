# Roadmap — dados-sim-trajetorias-tensoes

## Etapas (visão geral)

| # | etapa | situação | onde está |
|---|---|---|---|
| 1 | MCC em Python (OCR 1–8) e figura de trajetórias | ✅ | `scripts/`, `dados/`, `figuras/trajetorias_CU_OCR.png` |
| 2 | Primeira tentativa no SoilTest (B = 0,999) | ❌ inválida | `plaxis_resultados/INVALIDO.txt` |
| 3 | Campanha válida no SoilTest (32 ensaios) | ✅ | `plaxis_soiltest/`, `RESULTADOS_PLAXIS.md` |
| 4 | Identificar o OCR efetivo do SoilTest (0,911) | ✅ | `RESULTADOS_PLAXIS.md` §1 |
| 5 | Rodar de novo o bloco A com `precons_iso = "k0nc_mcc"` | ⬜ | `plaxis/config_soiltest.json` |
| 6 | Rascunho do artigo | ⏳ | README |

## Próximos passos para fechar o artigo

- [ ] Rodar de novo o bloco A com σ'p = p'c/0,911 e atualizar a Fig. 2.
- [ ] CK0U do MCC: usar o K0nc do modelo (0,754) ou apresentar o Af = 2,31 como limitação.
- [ ] Definir o recorte com dados-sim-af-ocr e dados-sim-skempton (evitar o mesmo resultado em dois artigos).
- [ ] Escrever o texto e conferir as referências.

Legenda: ✅ feito · ⚠️ feito com pendência · ⏳ em andamento · ⬜ não iniciado

---

## Roadmap detalhado (histórico do projeto)

**Trajetórias de tensões em ensaios CU: argila NA × PA nos espaços MIT (Lambe) e Cambridge**

Pasta: `C:\Users\User\artigos-dados\dados-sim-trajetorias-tensoes`
Criado em 04/12/2026; **atualizado em 05/12/2026, depois da primeira rodada válida no PLAXIS SoilTest** (detalhes em `RESULTADOS_PLAXIS.md`).

---

## Situação em 05/12/2026

### Concluído
- **Fase 0, simulador Python:** `scripts/cu_ocr_mcc.py` e `scripts/mcc_cu.py`, MCC CIU com integração exata, OCR 1, 2, 4 e 8, verificados contra a solução fechada (erro < 3×10⁻⁶).
- **Fase 4 (parte 1), PLAXIS SoilTest:** 32 casos CU, com MCC CIU e CK0U, e MC, HS e HSsmall em CIU e CK0U, OCR 1, 2, 4 e 8.
  - A automação está em `plaxis/soiltest_cu.py`, sobre o `plaxis_soiltest_auto.py` do plaxis3d-automacao.
  - Cada caso confere pela leitura de volta o que o SoilTest aceitou; se algo não bater, o caso falha em vez de gravar.
  - Para rodar: `RODAR_TUDO_PLAXIS.bat`.

### Achados que mudam o plano
1. **O MCC NA no PLAXIS = Python:** erro de 0,25 % em su e 0,3 kPa em Δu. O simulador está validado para a NA.
2. **Pré-adensamento do MCC no SoilTest:** a `PreconsolidationPressure` é σ'p vertical, levada à elipse pelo K0nc do próprio MCC (0,754), não por Jaky. Isso dá p'c = 0,911 σ'p e um OCR efetivo 9 % menor, com su até 7 % mais baixo. A correção já está no config (`precons_iso = "k0nc_mcc"`); falta rodar de novo.
3. **O HS (ψ = 0) e o MC dão su/p'0 constante com o OCR:** 0,495 e Af = 0,33, iguais ao MC. O MCC dá 0,28 → 1,49 entre OCR 1 e 8. Este é o achado central para o artigo.
4. **O HSsmall ≠ HS no PLAXIS:** a regra de dilatância contrai, com Af = 0,46 na PA (contra 0,86 na reconstrução usada no estudo Af × OCR) e 0,75 na NA.
5. **B ≈ 0,98 confirmado:** o Af do MC deu 0,328, exatamente B/3 com o νu padrão. Fecha uma pendência do estudo do B de Skempton.
6. **CK0U no MCC com o K0 de Jaky é inconsistente:** o estado inicial fica fora da linha K0 do modelo, e o Af da NA dá 2,3.

---

## Próximos passos (em ordem)

### Passo 1: Fechar a conferência do MCC (30 min, PLAXIS)
- [ ] Rodar `soiltest_cu.py lote --blocos A --refazer` com `precons_iso = "k0nc_mcc"`. Meta: OCR efetivo = nominal e erro em su < 1 %.
- [ ] Repetir com outro M (por exemplo, φ'cs = 30°) para confirmar que o fator 0,911 segue a fórmula do K0nc do MCC e não é coincidência.
- [ ] Registrar o achado na referência do SoilTest (`plaxis3d-automacao/soiltest/docs/referencia-soiltest.md`): o mapeamento σ'p → p'c do MCC e o `UseDefaults` False que libera RF e K0NC.

### Passo 2: CK0U coerente com o modelo (1–2 dias)
- [ ] Bloco B de novo, com o K0 do próprio MCC: K0nc = 0,754 na NA e, na PA, o K0 do descarregamento elástico (ou Mayne & Kulhawy partindo de 0,754).
- [ ] Simulador Python CK0U para o MCC (estado inicial anisotrópico dentro da elipse isotrópica), para conferir o bloco B como o A foi conferido.
- [ ] Manter o caso "K0 de Jaky no MCC" como exemplo da limitação do MCC isotrópico (Af = 2,3) e motivação para um modelo anisotrópico.

### Passo 3: Varredura de OCR e normalização (1–2 dias, Python + PLAXIS)
- [ ] OCR = 1; 1,25; 1,5; 2; 3; 4; 6; 8; 12; 16; 24; 32, nos dois (Python e PLAXIS). Basta mudar a lista `ocr` no config.
- [ ] su/σ'v0 × OCR com o ajuste SHANSEP por modelo. Já temos: MCC m = 0,78–0,84; HS m = 0,14–0,35; MC m = 0.
- [ ] Af × OCR com o OCR de Δu_f = 0. A fórmula fechada no MCC isotrópico é OCR = 2(1 − M/3)^(−1/Λ) = 3,3, e o PLAXIS dá entre 2 e 4.
- [ ] Sensibilidade a Λ e φ'cs.

### Passo 4: Por que o HS não sente o OCR (2–3 dias)
- [ ] HS com dilatância de Rowe/ψm (contração antes de φcv) e com ψ > 0.
- [ ] Soft Soil (SS, já mapeado no `_auto.py`): mesma matriz.
- [ ] Comparar com o `cu_modelos.py` (Python) na PA. Na NA a diferença já é pequena: su +4 % no HS e +1 % no HSsmall.
- [ ] Atualizar o estudo Af × OCR com o Af real do HSsmall (0,46 na PA) no lugar da reconstrução Li & Dafalias.
- [ ] Recomendação prática: quando usar Undrained B/C (su do SHANSEP) em vez de HS Undrained A em argila PA.

### Passo 5: Modelos com pico real e anisotropia (3–5 dias)
- [ ] MCC + superfície de Hvorslev (Python), para ter um pico com c' > 0 e uma envoltória de pico distinta da CSL.
- [ ] Um modelo anisotrópico (S-CLAY1 ou SANICLAY), em Python ou como UDSM se houver DLL; MIT-E3 só como referência.
- [ ] Tabela por modelo e OCR: cruzamento com Kf/CSL, pico, estado crítico, Af e su.

### Passo 6: Dados reais da literatura (3–5 dias)
- [ ] Weald clay e London clay (Henkel, 1960; Bishop & Henkel, 1962) e Boston Blue Clay (SHANSEP).
- [ ] Argilas brasileiras: Sarapuí/RJ e Santos/SP. Digitalizar trajetórias e Af, com a fonte de cada ponto.
- [ ] Calibrar λ, κ e M e comparar trajetória, Af e su: MCC × HS × dados.

### Passo 7: Banco sintético e aprendizado de máquina (1 semana)
- [ ] Hipercubo latino em λ, κ, M, ν, OCR (1–32), K0, p'0 e modelo. O PLAXIS gera 32 casos em ~45 s, então dá para fazer ~10⁴ ensaios em lote noturno.
- [ ] Rótulos: OCR, comportamento (contrátil, transição ou dilatante), su, Af, εa no pico, p'cs.
- [ ] Tarefas: OCR a partir da trajetória (problema inverso), classificação contrátil × dilatante e calibração automática de λ, κ e M.

### Passo 8: App interativo (2–3 dias)
- [ ] Controles deslizantes de OCR, λ, κ, φ' e K0, com trajetórias em tempo real nos espaços MIT (Lambe) e Cambridge e destaque azul rgb(21, 102, 209). Incluir as curvas do PLAXIS como camada opcional.

### Passo 9: Artigo (2–3 semanas)
- **Título provisório:** "Trajetórias de tensões não drenadas em argilas NA e PA: Cam Clay Modificado × Hardening Soil no PLAXIS, com leitura nos espaços MIT e Cambridge".
- **Mensagem:** só o modelo de estado crítico reproduz NA × PA (trajetória à esquerda e à direita, Δu negativo, su ∝ OCR^Λ). O HS (ψ = 0) e o MC dão su/p'0 constante. O MC superestima o su da NA em 75 %, e o HS subestima o da PA (OCR 8: 0,50 × 1,49).
- **Achados técnicos de apoio:**
  - o mapeamento σ'p → p'c do MCC no SoilTest (K0nc do MCC, fator 0,911);
  - o B ≈ 0,98 do νu padrão;
  - a dilatância do HSsmall.
- **Figuras:**
  1. Trajetórias NA × PA no Python.
  2. Python × PLAXIS (MCC).
  3. su/σ'v0 e Af × OCR por modelo, com SHANSEP e Skempton/Henkel.
  4. CIU × CK0U.
  5. Comparação com a literatura.
- **Revistas:** Soils and Rocks, Geotecnia (SPG), COBRAMSEG; versão de dados para Data in Brief ou Computers and Geotechnics.

### Passo 10: Publicação
- [ ] Repositório `victortlacerda/dados-sim-trajetorias-tensoes` com README, testes (a solução fechada do MCC e a regressão contra os CSV do PLAXIS) e DOI pelo Zenodo.
- [ ] Post no LinkedIn com a figura Python × PLAXIS.

---

## Cronograma
| Semana | Passos | Marco |
|---|---|---|
| 1 | 1, 2, 3 | MCC fechado no PLAXIS (CIU e CK0U) e varredura de OCR |
| 2 | 4, 5 | HS/SS explicados; Hvorslev e anisotrópico |
| 3 | 6 | Dados reais calibrados |
| 4 | 7, 8 | Banco sintético e app |
| 5–7 | 9, 10 | Manuscrito submetido e repositório público |

## Estrutura da pasta
```
dados-sim-trajetorias-tensoes/
├── ROADMAP.md, RESULTADOS_PLAXIS.md, LEIA-ME_PLAXIS.md, RODAR_TUDO_PLAXIS.bat
├── scripts/   cu_ocr_mcc.py, mcc_cu.py, comparar_plaxis.py
├── plaxis/    soiltest_cu.py, config_soiltest.json, plaxis_soiltest_auto.py
├── plaxis_soiltest/  casos/*.csv|json, log, resumo_plaxis.csv, relatorio_plaxis.md
├── figuras/   trajetorias_CU_OCR.png, plaxis_A/B/C_*.png
├── dados/     resultados_CU_OCR.csv
└── plaxis_resultados/  (versão 1, INVÁLIDA, pode apagar)
```

