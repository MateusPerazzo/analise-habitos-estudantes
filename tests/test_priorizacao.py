import pandas as pd
import pytest

from src import metricas


@pytest.mark.parametrize("funcao, total, elegiveis, acertos, vagas", [
    ("comparar_priorizacoes", 280, 133, 125, 150),
    ("comparar_priorizacoes_teste", 51, 25, 24, 30),
])
def test_comparacao(alunos, funcao, total, elegiveis, acertos, vagas):
    original = alunos.copy()
    tabela = getattr(metricas, funcao)(alunos)
    assert list(tabela) == [
        "forma", "selecionados", "em_risco_selecionados", "acerto",
        "cobertura", "vagas_sem_uso",
    ]
    assert tabela.forma.nunique() == 2
    regra, ordem = tabela.itertuples(index=False)
    assert regra[1:] == pytest.approx((
        elegiveis, acertos, acertos / elegiveis, acertos / total, vagas - elegiveis
    ))
    assert ordem[1:] == pytest.approx((vagas, vagas, 1, vagas / total, 0))
    pd.testing.assert_frame_equal(alunos, original)


def test_comparacao_reutiliza_modelo(alunos, monkeypatch):
    esperada = metricas.comparar_priorizacoes(alunos)
    modelo = metricas.treinar_modelo(alunos)

    def impedir_treino(*args, **kwargs):
        pytest.fail("A comparação treinou outro modelo.")

    monkeypatch.setattr(metricas, "treinar_modelo", impedir_treino)
    tabela = metricas.comparar_priorizacoes(alunos, modelo=modelo)
    pd.testing.assert_frame_equal(tabela, esperada)


def test_regra_sem_truncar(alunos):
    tabela = metricas.comparar_priorizacoes(alunos, capacidade=0)
    assert tabela.selecionados.tolist() == [133, 0]
    assert tabela.vagas_sem_uso.tolist() == [0, 0]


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
