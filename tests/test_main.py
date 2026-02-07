import pandas as pd

from src.cronologia_biblia.main import carregar_dados, filtrar_linhagem, gerar_relatorio


def test_carregar_dados_maps_columns(tmp_path):
    df = pd.DataFrame(
        {
            "ID": [1, 2],
            "Antepassado": ["Adao", "Sete"],
            "ID pai": [pd.NA, 1],
            "Tempo de vida": [930, 912],
            "Ano de nascimento": [0, 130],
            "Ano de morte": [930, 1042],
        }
    )
    path = tmp_path / "cronologia.xlsx"
    df.to_excel(path, index=False)

    loaded = carregar_dados(path)

    assert "Nome" in loaded.columns
    assert "ID_Pai" in loaded.columns
    assert "Tempo_Vida" in loaded.columns
    assert "Ano_Nascimento" in loaded.columns
    assert "Ano_Morte" in loaded.columns
    assert "Label" in loaded.columns
    assert loaded["Label"].notna().all()


def test_filtrar_linhagem_por_raiz():
    df = pd.DataFrame(
        {
            "ID": [1, 2, 3, 4],
            "Nome": ["Adao", "Sete", "Enos", "Outro"],
            "ID_Pai": [pd.NA, 1, 2, pd.NA],
        }
    )
    filtered = filtrar_linhagem(df, "Adao")
    assert set(filtered["ID"].tolist()) == {1, 2, 3}


def test_gerar_relatorio(tmp_path):
    df = pd.DataFrame(
        {
            "ID": [1, 1, 3],
            "Nome": ["A", "A2", "B"],
            "ID_Pai": [pd.NA, 99, 1],
            "Ano_Nascimento": [10, 20, pd.NA],
            "Ano_Morte": [5, 30, pd.NA],
        }
    )

    report_path = tmp_path / "relatorio.txt"
    gerar_relatorio(df, report_path)
    content = report_path.read_text(encoding="utf-8")

    assert "Total de registros" in content
    assert "IDs duplicados" in content
    assert "Pais não encontrados" in content
    assert "Datas inválidas" in content
    assert "Registros sem anos completos" in content
