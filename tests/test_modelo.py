import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import train_test_split

from src import metricas
from src.metricas import (
    VARIAVEIS_MODELO,
    estimar_nota,
    intervalo_diferenca_medias,
    treinar_modelo,
)


def test_modelo_melhor_que_media(alunos):
    m = treinar_modelo(alunos)
    assert m.variaveis == VARIAVEIS_MODELO and m.mae < m.mae_base and m.r2 > 0.6


@pytest.mark.parametrize("semente", [42, 7])
def test_p90_do_erro_absoluto_no_teste(alunos, semente):
    m = treinar_modelo(alunos, semente)
    _, teste = train_test_split(alunos, test_size=0.2, random_state=semente)
    previsoes = m.modelo.predict(teste[VARIAVEIS_MODELO])
    assert m.erro_p90 == pytest.approx(np.percentile(abs(teste.nota_prova - previsoes), 90))


def test_nota_limitada(alunos):
    m = treinar_modelo(alunos)
    extremo = dict(horas_estudo_dia=12, saude_mental_nota=10, horas_entretenimento=0,
                   horas_sono=8, frequencia_exercicio=6, frequencia_pct=100)
    esperada = m.modelo.predict(pd.DataFrame([extremo], columns=m.variaveis))[0]
    assert esperada > 100
    assert metricas.estimar_nota_bruta(m, extremo) == pytest.approx(esperada)
    assert estimar_nota(m, extremo) == 100


def test_habito_faltando(alunos):
    with pytest.raises(ValueError, match="horas_sono"):
        estimar_nota(treinar_modelo(alunos), dict(horas_estudo_dia=3, saude_mental_nota=5,
            horas_entretenimento=3, frequencia_exercicio=3, frequencia_pct=90))


def test_mesma_semente_mesmo_resultado(alunos):
    assert treinar_modelo(alunos).mae == treinar_modelo(alunos).mae


def test_intervalo_estudo_2_3_vs_3_4(alunos):
    a = alunos.loc[alunos.faixa_estudo == "2–3 h", "nota_prova"]
    b = alunos.loc[alunos.faixa_estudo == "3–4 h", "nota_prova"]
    dif, inf, sup = intervalo_diferenca_medias(a, b)
    assert round(dif, 2) == 9.75 and inf < dif < sup and inf > 0
