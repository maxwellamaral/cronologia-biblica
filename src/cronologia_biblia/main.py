import os
import sys
import pandas as pd
from pathlib import Path
from graphviz import Digraph

# Determinar diretórios
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

# Criar output dir se não existir
OUTPUT_DIR.mkdir(exist_ok=True)

ROOT_NAME = 'Adão'
REPORT_PATH = OUTPUT_DIR / 'cronologia_report.txt'

def carregar_dados(path='cronologia.xlsx'):
    """Carrega dados do arquivo Excel e normaliza as colunas."""
    # Se path é relativo, procurar em data/
    if isinstance(path, str) and not os.path.isabs(path):
        path_obj = DATA_DIR / path
        if path_obj.exists():
            path = path_obj

    if not os.path.exists(path):
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")

    df = pd.read_excel(path)
    col_map = {
        'Antepassado': 'Nome',
        'ID pai': 'ID_Pai',
        'Tempo de vida': 'Tempo_Vida',
        'Ano de nascimento': 'Ano_Nascimento',
        'Ano de morte': 'Ano_Morte',
        'Rótulo': 'Label'
    }
    df = df.rename(columns=col_map)

    required = {'ID', 'Nome'}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {sorted(missing)}")

    # Normalizar tipos
    for col in ['ID', 'ID_Pai', 'Tempo_Vida', 'Ano_Nascimento', 'Ano_Morte', 'Marco']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Calcular colunas faltantes, se possivel
    if 'Ano_Morte' not in df.columns and 'Ano_Nascimento' in df.columns and 'Tempo_Vida' in df.columns:
        df['Ano_Morte'] = df['Ano_Nascimento'] + df['Tempo_Vida']
    if 'Tempo_Vida' not in df.columns and 'Ano_Nascimento' in df.columns and 'Ano_Morte' in df.columns:
        df['Tempo_Vida'] = df['Ano_Morte'] - df['Ano_Nascimento']

    # Rótulo para o grafico (usa Label se já existir na planilha)
    if 'Label' not in df.columns and 'Ano_Nascimento' in df.columns and 'Ano_Morte' in df.columns:
        df['Label'] = df['Nome'] + '\n(' + df['Ano_Nascimento'].astype('Int64').astype(str) + ' - ' + df['Ano_Morte'].astype('Int64').astype(str) + ')'

    # Remover linhas sem IDs ou nomes validos
    df = df[df['ID'].notna() & df['Nome'].notna()].copy()
    return df


def filtrar_linhagem(df, root_name):
    """Filtra a genealogia por uma raiz específica (depth-first)."""
    if 'ID_Pai' not in df.columns:
        return df

    mask = df['Nome'].astype(str).str.lower() == str(root_name).lower()
    roots = df[mask]
    if roots.empty:
        raise ValueError(f"Raiz da linhagem não encontrada: {root_name}")

    root_id = roots.iloc[0]['ID']
    children_map = df.groupby('ID_Pai')['ID'].apply(list).to_dict()
    stack = [root_id]
    keep = set()

    while stack:
        current = stack.pop()
        if pd.isna(current) or current in keep:
            continue
        keep.add(current)
        for child_id in children_map.get(current, []):
            stack.append(child_id)

    return df[df['ID'].isin(keep)].copy()


def gerar_relatorio(df, path):
    """Gera relatório de validação dos dados."""
    lines = []
    lines.append(f"Total de registros: {len(df)}")

    missing_id = df[df['ID'].isna()]
    if not missing_id.empty:
        lines.append(f"Registros sem ID: {len(missing_id)}")

    duplicate_ids = df[df['ID'].duplicated(keep=False)]
    if not duplicate_ids.empty:
        lines.append(f"IDs duplicados: {duplicate_ids['ID'].nunique()}")

    if 'ID_Pai' in df.columns:
        missing_parent = df[df['ID_Pai'].notna() & ~df['ID_Pai'].isin(df['ID'])]
        if not missing_parent.empty:
            lines.append(f"Pais não encontrados: {len(missing_parent)}")

    if {'Ano_Nascimento', 'Ano_Morte'}.issubset(df.columns):
        invalid_years = df[df['Ano_Morte'] < df['Ano_Nascimento']]
        if not invalid_years.empty:
            lines.append(f"Datas inválidas (morte < nascimento): {len(invalid_years)}")

    missing_years = df[df['Ano_Nascimento'].isna() | df['Ano_Morte'].isna()]
    if not missing_years.empty:
        lines.append(f"Registros sem anos completos: {len(missing_years)}")

    with open(path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines) + "\n")


def gerar_arvore(df):
    """Gera árvore genealógica em formato Graphviz PNG."""
    dot = Digraph(comment='Genealogia')
    dot.attr(rankdir='TB')  # Top to Bottom
    
    # Adicionar Nós
    for index, row in df.iterrows():
        dot.node(str(row['ID']), row['Label'], shape='box', style='filled', fillcolor='lightblue')
        
    # Adicionar Arestas
    for index, row in df.iterrows():
        if pd.notna(row['ID_Pai']):
            pai_id = str(int(row['ID_Pai']))
            filho_id = str(row['ID'])
            dot.edge(pai_id, filho_id)
            
    # Salvar para output/
    output_file = OUTPUT_DIR / 'arvore_genealogica'
    dot.render(str(output_file), view=False, format='png')


def gerar_timeline(df):
    """Gera linha do tempo interativa com Plotly."""
    # Garantir tipos numéricos e calcular duração
    df = df.copy()
    df['Ano_Nascimento'] = pd.to_numeric(df['Ano_Nascimento'])
    df['Ano_Morte'] = pd.to_numeric(df['Ano_Morte'])
    df['Duration'] = df['Ano_Morte'] - df['Ano_Nascimento']

    # Construir timeline com Plotly
    import plotly.graph_objects as go

    fig = go.Figure()
    for _, row in df.iterrows():
        tempo_vida = ""
        if pd.notna(row.get('Tempo_Vida')):
            tempo_vida = str(int(row['Tempo_Vida']))
        fig.add_trace(go.Bar(
            x=[row['Duration']],
            y=[row['Nome']],
            base=[row['Ano_Nascimento']],
            orientation='h',
            marker={'color': row['Tempo_Vida'], 'colorscale': 'Plasma', 'showscale': False},
            name=row['Nome'],
            showlegend=False,
            text=[tempo_vida],
            textposition='inside',
            insidetextanchor='middle',
            textfont=dict(color='white', size=12),
            hovertemplate=f"{row['Nome']}: {int(row['Ano_Nascimento'])} - {int(row['Ano_Morte'])}<extra></extra>"
        ))

    # Marcadores para coluna Marco
    if 'Marco' in df.columns:
        marco_df = df[df['Marco'].notna()]
        if not marco_df.empty:
            fig.add_trace(go.Scatter(
                x=marco_df['Marco'],
                y=marco_df['Nome'],
                mode='markers',
                marker=dict(color='black', size=8, symbol='x'),
                name='Marco',
                showlegend=False
            ))

    # Layout
    x_min = int(df['Ano_Nascimento'].min()) - 10
    x_max = int(df['Ano_Morte'].max()) + 10
    fig.update_layout(title='Linha do Tempo Bíblica',
                      xaxis=dict(type='linear', title='Ano', range=[x_min, x_max], dtick=100,
                                 showgrid=True, gridcolor='#d9e1ec', gridwidth=1),
                      yaxis=dict(autorange='reversed'),
                      margin=dict(r=120))

    # Gerar HTML interativo
    html_file = OUTPUT_DIR / 'timeline.html'
    fig.write_html(str(html_file))

    # Tentar gerar PNG
    try:
        png_file = OUTPUT_DIR / 'timeline.png'
        fig.write_image(str(png_file))
    except Exception as e:
        try:
            import kaleido
            try:
                kaleido.get_chrome_sync()
                png_file = OUTPUT_DIR / 'timeline.png'
                fig.write_image(str(png_file))
                return
            except Exception:
                pass
        except Exception:
            pass


def main():
    """Orquestra o processamento completo."""
    df = carregar_dados()
    df = filtrar_linhagem(df, ROOT_NAME)
    gerar_relatorio(df, REPORT_PATH)

    gerar_arvore(df)
    gerar_timeline(df)
    
    outputs = []
    if (OUTPUT_DIR / 'arvore_genealogica.png').exists():
        outputs.append('arvore_genealogica.png')
    if (OUTPUT_DIR / 'timeline.png').exists():
        outputs.append('timeline.png')
    if (OUTPUT_DIR / 'timeline.html').exists():
        outputs.append('timeline.html')
    if outputs:
        print("Arquivos gerados em output/: " + ", ".join(outputs))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Erro: {e}. (Verifique se o Graphviz está instalado no sistema)")
