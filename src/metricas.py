from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

from src.dados import ORDEM_FAIXAS

VARIAVEIS_MODELO: list[str] = [
    "horas_estudo_dia",
    "saude_mental_nota",
    "horas_entretenimento",
    "horas_sono",
    "frequencia_exercicio",
    "frequencia_pct",
]

VARIAVEIS_CORRELACAO = [
    "idade",
    "horas_estudo_dia",
    "horas_redes_sociais",
    "horas_netflix",
    "horas_entretenimento",
    "frequencia_pct",
    "horas_sono",
    "frequencia_exercicio",
    "saude_mental_nota",
]


@dataclass
class ResultadoRegra:
    selecionados: int
    em_risco_selecionados: int
    total_em_risco: int
    acerto: float
    cobertura: float
    em_risco_fora: int
    nota_media: float | None
    capacidade: int | None
    cabe_na_capacidade: bool | None


def avaliar_regra(
    df: pd.DataFrame,
    max_horas_estudo: float | None = None,
    max_saude_mental: int | None = None,
    min_horas_entretenimento: float | None = None,
    nota_corte: float = 60,
    capacidade: int | None = None,
) -> ResultadoRegra:
    """Exige todos os critérios ativos. Sem critérios, ninguém é selecionado."""
    selecao = _filtrar_alunos(df, max_horas_estudo, max_saude_mental, min_horas_entretenimento)
    return _avaliar_selecao(df, selecao, nota_corte, capacidade)


def _filtrar_alunos(
    df: pd.DataFrame,
    max_horas_estudo: float | None = None,
    max_saude_mental: int | None = None,
    min_horas_entretenimento: float | None = None,
) -> pd.Series:
    filtros = (max_horas_estudo, max_saude_mental, min_horas_entretenimento)
    selecao = pd.Series(any(f is not None for f in filtros), index=df.index)
    if max_horas_estudo is not None:
        selecao &= df["horas_estudo_dia"] < max_horas_estudo
    if max_saude_mental is not None:
        selecao &= df["saude_mental_nota"] <= max_saude_mental
    if min_horas_entretenimento is not None:
        selecao &= df["horas_entretenimento"] >= min_horas_entretenimento

    return selecao


def _avaliar_selecao(
    df: pd.DataFrame, selecao: pd.Series, nota_corte: float, capacidade: int | None
) -> ResultadoRegra:
    em_risco = df["nota_prova"] < nota_corte
    total = int(em_risco.sum())
    selecionados = int(selecao.sum())
    alcancados = int((selecao & em_risco).sum())
    return ResultadoRegra(
        selecionados=selecionados,
        em_risco_selecionados=alcancados,
        total_em_risco=total,
        acerto=alcancados / selecionados if selecionados else 0.0,
        cobertura=alcancados / total if total else 0.0,
        em_risco_fora=total - alcancados,
        nota_media=float(df.loc[selecao, "nota_prova"].mean()) if selecionados else None,
        capacidade=capacidade,
        cabe_na_capacidade=selecionados <= capacidade if capacidade is not None else None,
    )


def comparar_limites_estudo(
    df: pd.DataFrame, limites: list[float], nota_corte: float = 60
) -> pd.DataFrame:
    linhas = []
    for limite in limites:
        regra = avaliar_regra(df, max_horas_estudo=limite, nota_corte=nota_corte)
        linhas.append((
            limite, regra.selecionados, regra.em_risco_selecionados,
            regra.acerto, regra.cobertura,
        ))
    return pd.DataFrame(linhas, columns=[
        "limite_horas", "selecionados", "em_risco_selecionados", "acerto", "cobertura"
    ])


def correlacoes_com_nota(df: pd.DataFrame) -> pd.DataFrame:
    dados = df[VARIAVEIS_CORRELACAO + ["nota_prova"]]
    correlacoes = pd.DataFrame({
        metodo: dados.corr(method=metodo)["nota_prova"].loc[VARIAVEIS_CORRELACAO]
        for metodo in ("pearson", "spearman")
    })
    return (
        correlacoes.sort_values("pearson", key=abs, ascending=False)
        .rename_axis("variavel")
        .reset_index()
    )


def medias_por_grupo(
    df: pd.DataFrame, coluna: str, nota_corte: float = 60
) -> pd.DataFrame:
    """Calcula a média e o percentual de notas abaixo do corte, de 0 a 100."""
    resumo = (
        df.assign(abaixo_corte=df["nota_prova"] < nota_corte)
        .groupby(coluna)
        .agg(
            alunos=("nota_prova", "size"),
            nota_media=("nota_prova", "mean"),
            pct_abaixo_corte=("abaixo_corte", "mean"),
        )
    )
    resumo["pct_abaixo_corte"] *= 100
    if coluna in ORDEM_FAIXAS:
        resumo = resumo.loc[[grupo for grupo in ORDEM_FAIXAS[coluna] if grupo in resumo.index]]
    return resumo.rename_axis("grupo").reset_index()


@dataclass
class ModeloNota:
    modelo: LinearRegression
    variaveis: list[str]
    mae: float
    mae_base: float
    r2: float


def treinar_modelo(df: pd.DataFrame, semente: int = 42) -> ModeloNota:
    modelo, _ = _treinar_e_separar_teste(df, semente)
    return modelo


def _treinar_e_separar_teste(
    df: pd.DataFrame, semente: int
) -> tuple[ModeloNota, pd.DataFrame]:
    treino, teste = train_test_split(df, test_size=0.2, random_state=semente)
    notas_treino, notas_teste = treino["nota_prova"], teste["nota_prova"]
    modelo = LinearRegression().fit(treino[VARIAVEIS_MODELO], notas_treino)
    previsoes = modelo.predict(teste[VARIAVEIS_MODELO])
    base = np.full(len(teste), notas_treino.mean())
    return ModeloNota(
        modelo=modelo,
        variaveis=VARIAVEIS_MODELO.copy(),
        mae=mean_absolute_error(notas_teste, previsoes),
        mae_base=mean_absolute_error(notas_teste, base),
        r2=r2_score(notas_teste, previsoes),
    ), teste


def estimar_nota(modelo: ModeloNota, habitos: dict[str, float]) -> float:
    for variavel in modelo.variaveis:
        if variavel not in habitos:
            raise ValueError(f"Falta informar {variavel}")
    entrada = pd.DataFrame([habitos], columns=modelo.variaveis)
    return float(np.clip(modelo.modelo.predict(entrada)[0], 0, 100))


def _ordenar_estimativas(df: pd.DataFrame, modelo: ModeloNota) -> pd.DataFrame:
    previsoes = modelo.modelo.predict(df[modelo.variaveis]) if not df.empty else []
    return pd.DataFrame({
        "estimativa": np.clip(previsoes, 0, 100),
        "id_aluno": df["id_aluno"].to_numpy(),
    }).sort_values(["estimativa", "id_aluno"])


def priorizar_por_estimativa(
    df: pd.DataFrame, modelo: ModeloNota, capacidade: int, nota_corte: float = 60
) -> ResultadoRegra:
    """Prioriza as menores estimativas e desempata pelo menor identificador."""
    selecao = pd.Series(False, index=df.index)
    if capacidade > 0 and not df.empty:
        ordem = _ordenar_estimativas(df, modelo)
        selecao.iloc[ordem.index[:capacidade]] = True
    return _avaliar_selecao(df, selecao, nota_corte, capacidade)


def lista_priorizados(
    df: pd.DataFrame, modelo: ModeloNota, forma: str, capacidade: int,
    nota_corte: float = 60, **filtros: float | None,
) -> pd.DataFrame:
    """O corte define o risco nos indicadores e não altera a ordem de atendimento."""
    if forma == "Regra simples":
        selecao = _filtrar_alunos(df, **filtros).reset_index(drop=True)
        ordem = _ordenar_estimativas(df, modelo).loc[selecao] if selecao.any() else None
    elif forma == "Ordem pela nota estimada":
        ordem = _ordenar_estimativas(df, modelo).head(capacidade) if capacidade > 0 else None
    else:
        raise ValueError(f"Forma de priorização desconhecida: {forma}")

    if ordem is None:
        ordem = _ordenar_estimativas(df.iloc[:0], modelo)

    colunas = {
        "id_aluno": "Código do aluno",
        "horas_estudo_dia": "Estudo (h/dia)",
        "saude_mental_nota": "Saúde mental",
        "horas_entretenimento": "Entretenimento (h/dia)",
        "horas_sono": "Sono (h/dia)",
        "frequencia_pct": "Frequência às aulas (%)",
    }
    lista = df[list(colunas)].iloc[ordem.index].reset_index(drop=True).rename(columns=colunas)
    lista.insert(0, "Posição", lista.index + 1)
    lista.insert(2, "Nota estimada", ordem["estimativa"].to_numpy().round(1))
    if forma == "Regra simples":
        lista["Dentro das vagas"] = np.where(lista["Posição"] <= capacidade, "Sim", "Não")
    return lista


def _comparar_priorizacoes(
    df: pd.DataFrame, modelo: ModeloNota, capacidade: int, nota_corte: float
) -> pd.DataFrame:
    regra = avaliar_regra(df, max_horas_estudo=2, nota_corte=nota_corte, capacidade=capacidade)
    ordem = priorizar_por_estimativa(df, modelo, capacidade, nota_corte)
    return pd.DataFrame([
        {
            "forma": forma,
            "selecionados": resultado.selecionados,
            "em_risco_selecionados": resultado.em_risco_selecionados,
            "acerto": resultado.acerto,
            "cobertura": resultado.cobertura,
            "vagas_sem_uso": max(0, capacidade - resultado.selecionados),
        }
        for forma, resultado in [("Menos de 2 h de estudo", regra), ("Nota estimada", ordem)]
    ])


def comparar_priorizacoes(
    df: pd.DataFrame, capacidade: int = 150, nota_corte: float = 60, semente: int = 42,
    *, modelo: ModeloNota | None = None,
) -> pd.DataFrame:
    """Compara as duas formas na base completa, incluindo os alunos do treino."""
    if modelo is None:
        modelo = treinar_modelo(df, semente)
    return _comparar_priorizacoes(df, modelo, capacidade, nota_corte)


def comparar_priorizacoes_teste(
    df: pd.DataFrame, capacidade: int = 150, nota_corte: float = 60, semente: int = 42
) -> pd.DataFrame:
    """Compara apenas no teste e arredonda as vagas proporcionais para baixo."""
    modelo, teste = _treinar_e_separar_teste(df, semente)
    vagas = capacidade * len(teste) // len(df)
    return _comparar_priorizacoes(teste, modelo, vagas, nota_corte)


def intervalo_diferenca_medias(
    a: pd.Series, b: pd.Series, n: int = 10_000, semente: int = 42
) -> tuple[float, float, float]:
    """Retorna a diferença de médias (b menos a) e seu intervalo de 95% por bootstrap."""
    gerador = np.random.default_rng(semente)

    def medias_reamostradas(grupo: pd.Series) -> np.ndarray:
        amostras = gerador.choice(grupo.to_numpy(), size=(n, len(grupo)), replace=True)
        return amostras.mean(axis=1)

    diferencas = medias_reamostradas(b) - medias_reamostradas(a)
    inferior, superior = np.percentile(diferencas, [2.5, 97.5])
    return float(b.mean() - a.mean()), float(inferior), float(superior)


def diagnostico(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Resume as colunas originais e conta cada aluno com extremos uma vez."""
    originais = df.drop(columns=["horas_entretenimento", *ORDEM_FAIXAS])
    numeros = originais.select_dtypes(include="number")
    q1, q3 = (numeros.quantile(q, interpolation="linear") for q in (0.25, 0.75))
    margem = 1.5 * (q3 - q1)
    # Com dados em décimos, quatro casas preservam os limites exatos dos quartis.
    extremos = (numeros < (q1 - margem).round(4)) | (numeros > (q3 + margem).round(4))
    tipos = {"b": "booleano", "i": "inteiro", "f": "decimal", "O": "texto"}
    tabela = pd.DataFrame({
        "tipo": originais.dtypes.map(
            lambda tipo: "categoria" if tipo.name == "category" else tipos[tipo.kind]
        ),
        "nulos": originais.isna().sum(),
        "minimo": numeros.min(),
        "maximo": numeros.max(),
        "extremos": extremos.sum().astype("Int64"),
    }).reindex(originais.columns)
    return tabela, {
        "alunos": len(df),
        "sem_escolaridade_informada": int(df.escolaridade_pais.eq("Não informado").sum()),
        "notas_no_teto": int(df.nota_prova.eq(100).sum()),
        "alunos_com_extremos": int(extremos.any(axis=1).sum()),
    }


def comparar_faixas(df: pd.DataFrame) -> tuple[pd.DataFrame, tuple[float, float, float]]:
    """Compara saúde mental por tempo de estudo e duas faixas consecutivas de estudo."""
    medias = df.pivot_table(
        index="faixa_estudo", columns="faixa_saude_mental", values="nota_prova"
    ).reindex(index=ORDEM_FAIXAS["faixa_estudo"], columns=ORDEM_FAIXAS["faixa_saude_mental"])
    medias.loc["Geral"] = df.groupby("faixa_saude_mental").nota_prova.mean()
    medias["diferença"] = medias["Alta (8–10)"] - medias["Baixa (1–3)"]
    notas = df.groupby("faixa_estudo").nota_prova
    intervalo = intervalo_diferenca_medias(notas.get_group("2–3 h"), notas.get_group("3–4 h"))
    return medias, intervalo


def diferenca_entretenimento(df: pd.DataFrame) -> float:
    """Diferença de nota média entre as faixas de menor e maior entretenimento."""
    medias = df.groupby("faixa_entretenimento").nota_prova.mean()
    return float(medias["< 3 h"] - medias["6 h ou mais"])
