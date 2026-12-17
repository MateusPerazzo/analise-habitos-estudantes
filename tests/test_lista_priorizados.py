from unittest.mock import Mock

import pandas as pd
import pytest

from src import metricas

COLUNAS = [
    "Posição", "Código do aluno", "Nota estimada", "Estudo (h/dia)", "Saúde mental",
    "Entretenimento (h/dia)", "Sono (h/dia)", "Frequência às aulas (%)",
]


@pytest.fixture
def turma():
    dados = pd.DataFrame({
        "id_aluno": ["A", "C", "B"], "nota_prova": [80, 70, 45],
        "horas_estudo_dia": [3, 1, 1.5], "saude_mental_nota": [2, 3, 2],
        "horas_entretenimento": [6, 7, 8], "horas_sono": [8, 7, 6],
        "frequencia_pct": [90, 80, 70], "genero": "Outro", "escolaridade_pais": "Médio",
    }, index=[8, 4, 6])
    modelo = Mock(variaveis=["horas_estudo_dia"])
    modelo.modelo.predict.return_value = [50.04, 50.01, 50.01]
    return dados, modelo


def test_lista_por_estimativa(turma):
    dados, modelo = turma
    lista = metricas.lista_priorizados(dados, modelo, "Ordem pela nota estimada", 2)
    assert list(lista) == COLUNAS
    assert lista.iloc[0].tolist() == [1, "B", 50.0, 1.5, 2, 8, 6, 70]
    assert lista["Código do aluno"].tolist() == ["B", "C"]
    resultado = metricas.priorizar_por_estimativa(dados, modelo, 2)
    assert len(lista) == resultado.selecionados
    notas = dados.set_index("id_aluno").loc[lista["Código do aluno"], "nota_prova"]
    assert (notas < 60).sum() == resultado.em_risco_selecionados


@pytest.mark.parametrize("vagas, ids", [(1, ["C"]), (0, []), (None, ["C", "B"])])
def test_lista_regra_limita_pelas_horas(turma, vagas, ids):
    lista = metricas.lista_priorizados(*turma, "Regra simples", vagas, max_horas_estudo=2)
    assert list(lista) == COLUNAS
    assert lista["Código do aluno"].tolist() == ids
    assert lista["Posição"].tolist() == list(range(1, len(ids) + 1))


def test_estudo_ordena_toda_turma_e_desempata_por_id(turma):
    dados, modelo = turma
    dados = dados.assign(horas_estudo_dia=[4, 3, 3])
    forma = "Menos horas de estudo primeiro"
    lista = metricas.lista_priorizados(dados, modelo, forma, 1, max_horas_estudo=2)
    assert list(lista) == COLUNAS
    assert lista["Código do aluno"].tolist() == ["B"]
    resultado = metricas.priorizar_por_estudo(dados, 1)
    assert resultado.nota_media == 45
    assert resultado.selecionados == resultado.em_risco_selecionados == 1


@pytest.mark.parametrize("forma", [
    "Regra simples", "Menos horas de estudo primeiro", "Ordem pela nota estimada",
])
def test_lista_e_avaliacao_reutilizam_estimativas_por_indice(turma, forma):
    dados, modelo = turma
    estimativas = pd.Series({6: 76.44, 8: 67.41, 4: 15.32})
    lista = metricas.lista_priorizados(
        dados, modelo, forma, 1, estimativas=estimativas, max_horas_estudo=2
    )
    assert lista.iloc[0, :3].tolist() == [1, "C", 15.3]
    r = metricas.priorizar_por_estimativa(dados, modelo, 1, estimativas=estimativas)
    assert r.nota_media == 70
    modelo.modelo.predict.assert_not_called()


def test_lista_vazia(turma):
    ordem = metricas.lista_priorizados(*turma, "Ordem pela nota estimada", 0)
    assert ordem.empty and list(ordem) == COLUNAS
    for limite in (None, 0):
        regra = metricas.lista_priorizados(*turma, "Regra simples", 2, max_horas_estudo=limite)
        assert regra.empty and list(regra) == COLUNAS
    turma[1].modelo.predict.assert_not_called()


@pytest.mark.parametrize("forma", [
    "Regra simples", "Menos horas de estudo primeiro", "Ordem pela nota estimada",
])
def test_lista_antes_da_prova_com_coluna_de_notas_vazia(alunos, forma):
    modelo = metricas.treinar_modelo(alunos.iloc[5:])
    turma = alunos.iloc[:5].assign(nota_prova=float("nan"))
    previsoes = modelo.modelo.predict(turma[modelo.variaveis]).clip(0, 100).round(1)
    por_codigo = dict(zip(turma.id_aluno, previsoes))
    lista = metricas.lista_priorizados(turma, modelo, forma, 3, max_horas_estudo=10)
    assert len(lista) == 3
    assert lista["Nota estimada"].tolist() == lista["Código do aluno"].map(por_codigo).tolist()


def test_base_inteira_sem_cache_tambem_usa_previsoes_cruzadas(alunos):
    modelo = metricas.treinar_modelo(alunos)
    notas = metricas.estimativas_cruzadas(alunos)
    esperada = alunos.assign(estimativa=notas).sort_values(["estimativa", "id_aluno"]).head(150)
    lista = metricas.lista_priorizados(alunos, modelo, "Ordem pela nota estimada", 150)
    assert lista["Código do aluno"].tolist() == esperada.id_aluno.tolist()
    assert lista["Nota estimada"].tolist() == esperada.estimativa.round(1).tolist()
    avaliacao = metricas.priorizar_por_estimativa(alunos, modelo, 150)
    assert avaliacao.nota_media == pytest.approx(esperada.nota_prova.mean())
