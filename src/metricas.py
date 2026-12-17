from dataclasses import dataclass
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import f_oneway, ttest_ind
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict, train_test_split

from src.dados import ORDEM_FAIXAS

N_PARTES = 5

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

    @property
    def cobertura_maxima(self) -> float:
        if not self.total_em_risco:
            return 0.0
        if self.capacidade is None:
            return 1.0
        return min(1.0, max(0, self.capacidade) / self.total_em_risco)


def avaliar_regra(
    df: pd.DataFrame,
    max_horas_estudo: float | None = None,
    max_saude_mental: int | None = None,
    min_horas_entretenimento: float | None = None,
    nota_corte: float = 60,
    capacidade: int | None = None,
) -> ResultadoRegra:
    """Aplica todos os filtros. cabe_na_capacidade considera o grupo antes do limite."""
    selecao = _filtrar_alunos(df, max_horas_estudo, max_saude_mental, min_horas_entretenimento)
    elegiveis = int(selecao.sum())
    if capacidade is not None and elegiveis > capacidade:
        ordem = _ordem_estudo(df, capacidade, selecao)
        selecao[:] = False
        selecao.iloc[ordem] = True
    return _avaliar_selecao(df, selecao, nota_corte, capacidade, elegiveis=elegiveis)


def _ordem_estudo(
    df: pd.DataFrame, capacidade: int | None, selecao: pd.Series | None = None
) -> pd.Index:
    dados = df[["horas_estudo_dia", "id_aluno"]].reset_index(drop=True)
    if selecao is not None:
        dados = dados.loc[selecao.to_numpy()]
    ordem = dados.sort_values(["horas_estudo_dia", "id_aluno"]).index
    return ordem if capacidade is None else ordem[:max(0, capacidade)]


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
    df: pd.DataFrame, selecao: pd.Series, nota_corte: float, capacidade: int | None,
    *, elegiveis: int | None = None,
) -> ResultadoRegra:
    em_risco = df["nota_prova"] < nota_corte
    total = int(em_risco.sum())
    selecionados = int(selecao.sum())
    if elegiveis is None:
        elegiveis = selecionados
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
        cabe_na_capacidade=elegiveis <= capacidade if capacidade is not None else None,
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


def significancia_por_grupo(df: pd.DataFrame) -> pd.DataFrame:
    """Compara médias de nota. Para saúde mental, compara só os extremos."""
    linhas = []
    for coluna in (
        "genero", "qualidade_dieta", "qualidade_internet", "escolaridade_pais",
        "trabalha_meio_periodo", "participa_extracurricular", "faixa_saude_mental",
        "faixa_sono",
    ):
        grupos = df.groupby(coluna, observed=True)["nota_prova"]
        if coluna == "faixa_saude_mental":
            baixa, _, alta = ORDEM_FAIXAS[coluna]
            amostras = [grupos.get_group(baixa), grupos.get_group(alta)]
        else:
            amostras = [notas for _, notas in grupos]
        if len(amostras) == 2:
            metodo = "t de Welch"
            resultado = ttest_ind(*amostras, equal_var=False)
        else:
            metodo = "ANOVA"
            resultado = f_oneway(*amostras)
        linhas.append((coluna, metodo, resultado.pvalue))
    return pd.DataFrame(linhas, columns=["variavel", "metodo", "valor_p"])


@dataclass
class ModeloNota:
    modelo: LinearRegression
    variaveis: list[str]
    mae: float
    mae_base: float
    r2: float
    erro_p90: float


def treinar_modelo(df: pd.DataFrame, semente: int = 42) -> ModeloNota:
    modelo, _, _ = _treinar_e_separar_teste(df, semente)
    return modelo


def _treinar_e_separar_teste(
    df: pd.DataFrame, semente: int
) -> tuple[ModeloNota, pd.DataFrame, pd.Series]:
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
        erro_p90=float(np.percentile(np.abs(notas_teste - previsoes), 90)),
    ), teste, pd.Series(previsoes, index=teste.index)


def estimar_nota_bruta(modelo: ModeloNota, habitos: dict[str, float]) -> float:
    for variavel in modelo.variaveis:
        if variavel not in habitos:
            raise ValueError(f"Falta informar {variavel}")
    entrada = pd.DataFrame([habitos], columns=modelo.variaveis)
    return float(modelo.modelo.predict(entrada)[0])


def estimar_nota(modelo: ModeloNota, habitos: dict[str, float]) -> float:
    return float(np.clip(estimar_nota_bruta(modelo, habitos), 0, 100))


def _estimativas_cruzadas_brutas(df: pd.DataFrame, semente: int) -> pd.Series:
    """Estima cada nota usando apenas os alunos das outras quatro partes."""
    partes = KFold(n_splits=N_PARTES, shuffle=True, random_state=semente)
    previsoes = cross_val_predict(
        LinearRegression(), df[VARIAVEIS_MODELO], df["nota_prova"], cv=partes
    )
    return pd.Series(previsoes, index=df.index)


def estimativas_cruzadas(df: pd.DataFrame, semente: int = 42) -> pd.Series:
    return _estimativas_cruzadas_brutas(df, semente).clip(0, 100)


def indicios_da_base(df: pd.DataFrame, semente: int = 42) -> dict:
    """Descreve os hábitos e o teto da prova sem inferir a origem dos dados."""
    habitos = [coluna for coluna in VARIAVEIS_CORRELACAO if coluna != "idade"]
    correlacoes = df[habitos].corr().abs()
    pares = (
        (a, b) for a, b in combinations(habitos, 2)
        if not ("horas_entretenimento" in (a, b)
                and {a, b} & {"horas_redes_sociais", "horas_netflix"})
    )
    par = max(pares, key=lambda dupla: correlacoes.at[dupla])
    modelo, _, teste = _treinar_e_separar_teste(df, semente)
    turma = _estimativas_cruzadas_brutas(df, semente)
    return {
        "par": par,
        "maior_correlacao": correlacoes.at[par],
        "r2_teste": modelo.r2,
        "notas_no_teto": int(df.nota_prova.eq(100).sum()),
        "acima_teste": int(teste.gt(100).sum()),
        "acima_turma": int(turma.gt(100).sum()),
    }


def _notas_priorizacao(
    df: pd.DataFrame, modelo: ModeloNota | None, estimativas: pd.Series | None
) -> pd.Series:
    if estimativas is not None:
        notas = estimativas.reindex(df.index)
        if notas.isna().any():
            raise ValueError("Faltam estimativas para alunos da turma.")
        return notas.clip(0, 100)
    # Preserva a previsão direta para amostras pequenas ou sem notas observadas.
    sem_notas = "nota_prova" not in df or df["nota_prova"].isna().all()
    if modelo is not None and (len(df) < N_PARTES or sem_notas):
        previsoes = modelo.modelo.predict(df[modelo.variaveis])
        return pd.Series(previsoes, index=df.index).clip(0, 100)
    return estimativas_cruzadas(df)


def _ordem_estimativas(
    df: pd.DataFrame, notas: pd.Series, capacidade: int | None
) -> pd.Index:
    dados = pd.DataFrame({"estimativa": notas.to_numpy(), "id_aluno": df.id_aluno.to_numpy()})
    ordem = dados.sort_values(["estimativa", "id_aluno"]).index
    return ordem if capacidade is None else ordem[:max(0, capacidade)]


def priorizar_por_estudo(
    df: pd.DataFrame, capacidade: int, nota_corte: float = 60
) -> ResultadoRegra:
    selecao = pd.Series(False, index=df.index)
    selecao.iloc[_ordem_estudo(df, capacidade)] = True
    return _avaliar_selecao(df, selecao, nota_corte, capacidade)


def priorizar_por_estimativa(
    df: pd.DataFrame, modelo: ModeloNota | None, capacidade: int, nota_corte: float = 60,
    *, estimativas: pd.Series | None = None,
) -> ResultadoRegra:
    """Prioriza as menores estimativas e desempata pelo menor identificador."""
    selecao = pd.Series(False, index=df.index)
    if capacidade > 0 and not df.empty:
        notas = _notas_priorizacao(df, modelo, estimativas)
        selecao.iloc[_ordem_estimativas(df, notas, capacidade)] = True
    return _avaliar_selecao(df, selecao, nota_corte, capacidade)


def lista_priorizados(
    df: pd.DataFrame, modelo: ModeloNota | None, forma: str, capacidade: int | None,
    nota_corte: float = 60, *, estimativas: pd.Series | None = None, **filtros: float | None,
) -> pd.DataFrame:
    """O corte define o risco nos indicadores e não altera a ordem de atendimento."""
    notas = pd.Series(dtype=float)
    if forma in ("Regra simples", "Menos horas de estudo primeiro"):
        selecao = _filtrar_alunos(df, **filtros) if forma == "Regra simples" else None
        indices = _ordem_estudo(df, capacidade, selecao)
        if len(indices):
            notas = _notas_priorizacao(df, modelo, estimativas)
    elif forma == "Ordem pela nota estimada":
        indices = pd.RangeIndex(0)
        if not df.empty and (capacidade is None or capacidade > 0):
            notas = _notas_priorizacao(df, modelo, estimativas)
            indices = _ordem_estimativas(df, notas, capacidade)
    else:
        raise ValueError(f"Forma de priorização desconhecida: {forma}")

    colunas = {
        "id_aluno": "Código do aluno",
        "horas_estudo_dia": "Estudo (h/dia)",
        "saude_mental_nota": "Saúde mental",
        "horas_entretenimento": "Entretenimento (h/dia)",
        "horas_sono": "Sono (h/dia)",
        "frequencia_pct": "Frequência às aulas (%)",
    }
    lista = df[list(colunas)].iloc[indices].reset_index(drop=True).rename(columns=colunas)
    lista.insert(0, "Posição", lista.index + 1)
    lista.insert(2, "Nota estimada", notas.iloc[indices].to_numpy().round(1))
    return lista


def _comparar_priorizacoes(
    df: pd.DataFrame, estimativas: pd.Series, capacidade: int, nota_corte: float
) -> pd.DataFrame:
    regra = avaliar_regra(df, max_horas_estudo=2, nota_corte=nota_corte, capacidade=capacidade)
    ordem = priorizar_por_estimativa(df, None, capacidade, nota_corte, estimativas=estimativas)
    estudo = priorizar_por_estudo(df, capacidade, nota_corte)
    return pd.DataFrame([
        {
            "forma": forma,
            "selecionados": resultado.selecionados,
            "em_risco_selecionados": resultado.em_risco_selecionados,
            "acerto": resultado.acerto,
            "cobertura": resultado.cobertura,
            "cobertura_maxima": resultado.cobertura_maxima,
            "vagas_sem_uso": max(0, capacidade - resultado.selecionados),
        }
        for forma, resultado in [
            ("Menos de 2 h de estudo", regra),
            ("Nota estimada", ordem),
            ("Menos horas de estudo primeiro", estudo),
        ]
    ])


def comparar_priorizacoes(
    df: pd.DataFrame, capacidade: int = 150, nota_corte: float = 60, semente: int = 42,
    *, modelo: ModeloNota | None = None, estimativas: pd.Series | None = None,
) -> pd.DataFrame:
    """Usa previsões cruzadas. O argumento modelo permanece só por compatibilidade."""
    if estimativas is None:
        estimativas = estimativas_cruzadas(df, semente)
    return _comparar_priorizacoes(df, estimativas, capacidade, nota_corte)


def comparar_priorizacoes_teste(
    df: pd.DataFrame, capacidade: int | None = None, nota_corte: float = 60, semente: int = 42
) -> pd.DataFrame:
    """Reserva 15% do teste ou aplica a proporção de vagas da turma, sem arredondar para cima."""
    _, teste, estimativas = _treinar_e_separar_teste(df, semente)
    vagas = len(teste) * 15 // 100 if capacidade is None else capacidade * len(teste) // len(df)
    return _comparar_priorizacoes(teste, estimativas, vagas, nota_corte)


def comparar_divisoes(df: pd.DataFrame, n_divisoes: int = 200) -> pd.DataFrame:
    """Resume quantos alunos em risco cada forma alcança nos testes das divisões 80/20."""
    resultados = pd.concat(
        comparar_priorizacoes_teste(df, semente=i) for i in range(n_divisoes)
    )
    return (
        resultados.groupby("forma", sort=False)["em_risco_selecionados"]
        .agg(media="mean", minimo="min", maximo="max")
        .reset_index()
    )


def sensibilidade_priorizacoes(df: pd.DataFrame, n_divisoes: int = 200) -> pd.DataFrame:
    """Reutiliza o treino e a ordem de cada lista nos nove cenários de cada divisão."""
    linhas = []
    for semente in range(n_divisoes):
        _, teste, previsoes = _treinar_e_separar_teste(df, semente)
        estudo = _ordem_estudo(teste, None)
        regra = estudo[teste.horas_estudo_dia.iloc[estudo].to_numpy() < 2]
        estimativa = _ordem_estimativas(teste, previsoes.clip(0, 100), None)
        notas = teste.nota_prova.to_numpy()
        for corte in (50, 60, 70):
            risco = notas < corte
            for percentual in (10, 15, 20):
                vagas = len(teste) * percentual // 100
                alcances = [risco[ordem[:vagas]].sum() for ordem in (regra, estudo, estimativa)]
                linhas.append((corte, percentual, *alcances))
    resultados = pd.DataFrame(
        linhas, columns=["corte", "vagas_pct", "regra", "estudo", "estimativa"]
    )
    return resultados.groupby(["corte", "vagas_pct"], as_index=False).mean()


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
