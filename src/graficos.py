"""Gráficos compartilhados pelo notebook e pelo aplicativo."""

import pandas as pd
import plotly.graph_objects as go

from src.dados import ORDEM_FAIXAS
from src.metricas import correlacoes_com_nota, diferenca_entretenimento, medias_por_grupo

COR_DESTAQUE = "#4F46E5"
COR_NEUTRA = "#9CA3AF"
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
        title=dict(
            text=titulo, font_size=16, x=0.02, xanchor="left",
            y=0.95 if "<br>" in titulo else 0.98, yanchor="top",
        ),
        margin=dict(l=12, r=16, t=104 if legenda else 78, b=12),
        xaxis=dict(title=x, automargin=True),
        yaxis=dict(title=y, automargin=True),
        showlegend=legenda, legend=dict(orientation="h", y=1.01, yanchor="bottom"),
    )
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
        x=60, line_color=COR_DESTAQUE, line_dash="dash",
        annotation_text="Corte 60", annotation_position="top left",
    )
    fig.add_annotation(
        x=100, y=1, yref="paper", xanchor="right", yanchor="bottom", showarrow=False,
        text=f"{teto} {'aluno' if teto == 1 else 'alunos'} com 100",
        font_color=COR_DESTAQUE, bgcolor="white",
    )
    return fig.update_layout(bargap=0.04)


def _mapa(fig, matriz, escala, minimo, maximo, casas):
    # O Plotly escolhe automaticamente texto claro ou escuro conforme o fundo.
    textos = matriz.map(
        lambda valor: "" if pd.isna(valor) else f"{valor:z.{casas}f}".replace(".", ",")
    )
    fig.add_heatmap(
        x=matriz.columns, y=matriz.index, z=matriz.to_numpy(),
        text=textos.to_numpy(), texttemplate="%{text}", hoverongaps=False,
        hovertemplate="%{y} × %{x}<br>%{text}<extra></extra>",
        colorscale=escala, zmin=minimo, zmax=maximo, showscale=False,
        xgap=1, ygap=1,
    )
    fig.update_xaxes(tickangle=-60, tickfont_size=11, title_standoff=8)
    return fig.update_yaxes(autorange="reversed", tickfont_size=11, title_standoff=8)


def grafico_mapa_correlacao(df: pd.DataFrame) -> go.Figure:
    ordem = correlacoes_com_nota(df)["variavel"].tolist()
    matriz = df[ordem + ["nota_prova"]].corr().rename(index=ROTULOS, columns=ROTULOS)
    titulo = f"{ROTULOS[ordem[0]]} tem a ligação mais forte com a nota"
    if matriz["Nota"].iloc[:-1].isna().all():
        titulo = "Sem variação suficiente para comparar com a nota"
    fig = _figura(f"{titulo}<br>Correlação de Pearson (−1 a 1)", None, None)
    fig.update_layout(height=560)
    return _mapa(fig, matriz, [COR_NEUTRA, "white", COR_DESTAQUE], -1, 1, 2)


def grafico_estudo_nota(df: pd.DataFrame) -> go.Figure:
    medias = medias_por_grupo(df, "faixa_estudo")
    horas = df.groupby("faixa_estudo")["horas_estudo_dia"].mean()
    maior = medias.loc[medias.nota_media.idxmax()]
    pontos = f"{maior.nota_media:z.1f}".replace(".", ",")
    fig = _figura(f"Maior média de {pontos} pontos<br>com {maior.grupo} de estudo", ESTUDO, NOTA, True)
    fig.add_scatter(
        x=df["horas_estudo_dia"], y=df["nota_prova"], mode="markers", name="Alunos",
        marker=dict(color=COR_NEUTRA, opacity=0.5, size=6),
        hovertemplate="%{x:.1f} h/dia<br>%{y:.1f} pontos<extra></extra>",
    )
    return fig.add_scatter(
        x=medias.grupo.map(horas), y=medias.nota_media, text=medias.grupo,
        name="Média por faixa", mode="lines+markers", line_color=COR_DESTAQUE,
        marker_size=9, hovertemplate="%{text}<br>Média de %{y:.1f} pontos<extra></extra>",
    )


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
        fig.add_box(
            y=df.loc[df[coluna_faixa] == faixa.grupo, "nota_prova"],
            name=f"{faixa.grupo} (n={faixa.alunos})",
            marker_color=COR_DESTAQUE if faixa.grupo in maiores else COR_NEUTRA,
            boxmean=True, hovertemplate="%{y:.2f} pontos<extra></extra>",
        )
    return fig.update_xaxes(tickangle=-45)


def grafico_saude_mental_por_estudo(df: pd.DataFrame) -> go.Figure:
    matriz = df.pivot_table(
        index="faixa_saude_mental", columns="faixa_estudo", values="nota_prova"
    ).reindex(index=ORDEM_FAIXAS["faixa_saude_mental"], columns=ORDEM_FAIXAS["faixa_estudo"])
    saude, estudo = matriz.stack().idxmax()
    pontos = f"{matriz.loc[saude, estudo]:z.1f}".replace(".", ",")
    fig = _figura(f"Maior média de {pontos} pontos<br>{saude} · {estudo} de estudo", ESTUDO, SAUDE)
    return _mapa(fig, matriz, ["white", COR_DESTAQUE], 0, 100, 1)


def grafico_cobertura_regras(tabela: pd.DataFrame) -> go.Figure:
    regras = tabela.sort_values("limite_horas")
    fig = _figura(
        "Limites maiores ampliam<br>ou mantêm a cobertura",
        "Estudo abaixo do limite (h/dia)", "Percentual (%)", True,
    )
    for coluna, cor in [("acerto", COR_NEUTRA), ("cobertura", COR_DESTAQUE)]:
        fig.add_scatter(
            x=regras.limite_horas, y=regras[coluna], name=coluna.capitalize(),
            mode="lines+markers", line_color=cor,
            hovertemplate="Menos de %{x:.2f} h/dia<br>%{y:.1%}",
        )
    return fig.update_yaxes(tickformat=".0%", range=[0, 1.03])
