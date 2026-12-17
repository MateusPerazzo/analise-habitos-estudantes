import pytest

from src.metricas import diagnostico, comparar_faixas


def test_diagnostico(alunos):
    tabela, resumo = diagnostico(alunos)
    assert len(tabela) == 16
    assert tabela.nulos.sum() == 0
    assert tabela.extremos.count() == 9
    assert tabela.loc["horas_redes_sociais", "extremos"] == 4
    assert tabela.loc["nota_prova", "minimo"] == 18.4
    assert tabela.loc["nota_prova", "maximo"] == 100
    assert tabela.loc["trabalha_meio_periodo", "tipo"] == "booleano"
    assert resumo == {"alunos": 1000, "sem_escolaridade_informada": 91,
                      "notas_no_teto": 48, "alunos_com_extremos": 22}


def test_nulo_e_limite(alunos):
    alunos.loc[0, "idade"] = None
    tabela, _ = diagnostico(alunos)
    assert tabela.loc["idade", "nulos"] == 1
    assert tabela.loc["horas_redes_sociais", "extremos"] == 4


def test_comparacao(alunos):
    medias, intervalo = comparar_faixas(alunos)
    assert medias.loc["Geral", "diferença"] == pytest.approx(12.98, abs=0.005)
    assert medias.loc["3–4 h", "diferença"] == pytest.approx(13.39, abs=0.005)
    diferenca, inferior, superior = intervalo
    assert inferior < diferenca < superior
    assert diferenca == pytest.approx(
        alunos.query("3 <= horas_estudo_dia < 4").nota_prova.mean()
        - alunos.query("2 <= horas_estudo_dia < 3").nota_prova.mean()
    )


def test_diferenca_entretenimento(alunos):
    from src.metricas import diferenca_entretenimento

    assert diferenca_entretenimento(alunos) == pytest.approx(12.73, abs=0.005)
