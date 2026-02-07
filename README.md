# Cronologia Bíblica

Este projeto gera:

*   Uma árvore genealógica em PNG.
*   Uma timeline interativa em HTML (Plotly) e, quando possível, uma PNG.
*   Um relatório de inconsistências dos dados.

## Estrutura do Projeto

```
.
├── src/cronologia_biblia/       # Código-fonte principal
│   ├── __init__.py
│   └── main.py                  # Funções de processamento
├── data/                        # Dados de entrada
│   └── cronologia.xlsx
├── output/                      # Arquivos gerados
│   ├── arvore_genealogica.png
│   ├── timeline.html
│   ├── timeline.png
│   └── cronologia_report.txt
├── tests/                       # Testes unitários
│   ├── __init__.py
│   └── test_main.py
├── docs/                        # Documentação adicional
├── main.py                      # Entry point
├── pyproject.toml              # Metadados do projeto
├── .gitignore
└── README.md                    # Este arquivo
```

## Requisitos

*   Python 3.10+
*   uv (gerenciador de ambientes)
*   Arquivo cronologia.xlsx na pasta `data/`

## Instalar dependências

Usando o uv:

```
uv sync
```

Para instalar apenas as dependências base:

```
uv pip install pandas plotly graphviz openpyxl
```

Para rodar testes, instale extras:

```
uv pip install ".[test]"
```

## Executar

```
uv run python main.py
```

Arquivos gerados em `output/`:

*   `arvore_genealogica.png` - Árvore genealógica (Graphviz)
*   `timeline.html` - Timeline interativa (Plotly)
*   `timeline.png` - Timeline estática (se Kaleido disponível)
*   `cronologia_report.txt` - Relatório de validação

## Relatório de Inconsistências

O arquivo `cronologia_report.txt` inclui:

*   Registros sem ID
*   IDs duplicados
*   Pais inexistentes
*   Anos inválidos (morte \< nascimento)
*   Registros com anos incompletos

## Testes

```
uv run python -m pytest -q
```

Resultado esperado: **3 passed**

## Observações Técnicas

*   **Kaleido/Chromium**: O export PNG da timeline requer o Kaleido (chrome rendering). Se não estiver disponível, apenas o HTML é gerado (funcionalidade não afetada).
*   **Raiz da Linhagem**: Por padrão, a árvore e timeline mostram apenas descendentes de "Adão". Para mudar, edite `ROOT_NAME` em `src/cronologia_biblia/main.py` linha 15.
*   **Formato de Entrada**: Espera coluna `Antepassado` (nome), `ID pai`, `Tempo de vida`, `Ano de nascimento`, `Ano de morte`, e opcionalmente `Marco` para eventos especiais.
*   registros sem anos completos

## Testes

Para rodar os testes:

```
uv run python -m pytest -q
```

## Observacoes

*   O PNG da timeline requer Kaleido e Chromium. Se faltar, o HTML ainda sera gerado.
*   A linhagem filtrada e definida por ROOT\_NAME em main.py.