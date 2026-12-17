"""Exporta os três gráficos obrigatórios para consulta sem internet."""

from pathlib import Path

from src.dados import RAIZ, carregar_alunos
from src.graficos import (
    grafico_boxplot_faixas,
    grafico_estudo_nota,
    grafico_mapa_correlacao,
)


def exportar_graficos(destino: Path = RAIZ / ".venv/graficos_html") -> None:
    alunos = carregar_alunos()
    destino.mkdir(parents=True, exist_ok=True)
    figuras = {
        "mapa_correlacao.html": grafico_mapa_correlacao(alunos),
        "estudo_nota.html": grafico_estudo_nota(alunos),
        "boxplot_entretenimento.html": grafico_boxplot_faixas(alunos, "faixa_entretenimento"),
    }
    for nome, fig in figuras.items():
        fig.write_html(destino / nome, include_plotlyjs=True)


if __name__ == "__main__":
    exportar_graficos()
