# Registro de decisões — dados-sim-trajetorias-tensoes

Cada entrada diz **o que** foi decidido, **por quê** e **onde** está no repositório.

### D01 — Mesmo solo e mesmo ensaio variando só o OCR
- **Por quê:** qualquer diferença vem da história de tensões
- **Onde:** `scripts/cu_ocr_mcc.py`

### D02 — Plotar sempre nos espaços MIT (Lambe) e Cambridge (preferência do autor: nomes MIT e Cambridge)
- **Por quê:** os dois são usados na prática brasileira
- **Onde:** figuras

### D03 — Conferir todos os ajustes do SoilTest por leitura de volta antes de calcular
- **Por quê:** a primeira campanha saiu inválida por ajuste não aplicado
- **Onde:** `plaxis/soiltest_cu.py`, `plaxis_resultados/INVALIDO.txt`

### D04 — Primeira campanha (plaxis_resultados/) mantida e marcada como inválida
- **Por quê:** histórico do erro e do diagnóstico
- **Onde:** `plaxis_resultados/INVALIDO.txt`, `diagnostico_soiltest.txt`

### D05 — Correção do OCR: `precons_iso = "k0nc_mcc"` (σ'p = p'c/0,911)
- **Por quê:** o SoilTest leva σ'p vertical à elipse pelo K0nc do MCC (0,754), não por Jaky
- **Onde:** `plaxis/config_soiltest.json`, `RESULTADOS_PLAXIS.md`

### D06 — `UseDefaults = False` para liberar Rf e K0NC no HS
- **Por quê:** o padrão travava os dois valores
- **Onde:** `plaxis/soiltest_cu.py`

### D07 — Curvas brutas por caso do SoilTest (`casos/*.csv`) ficam no PC; vão para o GitHub o resumo e as figuras
- **Por quê:** reduzir o repositório; regeneráveis pelo script
- **Onde:** `plaxis_soiltest/resumo_plaxis.csv`

### D08 — Estrutura padrão da série artigos-dados (README = introdução + rascunho do artigo; ROADMAP.md; DECISOES.md; docs/; figuras/; referencias/)
- **Por quê:** deixar todos os repositórios com a mesma cara e o artigo pronto para preencher no formato COBRAMSEG 2026
- **Onde:** raiz do repositório; regras em docs/COBRAMSEG2026.md

### D09 — O README técnico anterior foi preservado em docs/README_tecnico.md (links corrigidos)
- **Por quê:** o README da raiz passou a ser o texto do artigo; o manual de uso continua disponível
- **Onde:** docs/README_tecnico.md

### D10 — figuras/ guarda cópias numeradas na ordem do artigo; os scripts não foram alterados
- **Por quê:** organizar as imagens sem arriscar quebrar caminhos dos scripts já validados
- **Onde:** figuras/README.md (índice com legenda, origem e script) e organizar_figuras.py
