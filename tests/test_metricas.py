import pandas as pd
import pytest

from src.metricas import (
    avaliar_regra,
    comparar_limites_estudo,
    correlacoes_com_nota,
    medias_por_grupo,
)


@pytest.fixture
def fict4():
    return pd.DataFrame({
        "horas_estudo_dia": [1, 1, 2, 3],
        "saude_mental_nota": [3, 4, 2, 8],
        "horas_entretenimento": [6, 5, 7, 2],
        "nota_prova": [40, 60, 50, 80],
        "faixa_entretenimento": ["6 h ou mais", "3–6 h", "6 h ou mais", "< 3 h"],
    })


def test_regra_menos_de_2h(alunos):
    r = avaliar_regra(alunos, max_horas_estudo=2)
    assert (r.selecionados, r.em_risco_selecionados, r.total_em_risco) == (133, 125, 280)
    assert round(r.acerto, 3) == 0.940
    assert round(r.cobertura, 3) == 0.446
    assert r.em_risco_fora == 155


def test_regra_menos_de_3h(alunos):
    r = avaliar_regra(alunos, max_horas_estudo=3)
    assert (r.selecionados, r.em_risco_selecionados) == (334, 227)


def test_capacidade(alunos):
    assert avaliar_regra(alunos, max_horas_estudo=2, capacidade=150).cabe_na_capacidade is True
    r = avaliar_regra(alunos, max_horas_estudo=3, capacidade=150)
    assert r.cabe_na_capacidade is False
    assert r.selecionados == 150


def test_regra_filtra_antes_de_limitar_e_desempata_por_id(fict4):
    turma = fict4.assign(id_aluno=["B", "A", "C", "D"], horas_estudo_dia=[1, 1, 2, 0])
    r = avaliar_regra(turma, max_saude_mental=4, capacidade=1)
    assert (r.selecionados, r.em_risco_selecionados, r.em_risco_fora) == (1, 0, 2)
    assert r.nota_media == 60
    assert r.acerto == r.cobertura == 0


def test_regra_vazia_sem_divisao_por_zero(alunos):
    r = avaliar_regra(alunos, max_horas_estudo=0.0)
    assert r.selecionados == r.em_risco_selecionados == 0
    assert r.acerto == r.cobertura == 0.0
    assert r.nota_media is None
    assert r.em_risco_fora == 280


def test_sem_filtro_ninguem_selecionado(alunos):
    assert avaliar_regra(alunos).selecionados == 0


def test_filtros_combinados_sao_E(fict4):
    assert avaliar_regra(fict4, max_horas_estudo=2, max_saude_mental=3).selecionados == 1
    assert avaliar_regra(fict4, 2, 3, 7).selecionados == 0


def test_limite_entretenimento_inclusivo(fict4):
    r = avaliar_regra(fict4, min_horas_entretenimento=6, capacidade=2)
    assert r.selecionados == r.capacidade == 2
    assert r.cabe_na_capacidade is True
    assert r.nota_media == 45


def test_sem_alunos_em_risco(fict4):
    r = avaliar_regra(fict4, min_horas_entretenimento=0, nota_corte=40)
    assert r.selecionados == 4
    assert r.total_em_risco == r.em_risco_fora == 0
    assert r.acerto == r.cobertura == 0.0
    assert r.cabe_na_capacidade is None


def test_correlacoes(alunos):
    c = correlacoes_com_nota(alunos)
    assert c.iloc[0]["variavel"] == "horas_estudo_dia"
    assert round(c.iloc[0]["pearson"], 3) == 0.825
    assert round(c.set_index("variavel").loc["saude_mental_nota", "pearson"], 3) == 0.322
    assert c["pearson"].abs().is_monotonic_decreasing
    assert c["spearman"].notna().sum() == 9


def test_comparar_limites(alunos):
    t = comparar_limites_estudo(alunos, [2, 3])
    assert list(t["selecionados"]) == [133, 334]


def test_medias_por_grupo(fict4):
    t = medias_por_grupo(fict4, "faixa_entretenimento", nota_corte=50)
    assert list(t["grupo"]) == ["< 3 h", "3–6 h", "6 h ou mais"]
    assert list(t["alunos"]) == [1, 1, 2]
    assert list(t["nota_media"]) == [80, 60, 45]
    assert list(t["pct_abaixo_corte"]) == [0, 0, 50]
