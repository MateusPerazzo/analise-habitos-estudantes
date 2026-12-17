"""Gráficos compartilhados pelo notebook e pelo aplicativo."""

import pandas as pd
import plotly.graph_objects as go

from src.dados import ORDEM_FAIXAS
from src.metricas import correlacoes_com_nota, diferenca_entretenimento, medias_por_grupo

COR_DESTAQUE = "#4F46E5"
COR_NEUTRA = "#778497"
MAPA_POSITIVO = "#9994EA"
TEXTO = "#1E293B"
SECUNDARIO = "#5B6577"
GRADE = "#E9EDF3"
FUNDO = "#FFFFFF"
FONTE = "system-ui, Segoe UI, sans-serif"
NOTA = "Nota da prova (pontos)"
ESTUDO = "Estudo (h/dia)"
SAUDE = "Saúde mental (1 a 10)"
EIXOS = {
    "faixa_estudo": ESTUDO,
    "faixa_saude_mental": SAUDE,
    "faixa_entretenimento": "Entretenimento (h/dia)",
    "faixa_sono": "Sono (h)",
    "faixa_nota": NOTA,
}
ROTULOS = {
    "idade": "Idade",
    "horas_estudo_dia": "Estudo",
    "horas_redes_sociais": "Redes sociais",
    "horas_netflix": "Netflix",
    "horas_entretenimento": "Entretenimento",
    "frequencia_pct": "Presença",
    "horas_sono": "Sono",
    "frequencia_exercicio": "Exercício",
    "saude_mental_nota": "Saúde mental",
    "nota_prova": "Nota",
}


def _figura(titulo, x, y, legenda=False):
    fig = go.Figure()
    fig.update_layout(
        template="plotly_white", separators=",.",
        paper_bgcolor=FUNDO, plot_bgcolor=FUNDO,
        font=dict(family=FONTE, size=14, color=TEXTO),
        hoverlabel=dict(bgcolor=FUNDO, font_color=TEXTO, bordercolor=GRADE),
        hoverdistance=24,
        title=dict(
            text=titulo, font=dict(size=17, weight=600, color=TEXTO), x=0.015,
            xanchor="left", y=0.95 if "<br>" in titulo else 0.98, yanchor="top",
        ),
        margin=dict(l=16, r=24, t=112 if legenda else 84, b=16),
        xaxis=dict(title=x, automargin=True),
        yaxis=dict(title=y, automargin=True),
        showlegend=legenda, legend=dict(orientation="h", y=1.01, yanchor="bottom",
                                        font_color=SECUNDARIO),
    )
    estilo = dict(gridcolor=GRADE, gridwidth=1, zeroline=False, color=SECUNDARIO,
                  tickfont_size=14, title_font_size=15)
    fig.update_xaxes(**estilo, showgrid=False)
    fig.update_yaxes(**estilo)
    return fig


def grafico_distribuicao_notas(df: pd.DataFrame) -> go.Figure:
    notas = df["nota_prova"]
    teto = (notas == 100).sum()
    abaixo = (notas < 60).sum()
    titulo = "1 aluno ficou abaixo de 60" if abaixo == 1 else f"{abaixo} alunos ficaram abaixo de 60"
    fig = _figura(titulo, NOTA, "Alunos (total)")
    fig.add_histogram(
        x=notas, xbins=dict(start=0, end=101, size=1),
        marker_color=COR_NEUTRA, hovertemplate="%{x} pontos<br>%{y} alunos<extra></extra>",
    )
    fig.add_vline(
        x=60, line_color=SECUNDARIO, line_dash="6px,4px", line_width=1.5,
        annotation_text="Corte 60", annotation_position="top left",
    )
    fig.add_annotation(
        x=100, y=1, yref="paper", xanchor="right", yanchor="bottom", showarrow=False,
        text=f"{teto} {'aluno' if teto == 1 else 'alunos'} com 100",
        font_color=TEXTO, bgcolor=FUNDO,
    )
    return fig.update_layout(bargap=0.2, barcornerradius=4, margin_t=68)


def _mapa(fig, matriz, escala, minimo, maximo, casas):
    textos = matriz.map(
        lambda valor: "" if pd.isna(valor) else f"{valor:z.{casas}f}".replace(".", ",")
    )
    fig.add_heatmap(
        x=matriz.columns, y=matriz.index, z=matriz.to_numpy(),
        text=textos.to_numpy(), texttemplate="%{text}", hoverongaps=False,
        hovertemplate="%{y} × %{x}<br>%{text}<extra></extra>",
        colorscale=escala, zmin=minimo, zmax=maximo, showscale=False,
        xgap=2, ygap=2, textfont=dict(size=14, color=TEXTO),
    )
    fig.update_xaxes(tickangle=-45, title_standoff=8)
    return fig.update_yaxes(autorange="reversed", showgrid=False, title_standoff=8)


def grafico_mapa_correlacao(df: pd.DataFrame) -> go.Figure:
    ordem = correlacoes_com_nota(df)["variavel"].tolist()
    matriz = df[ordem + ["nota_prova"]].corr().rename(index=ROTULOS, columns=ROTULOS)
    titulo = f"{ROTULOS[ordem[0]]} tem a ligação mais forte com a nota"
    if matriz["Nota"].iloc[:-1].isna().all():
        titulo = "Sem variação suficiente para comparar com a nota"
    fig = _figura(f"{titulo}<br>Correlação de Pearson (−1 a 1)", None, None)
    fig.update_layout(height=620)
    # Preserva o intervalo de Pearson e reserva os tons neutros para |r| até 0,05.
    tons = [
        (-1, "#C05621"), (-0.5, "#D97535"), (-0.25, "#EA8B4B"),
        (-0.12, "#F5B885"), (-0.05, "#F4ECE7"), (0, "#F1F1F1"),
        (0.05, "#EDEDF4"), (0.12, "#BCB9F7"), (0.25, "#A09BF2"),
        (0.5, "#7871EA"), (0.65, "#6058E8"), (1, COR_DESTAQUE),
    ]
    escala = [((r + 1) / 2, cor) for r, cor in tons]
    _mapa(fig, matriz, escala, -1, 1, 2)
    # O Heatmap aceita uma única cor de fonte. O destaque branco vale só na célula.
    mapa = fig.data[0]
    rotulos = pd.DataFrame(mapa.text, index=matriz.index, columns=matriz.columns)
    mapa.customdata = mapa.text
    mapa.hovertemplate = "%{y} × %{x}<br>%{customdata}<extra></extra>"
    brancos = "<span style='color:white'>" + rotulos + "</span>"
    mapa.text = rotulos.mask(matriz.abs() >= 0.5, brancos).to_numpy()
    # A correlação de uma variável consigo mesma fica disponível na tabela e no hover.
    for i in range(len(matriz)):
        fig.add_shape(type="rect", x0=i - 0.5, x1=i + 0.5, y0=i - 0.5, y1=i + 0.5,
                      fillcolor=FUNDO, line_width=0)
    return fig


def grafico_estudo_nota(df: pd.DataFrame) -> go.Figure:
    medias = medias_por_grupo(df, "faixa_estudo")
    horas = df.groupby("faixa_estudo")["horas_estudo_dia"].mean()
    maior = medias.loc[medias.nota_media.idxmax()]
    pontos = f"{maior.nota_media:z.1f}".replace(".", ",")
    fig = _figura(f"Maior média de {pontos} pontos<br>com {maior.grupo} de estudo", ESTUDO, NOTA, True)
    fig.add_scatter(
        x=df["horas_estudo_dia"], y=df["nota_prova"], mode="markers", name="Alunos",
        marker=dict(color=COR_NEUTRA, opacity=0.65, size=9, line=dict(width=2, color=FUNDO)),
        hovertemplate="%{x:.1f} h/dia<br>%{y:.1f} pontos<extra></extra>",
    )
    fig.add_scatter(
        x=medias.grupo.map(horas), y=medias.nota_media, text=medias.grupo,
        name="Média por faixa", mode="lines+markers", line=dict(color=COR_DESTAQUE, width=2),
        marker=dict(size=11, line=dict(width=2, color=FUNDO)),
        hovertemplate="%{text}<br>Média de %{y:.1f} pontos<extra></extra>",
    )
    fig.add_annotation(x=horas.loc[maior.grupo], y=maior.nota_media, text=f"Média {pontos}",
                       xanchor="left", xshift=8, yshift=-18, showarrow=False, bgcolor=FUNDO)
    return fig


def grafico_boxplot_faixas(df: pd.DataFrame, coluna_faixa: str) -> go.Figure:
    resumo = medias_por_grupo(df, coluna_faixa)
    maiores = resumo.loc[resumo.nota_media == resumo.nota_media.max(), "grupo"].tolist()
    titulo = f"Maior média na faixa<br>{maiores[0]}"
    if len(maiores) > 1:
        titulo = f"Empate na maior média<br>{', '.join(maiores[:-1])} e {maiores[-1]}"
    if coluna_faixa == "faixa_entretenimento" and {"< 3 h", "6 h ou mais"}.issubset(resumo.grupo):
        diferenca = round(diferenca_entretenimento(df), 1)
        if pd.notna(diferenca) and diferenca != 0:
            sentido = "maior" if diferenca > 0 else "menor"
            pontos = f"{abs(diferenca):.1f}".replace(".", ",")
            titulo = (
                "Quem soma menos de 3 h de redes sociais e Netflix<br>"
                f"tem nota média {pontos} pontos {sentido} que quem soma 6 h ou mais"
            )
    fig = _figura(titulo, EIXOS[coluna_faixa], NOTA)
    for faixa in resumo.itertuples():
        destaque = faixa.grupo in maiores
        fig.add_box(
            y=df.loc[df[coluna_faixa] == faixa.grupo, "nota_prova"],
            name=f"{faixa.grupo} (n={faixa.alunos})",
            marker_color=COR_DESTAQUE if destaque else COR_NEUTRA,
            line_width=2, marker_size=8,
            fillcolor="rgba(79,70,229,0.10)" if destaque else "rgba(119,132,151,0.10)",
            boxmean=True, hovertemplate="%{y:.2f} pontos<extra></extra>",
        )
    return fig.update_xaxes(tickangle=0)


def grafico_saude_mental_por_estudo(df: pd.DataFrame) -> go.Figure:
    matriz = df.pivot_table(
        index="faixa_saude_mental", columns="faixa_estudo", values="nota_prova"
    ).reindex(index=ORDEM_FAIXAS["faixa_saude_mental"], columns=ORDEM_FAIXAS["faixa_estudo"])
    saude, estudo = matriz.stack().idxmax()
    pontos = f"{matriz.loc[saude, estudo]:z.1f}".replace(".", ",")
    fig = _figura(f"Maior média de {pontos} pontos<br>{saude} · {estudo} de estudo", ESTUDO, SAUDE)
    return _mapa(fig, matriz, [FUNDO, MAPA_POSITIVO], 0, 100, 1)


def grafico_cobertura_regras(tabela: pd.DataFrame) -> go.Figure:
    regras = tabela.sort_values("limite_horas")
    fig = _figura(
        "Limites maiores ampliam<br>ou mantêm a cobertura",
        "Estudo abaixo do limite (h/dia)", "Percentual (%)", True,
    )
    rotular = not regras.empty and abs(regras.acerto.iloc[-1] - regras.cobertura.iloc[-1]) > 0.1
    for coluna, cor in [("acerto", COR_NEUTRA), ("cobertura", COR_DESTAQUE)]:
        fig.add_scatter(
            x=regras.limite_horas, y=regras[coluna], name=coluna.capitalize(),
            mode="lines+markers", line=dict(color=cor, width=2),
            marker=dict(size=10, symbol="circle" if coluna == "acerto" else "diamond",
                        line=dict(width=2, color=FUNDO)),
            hovertemplate="Menos de %{x:.2f} h/dia<br>%{y:.1%}",
        )
        if rotular:
            fim = regras.iloc[-1]
            rotulo = f"{coluna.capitalize()} {fim[coluna]:.1%}".replace(".", ",")
            fig.add_annotation(x=fim.limite_horas, y=fim[coluna], text=rotulo,
                               xanchor="left", xshift=8, showarrow=False)
    fig.update_layout(hovermode="x unified", margin_r=164 if rotular else 24)
    return fig.update_yaxes(tickformat=".0%", range=[0, 1.03])
