# Guia de Estrutura de Pastas

## Visão Geral

O projeto segue as boas práticas de organização Python, separando código-fonte, testes, dados e outputs gerados.

## Descripção de Cada Diretório

### `src/cronologia_biblia/`

**Código-fonte principal do projeto**

*   `__init__.py` - Metadados do pacote (versão, descrição)
*   `main.py` - Módulo principal com todas as funções:
    *   `carregar_dados()` - Carrega e normaliza dados de Excel
    *   `filtrar_linhagem()` - Filtra genealogia por ancestral específico
    *   `gerar_relatorio()` - Valida dados e gera relatório
    *   `gerar_arvore()` - Cria árvore genealógica (Graphviz)
    *   `gerar_timeline()` - Cria timeline interativa (Plotly)
    *   `main()` - Orquestra o pipeline completo

**Entry point local**: `/main.py` (chama as funções daqui)

### `data/`

**Dados de entrada**

*   `cronologia.xlsx` - Arquivo Excel com dados genealógicos
    *   Colunas esperadas: ID, Antepassado, ID pai, Tempo de vida, Ano de nascimento, Ano de morte, Marco, Rótulo

### `output/`

**Arquivos gerados** (criado automaticamente ao executar `python main.py`)

*   `arvore_genealogica.png` - Diagrama da árvore genealógica
*   `timeline.html` - Timeline interativa (Plotly)
*   `timeline.png` - Timeline estática (PNG)
*   `cronologia_report.txt` - Relatório de validação

**Nota**: Estes arquivos são ignorados pelo Git (veja `.gitignore`)

### `tests/`

**Testes unitários (pytest)**

*   `__init__.py` - Marca como pacote Python
*   `test_main.py` - Suite de testes:
    *   `test_carregar_dados_maps_columns()` - Testa mapeamento de colunas
    *   `test_filtrar_linhagem_por_raiz()` - Testa filtragem de ancestrais
    *   `test_gerar_relatorio()` - Testa geração de relatório

**Executar**: `uv run python -m pytest -q`

### `docs/`

**Documentação adicional** (reservado para expansão futura)

## Arquivos na Raiz

*   `main.py` - **Entry point único** que importa de `src/cronologia_biblia/main.py`
*   `pyproject.toml` - Metadados do projeto (dependências, versão)
*   `README.md` - Documentação principal
*   `.gitignore` - Configuração de arquivos ignorados pelo Git
*   `uv.lock` - Lock file para ambiente reprodutível (gerado por `uv`)

## Fluxo de Execução

```
main.py (entry point)
    ↓
src/cronologia_biblia/main.py (implementação)
    ├─ carregar_dados() ← data/cronologia.xlsx
    ├─ filtrar_linhagem()
    ├─ gerar_relatorio() → output/cronologia_report.txt
    ├─ gerar_arvore() → output/arvore_genealogica.png
    └─ gerar_timeline() → output/timeline.{html,png}
```

## Instalação & Execução

```
# Sincronizar ambiente
uv sync

# Executar pipeline completo
uv run python main.py

# Rodar testes
uv run python -m pytest -q

# Limpar outputs
rm -rf output/*
```

## Boas Práticas Aplicadas

✅ **Separação de responsabilidades**: Código em `src/`, dados em `data/`, testes em `tests/`, outputs em `output/`  
✅ **Entry point único**: `main.py` na raiz para simplicidade  
✅ **Package structure**: `src/cronologia_biblia/` permite importar como módulo Python  
✅ **Ignore rules**: `.gitignore` exclui outputs gerados, `.venv/`, cache  
✅ **Documentação**: README atualizado, docstrings nas funções  
✅ **Testes**: pytest suite com cobertura das funções principais  
✅ **Versionamento**: `pyproject.toml` com dependências declaradas

## Próximos Passos (Opcional)

*   Adicionar mais testes para cobertura de edge cases
*   Adicionar CLI arguments para ROOT\_NAME configurável
*   Expandir `docs/` com guias detalhados
*   Adicionar CI/CD pipeline (GitHub Actions)