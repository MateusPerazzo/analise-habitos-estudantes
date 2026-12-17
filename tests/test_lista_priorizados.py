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


@pytest.mark.parametrize("vagas, marcas", [(1, ["Sim", "Não"]), (0, ["Não", "Não"])])
def test_lista_regra_sem_truncar(turma, vagas, marcas):
    lista = metricas.lista_priorizados(*turma, "Regra simples", vagas, max_horas_estudo=2)
    assert list(lista) == COLUNAS + ["Dentro das vagas"]
    assert lista["Código do aluno"].tolist() == ["B", "C"]
    assert lista["Posição"].tolist() == [1, 2]
    assert lista["Dentro das vagas"].tolist() == marcas


def test_lista_vazia(turma):
    ordem = metricas.lista_priorizados(*turma, "Ordem pela nota estimada", 0)
    assert ordem.empty and list(ordem) == COLUNAS
    for limite in (None, 0):
        regra = metricas.lista_priorizados(*turma, "Regra simples", 2, max_horas_estudo=limite)
        assert regra.empty and list(regra) == COLUNAS + ["Dentro das vagas"]
    turma[1].modelo.predict.assert_not_called()
