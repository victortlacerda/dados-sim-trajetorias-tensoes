# Lote CU no PLAXIS SoilTest (versão 2)

Dê dois cliques em **`RODAR_TUDO_PLAXIS.bat`**.

1. Ele abre o PLAXIS 2D Input com o servidor de scripts na porta 10000, com a senha de `..\geo-dados-sim\senha_plaxis.txt`. Clique em *Continue* no aviso de licença e aperte uma tecla na janela preta.
2. Para cada modelo, ele cria o material no Input, abre o SoilTest com `g_i.soiltest(material)`, roda os casos e fecha a janela.
3. No fim, compara com o Python e gera as figuras e o `plaxis_soiltest\relatorio_plaxis.md`.

## De onde vem o código
O `plaxis\plaxis_soiltest_auto.py` é cópia **sem alteração** do módulo validado no PLAXIS real (repositório `plaxis3d-automacao/soiltest`, commit d1b299f). O `soiltest_cu.py` usa as funções dele: `criar_material`, `abrir_soiltest`, `aplicar`, `sigma0`, `ler_triaxial` e `fechar_soiltest`.

## Proteção contra rodada errada
Antes de calcular, cada caso lê de volta o que o SoilTest aceitou: Behaviour, Consolidation, K0, CellPressure, MaximumStrain, Steps e PreconsolidationPressure. Se algo não bater, o caso **falha** em vez de gravar resultado errado. Também falha se a deformação final não for 20 % ou se Δu ficar zero (ensaio drenado).

## Casos (32)
| Bloco | O que é | Casos |
|---|---|---|
| A | MCC CIU, OCR 1, 2, 4 e 8, p'c = 400 kPa. Confere o `cu_ocr_mcc.py` | 4 |
| B | MCC CK0U, OCR 1, 2, 4 e 8, σ'p vertical = 400 kPa, K0 de Mayne & Kulhawy | 4 |
| C | MC, HS e HSsmall em CIU e CK0U, OCR 1, 2, 4 e 8 | 24 |

Ficaram de fora:
- **SSC:** o modelo não está mapeado no `plaxis_soiltest_auto.py`.
- **B de Skempton variável:** o SoilTest não expõe o B. Ele usa νu = 0,495, que dá B ≈ 0,98; isso já foi medido no passo 11 da referência (Δu = 16,30 para Δp = 16,67).

## Parar e continuar
- Para parar: crie `PARAR.txt` nesta pasta.
- Para continuar: apague o arquivo e rode de novo (os casos já concluídos são pulados).
- Para refazer tudo: `plaxis\soiltest_cu.py lote --refazer`.

## Saídas
- `plaxis_soiltest\casos\<id>.csv` e `.json`: curva com sinais de engenharia (compressão +, Δu = −PExcess) e o que foi lido de volta do SoilTest.
- `plaxis_soiltest\log_soiltest.txt`, `resumo_plaxis.csv`, `relatorio_plaxis.md`.
- `figuras\plaxis_A_python_x_plaxis.png`, `plaxis_B_CIU_x_CK0U.png`, `plaxis_C_modelos_x_OCR.png`.

A pasta antiga `plaxis_resultados\` é da versão 1, que rodou **drenado e até 10 %**. Os resultados dela são inválidos e a pasta pode ser apagada. O `plaxis\nomes_plaxis.json` também é da versão 1 e não é mais usado.
