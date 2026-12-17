import numpy as np
import pandas as pd
import pytest
from plotly.graph_objects import Figure

from src.dados import ORDEM_FAIXAS, carregar_alunos
from src.graficos import (
    grafico_boxplot_faixas,
    grafico_cobertura_regras,
    grafico_distribuicao_notas,
    grafico_estudo_nota,
    grafico_mapa_correlacao,
    grafico_saude_mental_por_estudo,
)
from src.metricas import comparar_limites_estudo, correlacoes_com_nota, medias_por_grupo


@pytest.mark.parametrize("funcao", [
    grafico_distribuicao_notas, grafico_mapa_correlacao,
    grafico_estudo_nota, grafico_saude_mental_por_estudo,
])
def test_figura_com_titulo(alunos, funcao):
    fig = funcao(alunos)
    assert isinstance(fig, Figure)
    assert len(fig.data) >= 1 and fig.layout.title.text
    assert fig.layout.xaxis.title.text and fig.layout.yaxis.title.text


def test_boxplot_na_ordem(alunos):
    fig = grafico_boxplot_faixas(alunos, "faixa_entretenimento")
    assert [t.name.split(" (")[0] for t in fig.data] == ORDEM_FAIXAS["faixa_entretenimento"]
    assert all(f"n={len(t.y)}" in t.name for t in fig.data)
    assert not fig.layout.showlegend


def test_mapa_correlacao_simetrico(alunos):
    z = grafico_mapa_correlacao(alunos).data[0].z
    assert all(abs(z[i][i] - 1) < 1e-9 for i in range(len(z)))
    np.testing.assert_allclose(z, np.transpose(z))


def test_mapa_completo(alunos):
    fig = grafico_mapa_correlacao(alunos)
    mapa = fig.data[0]
    assert np.shape(mapa.z) == (10, 10)
    assert "Idade" in mapa.x and list(mapa.x) == list(mapa.y)
    ordem = correlacoes_com_nota(alunos).variavel.tolist() + ["nota_prova"]
    np.testing.assert_allclose(mapa.z, alunos[ordem].corr())
    assert "módulo" not in fig.layout.title.text
    assert "-0,00" not in np.asarray(mapa.text)


def test_histograma_corte_e_teto(alunos):
    fig = grafico_distribuicao_notas(alunos)
    assert fig.data[0].type == "histogram"
    assert fig.layout.shapes[0].x0 == fig.layout.shapes[0].x1 == 60
    assert any("48 alunos" in a.text for a in fig.layout.annotations)


def test_histograma_separa_corte_e_teto():
    notas = pd.DataFrame({"nota_prova": [59.5, 60, 99.5, 100, 100]})
    fig = grafico_distribuicao_notas(notas)
    assert fig.layout.title.text == "1 aluno ficou abaixo de 60"
    assert any("2 alunos com 100" in a.text for a in fig.layout.annotations)
    bordas = fig.data[0].xbins
    assert (bordas.start, bordas.size, bordas.end) == (0, 1, 101)


@pytest.mark.parametrize("funcao,faixa", [
    (grafico_estudo_nota, "< 1 h"),
    (grafico_saude_mental_por_estudo, "Baixa (1–3)"),
])
def test_titulo_acompanha_maior_media_invertida(con_ficticio, funcao, faixa):
    alunos = carregar_alunos(con_ficticio)
    invertido = alunos.assign(nota_prova=100 - alunos.nota_prova)
    titulo = funcao(invertido).layout.title.text
    assert faixa in titulo and "65,0" in titulo
    assert titulo != funcao(alunos).layout.title.text


def test_media_por_faixa_de_estudo(alunos):
    pontos, medias = grafico_estudo_nota(alunos).data
    assert len(pontos.x) == len(alunos)
    esperado = medias_por_grupo(alunos, "faixa_estudo")
    np.testing.assert_allclose(medias.y, esperado.nota_media)


def test_mapa_de_medias(alunos):
    mapa = grafico_saude_mental_por_estudo(alunos).data[0]
    esperado = alunos.pivot_table(
        index="faixa_saude_mental", columns="faixa_estudo", values="nota_prova"
    ).loc[ORDEM_FAIXAS["faixa_saude_mental"], ORDEM_FAIXAS["faixa_estudo"]]
    np.testing.assert_allclose(mapa.z, esperado)


def test_regras_por_limite(alunos):
    tabela = comparar_limites_estudo(alunos, [1, 2, 2.5, 3])
    fig = grafico_cobertura_regras(tabela)
    assert fig.layout.title.text and fig.layout.yaxis.tickformat == ".0%"
    assert [t.name for t in fig.data] == ["Acerto", "Cobertura"]
    for serie in fig.data:
        np.testing.assert_allclose(serie.x, tabela.limite_horas)
        np.testing.assert_allclose(serie.y, tabela[serie.name.lower()])
