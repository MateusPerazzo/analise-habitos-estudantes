from pathlib import Path
from unittest.mock import patch

import pandas as pd
import streamlit as st
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "app.py"


def abrir():
    return AppTest.from_file(str(APP), default_timeout=60).run()


def test_app_abre_sem_erro():
    app = abrir()
    assert not app.exception
    assert [aba.label for aba in app.tabs] == ["Visão geral", "Priorizar apoio", "Estimar nota"]


def test_introducao_apos_titulo():
    app = abrir()
    assert app.main[0].type == "title"
    assert app.main[1].type == "markdown"
    assert app.main[1].value == (
        "A coordenação da escola ou faculdade tem poucas vagas de tutoria.  \n"
        "Veja quem priorizar e qual parcela dos alunos em risco cada opção alcança."
    )


def test_unidade_exercicio():
    exercicio = abrir().slider(key="frequencia_exercicio")
    assert exercicio.label == "Exercício (vezes por semana)"
    assert exercicio.help == "A base não informa a unidade. Assumimos vezes por semana."


def test_horas_localizadas():
    horas = [s for s in abrir().slider if "(h/dia)" in s.label]
    assert len(horas) == 5
    assert all(s.format == "localized" and s.step == 0.5 for s in horas)


def test_sem_filtro_mostra_aviso():
    app = abrir()
    assert any("Ligue pelo menos um critério" in aviso.value for aviso in app.info)
    assert not app.get("download_button")


def test_formatacao_da_lista_e_csv():
    lista = pd.DataFrame({
        "Posição": [1], "Código do aluno": ["A"], "Nota estimada": [27.0],
        "Saúde mental": [3], "Entretenimento (h/dia)": [0.1 + 0.2],
    })
    app = abrir()
    with (
        patch("src.metricas.lista_priorizados", return_value=lista),
        patch.object(st, "download_button", wraps=st.download_button) as baixar,
        patch.object(st, "dataframe", wraps=st.dataframe) as tabela,
    ):
        app.radio[0].set_value("Ordem pela nota estimada").run()
    assert not app.exception
    assert baixar.call_args.kwargs["file_name"] == "alunos_priorizados.csv"
    dados = baixar.call_args.args[1]
    assert dados.startswith(b"\xef\xbb\xbf")
    assert dados.decode("utf-8-sig").splitlines() == [
        "Posição;Código do aluno;Nota estimada;Saúde mental;Entretenimento (h/dia)",
        "1;A;27,0;3;0,3",
    ]
    pd.testing.assert_frame_equal(app.tabs[1].dataframe[0].value, lista, check_dtype=False)
    html = tabela.call_args.args[0].to_html()
    for valor in ("1", "27,0", "3", "0,3"):
        assert f">{valor}</td>" in html


def test_lista_e_download_nas_duas_formas():
    app = abrir()
    app.checkbox(key="usar_estudo").check().run()
    for forma in ("Regra simples", "Ordem pela nota estimada"):
        app.radio[0].set_value(forma).run()
        apoio = app.tabs[1]
        assert not app.exception
        assert apoio.dataframe
        lista = apoio.dataframe[0].value
        assert len(lista) == int(apoio.metric[0].value)
        assert ("Dentro das vagas" in lista) == (forma == "Regra simples")
        assert apoio.get("download_button")[0].label == "Baixar lista (CSV)"
    app.slider(key="capacidade").set_value(0).run()
    assert not app.get("download_button")


def test_troca_de_forma_e_capacidade_zero():
    app = abrir()
    app.checkbox(key="usar_estudo").check().run()
    apoio = app.tabs[1]
    assert apoio.metric[0].value == "133"
    assert len(apoio.table) == 1
    app.radio[0].set_value("Ordem pela nota estimada").run()
    assert not app.exception
    assert [m.label for m in app.tabs[1].metric] == [m.label for m in apoio.metric]
    assert [m.label for m in apoio.metric] == ["Selecionados", "Acerto", "Cabe nas vagas?"]
    assert [m.value for m in app.tabs[1].metric] == ["150", "100,0%", "Sim"]
    assert "150 de 280 alunos em risco (53,6%)" in app.tabs[1].subheader[0].value
    assert "130 fora da lista" in app.tabs[1].subheader[0].value
    assert len(app.tabs[1].table) == 1
    app.slider(key="capacidade").set_value(0).run()
    assert not app.exception
    assert [m.value for m in app.tabs[1].metric] == ["0", "0,0%", "Sim"]
    assert "0 de 280 alunos em risco (0,0%)" in app.tabs[1].subheader[0].value
    assert "280 fora da lista" in app.tabs[1].subheader[0].value


def test_filtro_sem_selecionados():
    app = abrir()
    app.checkbox(key="usar_estudo").check().run()
    app.slider(key="limite_estudo").set_value(0.0).run()
    assert not app.exception
    assert any("Nenhum aluno selecionado" in aviso.value for aviso in app.warning)
    assert app.tabs[1].metric[0].value == "0"


def test_habitos_extremos():
    app = abrir()
    assert len(app.tabs[2].slider) == 6
    app.slider(key="horas_estudo_dia").set_value(12.0).run()
    assert not app.exception
    assert 0 <= float(app.tabs[2].metric[0].value.replace(",", ".")) <= 100
