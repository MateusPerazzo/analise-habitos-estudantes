import json
import re

from src.exportar_graficos import exportar_graficos


def test_exportar_graficos_autonomos(tmp_path):
    destino = tmp_path / "graficos"
    exportar_graficos(destino)

    esperados = {
        "mapa_correlacao.html": "Correlação de Pearson",
        "estudo_nota.html": "Média por faixa",
        "boxplot_entretenimento.html": "Entretenimento (h",
    }
    assert {arquivo.name for arquivo in destino.iterdir()} == set(esperados)
    for nome, rotulo in esperados.items():
        html = (destino / nome).read_text(encoding="utf-8")
        assert "plotly.js v" in html
        assert "Plotly.newPlot(" in html
        assert rotulo in html or json.dumps(rotulo)[1:-1] in html
        assert not re.search(r"<script\b[^>]*\bsrc\s*=", html, re.IGNORECASE)
