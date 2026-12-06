# Resultados — PLAXIS SoilTest, rodada de 05/12/2026

32 triaxiais CU no PLAXIS SoilTest. Todos os ajustes foram conferidos pela leitura de volta antes de calcular: não drenado, 20 %, 200 passos, K0 e σ'p. Script: `plaxis/soiltest_cu.py`, sobre o `plaxis_soiltest_auto.py` do plaxis3d-automacao. A comparação é do `scripts/comparar_plaxis.py`.

## 1. MCC isotrópico × Python (bloco A)

| OCR | su/p'0 PLAXIS | su/p'0 Python | erro | Δu_f PLAXIS | Δu_f Python | OCR efetivo |
|---|---|---|---|---|---|---|
| 1 | 0,283 | 0,283 | +0,25 % | +245,3 | +245,6 | 1,00 |
| 2 | 0,458 | 0,492 | −6,9 % | +75,0 | +65,6 | 1,83 |
| 4 | 0,795 | 0,857 | −7,1 % | −8,6 | −17,0 | 3,65 |
| 8 | 1,381 | 1,491 | −7,4 % | −44,3 | −51,9 | 7,27 |

- **NA confere o Python:** erro de 0,25 % em su e 0,3 kPa em Δu. A curva inteira coincide nos espaços Cambridge e MIT (Lambe) e em q × εa e Δu × εa (`figuras/plaxis_A_python_x_plaxis.png`).
- **Na PA, o PLAXIS usa um OCR efetivo de 0,911 × o nominal.** A causa foi identificada: o SoilTest lê `PreconsolidationPressure` como **σ'p vertical** e leva esse valor até a elipse pelo **K0nc do próprio MCC**, não por Jaky.
  - Pela regra de fluxo associada, a razão de tensões no K0 é η = (−3 + √(9 + 4M²))/2 = 0,294. Isso dá K0nc = (3 − η)/(3 + 2η) = **0,754**, contra 0,577 de Jaky.
  - Com isso, p'c = σ'p·[(1 + 2K0)/3 + 3(1 − K0)²/(M²(1 + 2K0))] = **0,911 σ'p**. A previsão dá OCR 1,82 / 3,64 / 7,29, e o medido foi 1,83 / 3,65 / 7,27.
  - Rodado com o OCR efetivo, o Python reproduz o PLAXIS: Δu_f de 74,9 contra 75,0 e de −44,4 contra −44,3.
  - **Correção:** `precons_iso = "k0nc_mcc"` no config, que entra com σ'p = p'c/0,911 = 439 kPa. Falta rodar de novo o bloco A.
- **Comportamento PA confirmado no PLAXIS:** nos OCR 4 e 8, Δu primeiro sobe (+51 e +40 kPa em εa ≈ 2–3 %, fase elástica com Δu = Δp), depois cai e fica negativo. A trajetória cruza a CSL em εa ≈ 1 %, passa do pico (lado seco) e volta à CSL pela direita.

## 2. MC (bloco C)
- su/p'0 = 0,495 em qualquer OCR e adensamento (o Python dá 0,492), com Af = 0,328 em todos os casos. O OCR não entra no MC: a σ'p é somente leitura.
- **Isso confirma o estudo do B de Skempton:** com ν' = 0,25, o νu padrão de 0,495 equivale a B = 0,983, e o A elástico vira B/3 = 0,328. O valor medido é exatamente esse.

## 3. HS e HSsmall (bloco C)
| | HS CIU | HSsmall CIU | Python (estudo CU × modelos) |
|---|---|---|---|
| su/p'0, NA | 0,359 | 0,349 | 0,345 |
| Af, NA | 0,709 | 0,751 | 0,697 |
| su/p'0, OCR 2–8 | 0,495 (= MC) | 0,438 | — |
| Af, OCR 2–8 | 0,329 (= MC) | 0,46 | — |

- **O HS com ψ = 0 não "vê" o OCR na resistência não drenada.** Na PA o cap fica inativo, e o mecanismo de cisalhamento com ψ = 0 não gera variação de volume plástica. Com isso a trajetória sobe na vertical até a linha MC, e su/p'0 = M/2 independe do OCR. No ajuste SHANSEP isso aparece como m = 0,14 (CIU), contra m ≈ 0,8 do MCC e de Ladd & Foott.
- **O HSsmall é diferente do HS no PLAXIS,** embora no Python os dois coincidam na ruptura. A regra de dilatância do HSsmall gera contração: Af = 0,46 na PA e 0,751 na NA. Isso **corrige o estudo Af × OCR**, em que a reconstrução Li & Dafalias dava Af ≈ 0,86 para a PA e estava marcada para conferir no SoilTest. O valor real é 0,46.
- No HS e no HSsmall a ruptura só chega em εa ≈ 16–17 %, pelo E50 baixo (2 MPa). No MC ela vem em 0,5–3,5 %.
- O `UseDefaults = False` libera o RF e o K0NC: os dois foram aceitos (0,9 e 0,577). Isso estava como "não verificado" na referência do SoilTest.

## 4. CK0U (blocos B e C)
- MCC CK0U: su/σ'v0 = 0,260 / 0,448 / 0,821 / 1,487, com ajuste SHANSEP S = 0,255 e m = 0,84. Está perto de Ladd & Foott (S ≈ 0,22, m ≈ 0,8).
- **Inconsistência na NA do MCC:** o K0 de Jaky (0,577) não é o K0nc do MCC (0,754). O estado inicial fica acima da linha K0 do modelo, e o Af sai 2,31 porque o Δq é pequeno (q0 = 169 kPa). Para o artigo, use o K0nc do MCC no CK0U do MCC, ou mostre isso de propósito como limitação do MCC isotrópico.
- No HS e no MC, a mudança de su/σ'v0 com o OCR no CK0U vem só de p'0/σ'v0 = (1 + 2K0)/3. O su/p'0 continua constante.

## 5. Ajustes SHANSEP (su/σ'v0 = S·OCRᵐ, pico)
| Série | S | m |
|---|---|---|
| MCC CIU (OCR efetivo 0,91×) | 0,277 | 0,78 |
| MCC CK0U | 0,255 | 0,84 |
| HS CIU / CK0U | 0,395 / 0,310 | 0,14 / 0,35 |
| HSsmall CIU / CK0U | 0,373 / 0,295 | 0,10 / 0,31 |
| MC CIU | 0,495 | 0,00 |

## Mensagem para o artigo
Só os modelos de estado crítico (MCC aqui) reproduzem a física de NA × PA: a trajetória vai para a esquerda na NA e para a direita na PA, Δu fica negativo na PA e su cresce com OCR^Λ. O HS (ψ = 0) e o MC, que são os modelos mais usados em projeto, dão o mesmo su/p'0 para qualquer OCR. Na prática, um projeto em argila PA com HS em Undrained A **subestima** o su (OCR 8: 0,50 contra 1,49 no MCC), e o erro cresce com o OCR. Na NA, o MC **superestima** o su em 75 %.
