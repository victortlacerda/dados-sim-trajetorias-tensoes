# dados-sim-trajetorias-tensoes — trajetórias de tensões em ensaios CU: argila normalmente adensada × pré-adensada

> Série **artigos-dados** · pasta local `C:\Users\User\artigos-dados\dados-sim-trajetorias-tensoes` · situação em 06/12/2026: **Python e 32 ensaios no PLAXIS SoilTest concluídos; bloco A precisa ser rodado de novo com o OCR corrigido**

## Tema

Trajetórias de tensões de ensaios triaxiais CU com o mesmo solo e o mesmo ensaio, variando **só o OCR (1, 2, 4 e 8)**:
a argila normalmente adensada contrai (Δu sobe e a trajetória curva para a esquerda) e a pré-adensada dilata
(Δu cai e a trajetória vai para a direita). As trajetórias são plotadas nos espaços **MIT (Lambe)** e **Cambridge**,
marcando o cruzamento com a envoltória e com a linha de estado crítico (CSL). Modelos: Cam-Clay Modificado
(referência), Mohr-Coulomb, Hardening Soil e HS small, em adensamento isotrópico (CIU) e K0 (CK0U).

## Objetivos

- Mostrar, com um exemplo didático e quantitativo, a diferença de trajetória entre argila NA e PA nos espaços MIT (Lambe) e Cambridge.
- Medir su/σ'v0 × OCR e ajustar SHANSEP (S e m) para cada modelo e tipo de adensamento.
- Validar a solução em Python (MCC) contra o PLAXIS SoilTest e explicar a diferença de OCR efetivo.
- Mostrar o que o HS e o HS small do PLAXIS fazem com o OCR (e por que não reproduzem a tendência clássica).

## Procedimento

1. MCC em Python (`scripts/cu_ocr_mcc.py`, `scripts/mcc_cu.py`): CU com OCR 1, 2, 4 e 8 → `dados/resultados_CU_OCR.csv`, `figuras/trajetorias_CU_OCR.png`.
2. Campanha no PLAXIS SoilTest (`plaxis/soiltest_cu.py`, sobre o `plaxis_soiltest_auto.py` do plaxis3d-automacao): blocos A (MCC iso), B (MCC K0) e C (MC, HS, HSsmall; iso e K0) — 32 ensaios.
3. Conferência de todos os ajustes por leitura de volta antes de calcular (não drenado, 20 %, 200 passos, K0 e σ'p).
4. Comparação e figuras (`scripts/comparar_plaxis.py`) → `plaxis_soiltest/resumo_plaxis.csv`, `RESULTADOS_PLAXIS.md`.

## Principais resultados até agora

- MCC NA: PLAXIS × Python com erro de 0,25 % em su e 0,3 kPa em Δu; curvas coincidentes nos espaços MIT e Cambridge.
- Na PA o SoilTest usa OCR efetivo = 0,911 × nominal (σ'p vertical levada à elipse pelo K0nc do MCC = 0,754); com isso o Python reproduz o PLAXIS.
- HS com ψ = 0 não "vê" o OCR: su/p'0 = 0,495 e Af = 0,329 (= MC) para OCR 2–8; HS small: Af = 0,46 e su/p'0 = 0,438.
- SHANSEP: MCC CK0U S = 0,255 e m = 0,84 (Ladd & Foott: ≈ 0,22 e 0,8); HS CIU m = 0,14.

## Organização do repositório

| caminho | conteúdo |
|---|---|
| `README.md` | introdução e rascunho do artigo |
| `ROADMAP.md, DECISOES.md` | etapas e decisões |
| `scripts/` | MCC em Python e comparação com o PLAXIS |
| `plaxis/` | configuração e scripts do SoilTest |
| `plaxis_soiltest/` | campanha válida (05/12): log, relatório e `resumo_plaxis.csv` |
| `plaxis_resultados/` | primeira tentativa (B = 0,999) marcada como inválida — ver `INVALIDO.txt` |
| `dados/` | resultados do Python |
| `figuras/` | figuras do artigo (os scripts já gravam aqui) |
| `RESULTADOS_PLAXIS.md, LEIA-ME_PLAXIS.md` | resultados e instruções da campanha |
| `referencias/, docs/` | referências ABNT e regras COBRAMSEG |

## Relação com outros repositórios

- **dados-sim-af-ocr**: mesmo tema (Af × OCR) com argilas de Henkel. As ideias do projeto sugerem um artigo combinado: "História de tensões, Δu e trajetórias em cinco modelos constitutivos".
- **dados-sim-skempton/03-plaxis-soiltest**: campanha muito parecida (mesma argila φ' = 25°, OCR 1–8, CIU e CK0U). Os números coincidem (HS PA = MC; HS small Af ≈ 0,46). **Há duplicação de trabalho:** antes de escrever, escolher em qual repositório cada resultado fica.

---

# Rascunho do artigo — formato COBRAMSEG 2026

> Regras em [`docs/COBRAMSEG2026.md`](docs/COBRAMSEG2026.md): **4 a 8 páginas**, template oficial, sem divulgação comercial, resumo + abstract, referências ABNT. Texto entre **[colchetes]** indica o que falta escrever; o restante já é texto de rascunho a partir dos resultados do repositório.

**Tema do congresso sugerido:** Propriedades e comportamento de solos / ensino de geotecnia

**Título:** Trajetórias de tensões de argilas normalmente adensadas e pré-adensadas em ensaios CU: Cam-Clay Modificado, Hardening Soil e HS small no PLAXIS SoilTest

**Title:** Stress paths of normally consolidated and overconsolidated clays in CU tests: Modified Cam-Clay, Hardening Soil and HS small in PLAXIS SoilTest

**Autores:** [AUTORES — nome completo, filiação (instituição/empresa), cidade, e-mail; coautores, se houver]

## RESUMO

[RESUMO — um parágrafo com contexto, objetivo, método, principais números e conclusão; mesmo conteúdo do abstract; conferir o limite de palavras no template (sugestão: até 200 palavras)]

[Rascunho] Ensaios triaxiais CU com OCR de 1 a 8 foram simulados no PLAXIS SoilTest e em Python para mostrar como a
história de tensões muda a trajetória de tensões efetivas e a resistência não drenada. No Cam-Clay Modificado, a
argila normalmente adensada contrai e a pré-adensada dilata, cruzando a linha de estado crítico em εa ≈ 1 %; o
ajuste SHANSEP resulta em S = 0,255 e m = 0,84 no adensamento K0, próximo de Ladd & Foott. O Hardening Soil com
dilatância nula não distingue o OCR na resistência (su/p'0 = 0,495 para OCR 2 a 8). O SoilTest aplica o OCR como
pressão vertical convertida pelo K0nc do modelo, o que reduz o OCR isotrópico efetivo para 0,91 do nominal. [completar]

**PALAVRAS-CHAVE:** Trajetória de tensões; pré-adensamento; estado crítico; SHANSEP; PLAXIS.

## ABSTRACT

[ABSTRACT — tradução fiel do resumo para o inglês, depois que o resumo estiver fechado]

**KEYWORDS:** Stress path; overconsolidation; critical state; SHANSEP; PLAXIS.

## 1 INTRODUÇÃO

[INTRODUÇÃO — o que colocar: por que trajetórias explicam o comportamento NA × PA; uso dos espaços MIT (Lambe) e Cambridge; objetivo; 0,6 página]

## 2 FUNDAMENTAÇÃO TEÓRICA

[FUNDAMENTAÇÃO — o que colocar: espaços MIT (s', t) e Cambridge (p', q); envoltória e CSL; MCC; K0nc do MCC (η = 0,294 → K0nc = 0,754) × Jaky; SHANSEP; 1 página]

## 3 METODOLOGIA

[METODOLOGIA — o que colocar: argila e parâmetros (Tabela 1), CIU e CK0U, OCR 1–8, blocos A/B/C no SoilTest, conferência dos ajustes, critério de ruptura; 1,2 página]

## 4 RESULTADOS E DISCUSSÃO

[RESULTADOS — o que colocar: Fig. 1 (trajetórias), Fig. 2 (validação), Tabela 2 (su e Δu × OCR), Fig. 4 (modelos), SHANSEP; 3,3 páginas]

![Fig. 1](figuras/trajetorias_CU_OCR.png)

**Figura 1.** Trajetórias CU do MCC para OCR 1, 2, 4 e 8 nos espaços MIT (Lambe) e Cambridge.

| OCR | su/p'0 PLAXIS | su/p'0 Python | Δu_f PLAXIS (kPa) | Δu_f Python (kPa) | OCR efetivo |
|---|---|---|---|---|---|
| 1 | 0,283 | 0,283 | +245,3 | +245,6 | 1,00 |
| 2 | 0,458 | 0,492 | +75,0 | +65,6 | 1,83 |
| 4 | 0,795 | 0,857 | −8,6 | −17,0 | 3,65 |
| 8 | 1,381 | 1,491 | −44,3 | −51,9 | 7,27 |

**Tabela 2.** MCC isotrópico (bloco A). [atualizar depois da nova rodada com o OCR corrigido]

| série | S | m |
|---|---|---|
| MCC CIU (OCR efetivo) | 0,277 | 0,78 |
| MCC CK0U | 0,255 | 0,84 |
| HS CIU / CK0U | 0,395 / 0,310 | 0,14 / 0,35 |

**Tabela 3.** Ajustes SHANSEP (su/σ'v0 = S·OCRᵐ).

![Fig. 4](figuras/plaxis_C_modelos_x_OCR.png)

[completar: na PA, Δu sobe primeiro (fase elástica) e depois fica negativo; trajetória passa do pico no lado seco e
volta à CSL; HS = MC na PA; HS small contrátil]

## 5 CONCLUSÕES

[CONCLUSÕES — o que colocar: 3 a 4 conclusões com números; recomendação sobre o OCR no SoilTest; 0,4 página]

## AGRADECIMENTOS

[AGRADECIMENTOS — opcional; instituições, licenças de software, quem cedeu dados]

## REFERÊNCIAS BIBLIOGRÁFICAS

[REFERÊNCIAS — ABNT NBR 6023, ordem alfabética; só o que for citado no texto. Lista de trabalho em [`referencias/REFERENCIAS.md`](referencias/REFERENCIAS.md)]

## Orçamento de páginas (meta: 8 páginas no template)

| parte | páginas | figuras/tabelas |
|---|---|---|
| Título, resumo, abstract | 0,6 | — |
| 1 Introdução | 0,6 | — |
| 2 Fundamentação | 1,0 | — |
| 3 Metodologia | 1,2 | Tabela 1 |
| 4 Resultados | 3,3 | Figs. 1–4, Tabelas 2–3 |
| 5 Conclusões | 0,4 | — |
| Referências | 0,9 | — |

