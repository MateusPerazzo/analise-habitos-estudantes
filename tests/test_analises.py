import pandas as pd
import pytest

from src import metricas


def test_valores_p_por_grupo(alunos):
    tabela = metricas.significancia_por_grupo(alunos).set_index("variavel")
    esperados = {
        "genero": ("ANOVA", 0.86739374),
        "qualidade_dieta": ("ANOVA", 0.28235232),
        "qualidade_internet": ("ANOVA", 0.23203465),
        "escolaridade_pais": ("ANOVA", 0.58144932),
        "trabalha_meio_periodo": ("t de Welch", 0.39463646),
        "participa_extracurricular": ("t de Welch", 0.97810286),
        "faixa_saude_mental": ("t de Welch", 2.82651717e-22),
        "faixa_sono": ("ANOVA", 0.0010205426),
    }
    assert set(tabela.index) == set(esperados)
    for coluna, (teste, valor) in esperados.items():
        assert tabela.at[coluna, "metodo"] == teste
        assert tabela.at[coluna, "valor_p"] == pytest.approx(valor, rel=1e-6, abs=0)


def test_sensibilidade_nas_mesmas_200_divisoes(alunos):
    tabela = metricas.sensibilidade_priorizacoes(alunos)
    esperado = pd.DataFrame([
        (50, 10, 13.445, 13.450, 17.915),
        (50, 15, 16.140, 17.055, 22.795),
        (50, 20, 16.330, 19.575, 24.835),
        (60, 10, 19.255, 19.305, 19.995),
        (60, 15, 24.480, 27.030, 29.735),
        (60, 20, 24.905, 32.590, 38.245),
        (70, 10, 19.905, 19.960, 20.000),
        (70, 15, 25.860, 29.350, 30.000),
        (70, 20, 26.325, 37.970, 39.925),
    ], columns=["corte", "vagas_pct", "regra", "estudo", "estimativa"])
    pd.testing.assert_frame_equal(tabela, esperado)


def test_indicios_da_base_separam_teste_e_turma(alunos):
    dados = metricas.indicios_da_base(alunos)
    assert dados["par"] == ("horas_redes_sociais", "frequencia_pct")
    assert dados["maior_correlacao"] == pytest.approx(0.04047879)
    assert dados["r2_teste"] == pytest.approx(0.89964287)
    assert dados["notas_no_teto"] == 48
    assert dados["acima_teste"] == 2
    assert dados["acima_turma"] == 37
