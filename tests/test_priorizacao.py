import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold

from src import metricas


@pytest.mark.parametrize("funcao, total, elegiveis, acertos, vagas, por_estudo", [
    ("comparar_priorizacoes", 280, 133, 125, 150, 138),
    ("comparar_priorizacoes_teste", 51, 25, 24, 30, 28),
])
def test_comparacao(alunos, funcao, total, elegiveis, acertos, vagas, por_estudo):
    original = alunos.copy()
    tabela = getattr(metricas, funcao)(alunos)
    assert list(tabela) == [
        "forma", "selecionados", "em_risco_selecionados", "acerto",
        "cobertura", "cobertura_maxima", "vagas_sem_uso",
    ]
    assert tabela.forma.tolist() == [
        "Menos de 2 h de estudo", "Nota estimada", "Menos horas de estudo primeiro",
    ]
    regra, ordem, estudo = tabela.itertuples(index=False)
    teto = vagas / total
    assert regra[1:] == pytest.approx((
        elegiveis, acertos, acertos / elegiveis, acertos / total, teto, vagas - elegiveis
    ))
    assert ordem[1:] == pytest.approx((vagas, vagas, 1, teto, teto, 0))
    assert estudo[1:] == pytest.approx((
        vagas, por_estudo, por_estudo / vagas, por_estudo / total, teto, 0
    ))
    pd.testing.assert_frame_equal(alunos, original)


def test_estimativas_fora_da_amostra_por_indice(alunos):
    dados = alunos.sample(frac=1, random_state=7)
    previsoes = metricas.estimativas_cruzadas(dados)
    assert previsoes.index.equals(dados.index)
    x = dados[metricas.VARIAVEIS_MODELO]
    for treino, teste in KFold(5, shuffle=True, random_state=42).split(dados):
        modelo = LinearRegression().fit(x.iloc[treino], dados.nota_prova.iloc[treino])
        esperadas = modelo.predict(x.iloc[teste]).clip(0, 100)
        assert previsoes.iloc[teste].tolist() == pytest.approx(esperadas)


def test_comparacao_base_usa_cruzadas_mesmo_com_modelo(alunos, monkeypatch):
    modelo = metricas.treinar_modelo(alunos)
    sementes = []

    def prever(df, semente):
        sementes.append(semente)
        return 100 - df.nota_prova

    monkeypatch.setattr(metricas, "estimativas_cruzadas", prever)
    tabela = metricas.comparar_priorizacoes(alunos, semente=7, modelo=modelo)
    assert sementes == [7]
    assert tabela.set_index("forma").loc["Nota estimada", "em_risco_selecionados"] == 0


def test_comparacao_reutiliza_estimativas(alunos, monkeypatch):
    modelo = metricas.treinar_modelo(alunos)
    previsoes = (100 - alunos.nota_prova).iloc[::-1]

    def impedir_treino(*args, **kwargs):
        pytest.fail("A comparação treinou outro modelo.")

    monkeypatch.setattr(metricas, "estimativas_cruzadas", impedir_treino)
    monkeypatch.setattr(modelo.modelo, "predict", impedir_treino)
    tabela = metricas.comparar_priorizacoes(alunos, modelo=modelo, estimativas=previsoes)
    assert tabela.set_index("forma").loc["Nota estimada", "em_risco_selecionados"] == 0


def test_comparacao_sem_vagas(alunos):
    tabela = metricas.comparar_priorizacoes(alunos, capacidade=0)
    assert tabela.selecionados.tolist() == [0, 0, 0]
    assert tabela.vagas_sem_uso.tolist() == [0, 0, 0]
    assert tabela.cobertura_maxima.eq(0).all()


def test_teto_com_vagas_suficientes_e_sem_risco(alunos):
    assert metricas.priorizar_por_estudo(alunos, 300).cobertura_maxima == 1
    assert metricas.priorizar_por_estudo(alunos, 300, nota_corte=0).cobertura_maxima == 0
    assert metricas.avaliar_regra(alunos, max_horas_estudo=2).cobertura_maxima == 1


def test_vagas_no_teste_sao_proporcionais(alunos):
    turma = alunos.iloc[:250]
    padrao = metricas.comparar_priorizacoes_teste(turma)
    assert (padrao.selecionados + padrao.vagas_sem_uso).eq(7).all()
    ajustada = metricas.comparar_priorizacoes_teste(turma, capacidade=50)
    assert (ajustada.selecionados + ajustada.vagas_sem_uso).eq(10).all()


def test_divisoes_resumem_alcancados_desde_semente_zero(alunos):
    resultados = pd.concat([
        metricas.comparar_priorizacoes_teste(alunos, semente=i) for i in range(3)
    ])
    esperada = resultados.groupby("forma", sort=False).em_risco_selecionados.agg(
        media="mean", minimo="min", maximo="max"
    ).reset_index()
    pd.testing.assert_frame_equal(metricas.comparar_divisoes(alunos, n_divisoes=3), esperada)


def test_divisoes_padrao_usam_200_sementes(alunos, monkeypatch):
    sementes = []

    def comparar(df, *, semente):
        sementes.append(semente)
        return pd.DataFrame({"forma": ["Nota estimada"], "em_risco_selecionados": [1]})

    monkeypatch.setattr(metricas, "comparar_priorizacoes_teste", comparar)
    metricas.comparar_divisoes(alunos)
    assert sementes == list(range(200))


@pytest.mark.parametrize("previsoes", [[50, 50], [-5, -1], [101, 105]])
def test_desempate_apos_limitar_nota(alunos, previsoes, monkeypatch):
    modelo = metricas.treinar_modelo(alunos)
    dados = alunos.iloc[[9, 4]].assign(id_aluno=["B", "A"], nota_prova=[40, 80])
    original = dados.copy()

    def prever(entrada):
        pd.testing.assert_frame_equal(entrada, original[modelo.variaveis])
        return previsoes

    monkeypatch.setattr(modelo.modelo, "predict", prever)
    resultado = metricas.priorizar_por_estimativa(dados, modelo, 1)
    assert resultado.nota_media == 80
    assert resultado.em_risco_fora == 1
    assert resultado.cabe_na_capacidade
    pd.testing.assert_frame_equal(dados, original)


def test_capacidades_e_ausencia_de_risco(alunos):
    modelo = metricas.treinar_modelo(alunos)
    vazio = metricas.priorizar_por_estimativa(alunos, modelo, 0)
    assert vazio.selecionados == vazio.acerto == vazio.cobertura == 0
    assert vazio.nota_media is None
    assert vazio.em_risco_fora == 280
    todos = metricas.priorizar_por_estimativa(alunos, modelo, 1200, nota_corte=0)
    assert todos.selecionados == len(alunos)
    assert todos.cabe_na_capacidade
    assert todos.total_em_risco == todos.cobertura == todos.acerto == 0
