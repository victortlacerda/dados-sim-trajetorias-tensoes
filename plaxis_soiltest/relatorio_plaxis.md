# Conferência PLAXIS SoilTest × Python

## Bloco A — MCC CIU (meta: |erro su| < 2 %)

| OCR | su_fim/p'0 PLAXIS | Python | erro su (%) | Δu_f PLAXIS | Python | OCR equivalente | σ'p aplicada |
|---|---|---|---|---|---|---|---|
| 1 | 0.283 | 0.283 | 0.25 | 245.3 | 245.6 | 1.00 | 0.0 |
| 2 | 0.458 | 0.492 | -6.94 | 75.0 | 65.6 | 1.83 | 400.0 |
| 4 | 0.795 | 0.857 | -7.14 | -8.6 | -17.0 | 3.65 | 400.0 |
| 8 | 1.381 | 1.491 | -7.41 | -44.3 | -51.9 | 7.27 | 400.0 |

OCR equivalente: OCR isotrópico que o PLAXIS efetivamente usou, deduzido do su no estado crítico. Se ficar longe do nominal, o PLAXIS interpreta a PreconsolidationPressure do MCC de outro jeito (por exemplo, vertical com K0nc).

## Bloco C — NA CIU contra o estudo CU × modelos constitutivos

| Modelo | su/p'0 PLAXIS | Python (estudo) | Af PLAXIS | Python (estudo) |
|---|---|---|---|---|
| HS | 0.359 | 0.345 | 0.709 | 0.697 |
| HSsmall | 0.349 | 0.345 | 0.751 | 0.697 |
| MC | 0.495 | 0.492 | 0.328 | 0.333 |

## Todos os casos

| Caso | su_pico/σ'v0 | su_pico/p'0 | Af | p'f/p'0 |
|---|---|---|---|---|
| B_MCC_k0_OCR1 | 0.260 | 0.361 | 2.311 | 0.734 |
| B_MCC_k0_OCR2 | 0.448 | 0.527 | 0.257 | 1.060 |
| B_MCC_k0_OCR4 | 0.821 | 0.801 | -0.033 | 1.585 |
| B_MCC_k0_OCR8 | 1.487 | 1.180 | -0.179 | 2.336 |
| C_HS_iso_OCR1 | 0.359 | 0.359 | 0.709 | 0.730 |
| C_HS_iso_OCR2 | 0.495 | 0.495 | 0.329 | 1.004 |
| C_HS_iso_OCR4 | 0.495 | 0.495 | 0.329 | 1.004 |
| C_HS_iso_OCR8 | 0.496 | 0.496 | 0.329 | 1.004 |
| C_HS_k0_OCR1 | 0.297 | 0.413 | 1.007 | 0.840 |
| C_HS_k0_OCR2 | 0.420 | 0.494 | 0.329 | 1.003 |
| C_HS_k0_OCR4 | 0.508 | 0.495 | 0.329 | 1.005 |
| C_HS_k0_OCR8 | 0.626 | 0.496 | 0.329 | 1.006 |
| C_HSsmall_iso_OCR1 | 0.349 | 0.349 | 0.751 | 0.709 |
| C_HSsmall_iso_OCR2 | 0.438 | 0.438 | 0.460 | 0.889 |
| C_HSsmall_iso_OCR4 | 0.438 | 0.438 | 0.460 | 0.889 |
| C_HSsmall_iso_OCR8 | 0.439 | 0.439 | 0.460 | 0.889 |
| C_HSsmall_k0_OCR1 | 0.291 | 0.405 | 1.140 | 0.822 |
| C_HSsmall_k0_OCR2 | 0.373 | 0.439 | 0.510 | 0.892 |
| C_HSsmall_k0_OCR4 | 0.449 | 0.438 | 0.455 | 0.889 |
| C_HSsmall_k0_OCR8 | 0.557 | 0.442 | 0.421 | 0.895 |
| C_MC_iso_OCR1 | 0.495 | 0.495 | 0.328 | 1.006 |
| C_MC_iso_OCR2 | 0.495 | 0.495 | 0.328 | 1.006 |
| C_MC_iso_OCR4 | 0.496 | 0.496 | 0.328 | 1.006 |
| C_MC_iso_OCR8 | 0.497 | 0.497 | 0.328 | 1.006 |
| C_MC_k0_OCR1 | 0.354 | 0.493 | 0.328 | 1.002 |
| C_MC_k0_OCR2 | 0.420 | 0.495 | 0.328 | 1.004 |
| C_MC_k0_OCR4 | 0.508 | 0.496 | 0.328 | 1.006 |
| C_MC_k0_OCR8 | 0.627 | 0.497 | 0.328 | 1.007 |

## Figuras

- figuras/plaxis_A_python_x_plaxis.png
- figuras/plaxis_B_CIU_x_CK0U.png
- figuras/plaxis_C_modelos_x_OCR.png
