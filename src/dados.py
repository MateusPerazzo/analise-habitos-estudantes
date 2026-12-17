from pathlib import Path

import duckdb
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CAMINHO_CSV = RAIZ / "data/raw/habitos_e_desempenho_estudantil.csv"

ORDEM_FAIXAS: dict[str, list[str]] = {
    "faixa_estudo": [
        "< 1 h", "1–2 h", "2–3 h", "3–4 h", "4–5 h", "5–6 h", "6 h ou mais"
    ],
    "faixa_saude_mental": ["Baixa (1–3)", "Média (4–7)", "Alta (8–10)"],
    "faixa_entretenimento": ["< 3 h", "3–6 h", "6 h ou mais"],
    "faixa_sono": ["< 5 h", "5–6 h", "6–7 h", "7–8 h", "8 h ou mais"],
    "faixa_nota": ["< 40", "40–49", "50–59", "60–69", "70–79", "80–89", "90–100"],
}


def conectar(caminho_csv: Path = CAMINHO_CSV) -> duckdb.DuckDBPyConnection:
    """Carrega o CSV como texto e executa as transformações em memória."""
    caminho = caminho_csv.as_posix().replace("'", "''")
    conexao = duckdb.connect(":memory:")
    try:
        conexao.execute(f"""
            CREATE TABLE raw_alunos AS
            SELECT * FROM read_csv('{caminho}', header = true, all_varchar = true)
        """)
        arquivos = (RAIZ / "sql").glob("*.sql")
        for arquivo in sorted(arquivos, key=lambda item: int(item.stem.split("_")[0])):
            if arquivo.name != "03_qualidade.sql":
                conexao.execute(arquivo.read_text(encoding="utf-8"))
    except Exception:
        conexao.close()
        raise
    return conexao


def carregar_alunos(con: duckdb.DuckDBPyConnection | None = None) -> pd.DataFrame:
    """Lê a tabela analítica e mantém aberta a conexão fornecida."""
    consulta = "SELECT * FROM alunos_analitico"
    if con is not None:
        return con.execute(consulta).df()
    with conectar() as conexao:
        return conexao.execute(consulta).df()


def rodar_testes_qualidade(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Retorna a contagem de falhas de cada teste de qualidade."""
    consulta = (RAIZ / "sql/03_qualidade.sql").read_text(encoding="utf-8")
    return con.execute(consulta).df()
