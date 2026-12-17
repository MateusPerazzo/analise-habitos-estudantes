import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.dados import carregar_alunos
from src.graficos import (
    grafico_cobertura_regras,
    grafico_distribuicao_notas,
    grafico_estudo_nota,
    grafico_mapa_correlacao,
)
from src.metricas import (
    VARIAVEIS_MODELO,
    avaliar_regra,
    comparar_limites_estudo,
    comparar_priorizacoes,
    estimar_nota_bruta,
    estimativas_cruzadas,
    lista_priorizados,
    priorizar_por_estimativa,
    priorizar_por_estudo,
    treinar_modelo,
)

TITULO = "Hábitos e desempenho de estudantes"
st.set_page_config(page_title=TITULO, layout="wide")

obter_alunos = st.cache_data(carregar_alunos)
obter_modelo = st.cache_resource(treinar_modelo)
obter_estimativas = st.cache_data(estimativas_cruzadas)


def decimal(valor):
    return f"{valor:.1f}".replace(".", ",")


def percentual(fracao):
    return decimal(fracao * 100) + "%"


def mostrar_grafico(figura, tabela, titulo, legenda=None):
    with st.container(border=True):
        st.plotly_chart(figura, theme=None, config={"displayModeBar": False})
        if legenda:
            st.caption(legenda)
        dados = st.expander(f"Ver tabela de {titulo}", on_change="rerun")
        if dados.open:
            dados.dataframe(tabela, hide_index=True, height="auto")


def visao_geral(alunos):
    notas = alunos["nota_prova"]
    total = f"{len(alunos):,}".replace(",", ".")
    st.markdown(
        f"Dos **{total} alunos**, **{percentual((notas < 60).mean())}** ficaram abaixo de 60. "
        f"A nota média foi **{decimal(notas.mean())}**."
    )
    mostrar_grafico(
        grafico_distribuicao_notas(alunos).update_layout(height=320),
        notas.rename("Nota da prova").to_frame().style.format(precision=1, decimal=","),
        "notas",
    )
    mapa = grafico_mapa_correlacao(alunos)
    serie = mapa.data[0]
    matriz = pd.DataFrame(serie.z, index=serie.y, columns=serie.x)
    mostrar_grafico(
        mapa,
        matriz.rename_axis("Variável").reset_index().style.format(precision=2, decimal=","),
        "correlações",
        legenda=(
            "Entretenimento é a soma de redes sociais e Netflix. "
            "Por isso, tem correlação alta com as duas (0,74 e 0,68)."
        ),
    )
    mostrar_grafico(
        grafico_estudo_nota(alunos),
        alunos[["horas_estudo_dia", "nota_prova"]].rename(columns={
            "horas_estudo_dia": "Estudo (h/dia)", "nota_prova": "Nota da prova",
        }).style.format(precision=1, decimal=","),
        "estudo e nota",
    )


def criterios():
    st.markdown("Quem atende a todos os critérios entra por ordem de menos horas de estudo, até preencher as vagas. A nota estimada é só informativa.")
    estudo, saude, lazer = st.columns(3)
    usar_estudo = estudo.checkbox("Estudo", key="usar_estudo")
    horas = estudo.slider("Menos de (h/dia)", 0.0, 9.0, 2.0, 0.5,
                          format="localized", key="limite_estudo", disabled=not usar_estudo)
    usar_saude = saude.checkbox("Saúde mental")
    pontos = saude.slider("Até (de 1 a 10)", 1, 10, 3, disabled=not usar_saude)
    usar_lazer = lazer.checkbox("Entretenimento")
    minimo = lazer.slider("A partir de (h/dia)", 0.0, 13.0, 6.0, 0.5,
                          format="localized", disabled=not usar_lazer)
    return {
        "max_horas_estudo": horas if usar_estudo else None,
        "max_saude_mental": pontos if usar_saude else None,
        "min_horas_entretenimento": minimo if usar_lazer else None,
    }


def mostrar_resultado(resultado):
    if resultado.total_em_risco:
        grupo = "aluno" if resultado.total_em_risco == 1 else "alunos"
        st.subheader(
            f"A seleção inclui {resultado.em_risco_selecionados} de "
            f"{resultado.total_em_risco} {grupo} em risco "
            f"({percentual(resultado.cobertura)}). Máximo com essas vagas: "
            f"{percentual(resultado.cobertura_maxima)}. Há {resultado.em_risco_fora} fora da lista.",
            anchor=False,
        )
        # A barra nativa do Streamlit trunca a cobertura em pontos percentuais inteiros.
        st.html(
            f'<div role="img" aria-label="Cobertura de {percentual(resultado.cobertura)}" '
            'style="height:8px;background:#E2E8F0;border-radius:4px">'
            f'<div style="width:{resultado.cobertura:.8%};height:100%;'
            'background:#4F46E5;border-radius:4px"></div></div>'
        )
    else:
        st.subheader("Nenhum aluno ficou abaixo da nota de corte.", anchor=False)
    total, acerto, livres = st.columns(3)
    total.metric("Selecionados", resultado.selecionados)
    acerto.metric("Acerto", percentual(resultado.acerto),
                  help="Parcela dos selecionados com nota abaixo do corte.")
    livres.metric("Vagas livres", resultado.capacidade - resultado.selecionados)
    if resultado.total_em_risco > resultado.capacidade and resultado.acerto == 1:
        st.caption(
            "100% de acerto significa que todos os selecionados estavam em risco. "
            "As vagas não bastam para atender a todos em risco."
        )


def mostrar_lista(lista):
    if lista.empty:
        return
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.subheader("Alunos priorizados", anchor=False)
            conteudo = lista.to_csv(index=False, sep=";", decimal=",", float_format="%.1f")
            st.download_button(
                "Baixar lista (CSV)", conteudo.encode("utf-8-sig"),
                file_name="alunos_priorizados.csv", mime="text/csv", type="primary",
            )
        st.dataframe(lista.style.format(precision=1, decimal=","), height=326,
                     row_height=32, hide_index=True)


def mostrar_comparacao(alunos, capacidade, corte, estimativas):
    st.subheader("Comparação com as mesmas vagas", anchor=False)
    st.markdown(
        "A regra fixa considera quem estuda menos de 2 h por dia. Se faltarem vagas, "
        "entram primeiro os que estudam menos. Os filtros acima não alteram a comparação."
    )
    st.caption(
        "Dividimos a turma em 5 partes. Para estimar a nota de cada parte, usamos só as outras 4. "
        "A cobertura máxima é o número de vagas dividido pelo total em risco, até 100%."
    )
    tabela = comparar_priorizacoes(alunos, capacidade, corte, estimativas=estimativas).set_index("forma")
    for coluna in ("acerto", "cobertura", "cobertura_maxima"):
        tabela[coluna] = tabela[coluna].map(percentual)
    st.table(tabela.rename_axis("Prioridade").rename(columns={
        "selecionados": "Selecionados",
        "em_risco_selecionados": "Em risco",
        "acerto": "Acerto",
        "cobertura": "Cobertura",
        "cobertura_maxima": "Máximo",
        "vagas_sem_uso": "Vagas livres",
    }))


def configurar_prioridade(alunos, estimativas):
    forma = st.radio(
        "Como priorizar?",
        ["Regra simples", "Menos horas de estudo primeiro", "Ordem pela nota estimada"],
        horizontal=True,
    )
    esquerda, direita = st.columns(2)
    corte = esquerda.slider("Em risco se a nota for menor que", 0, 100, 60)
    capacidade = direita.slider("Capacidade (vagas)", 0, len(alunos), 150, key="capacidade")
    filtros = {}
    if forma == "Regra simples":
        filtros = criterios()
        resultado = avaliar_regra(alunos, nota_corte=corte, capacidade=capacidade, **filtros)
        if all(valor is None for valor in filtros.values()):
            st.info("Ligue pelo menos um critério para selecionar alunos.")
        elif capacidade and not resultado.selecionados:
            st.warning("Nenhum aluno selecionado com esses critérios.")
    elif forma == "Menos horas de estudo primeiro":
        st.caption("A ordem depende apenas do tempo de estudo. A nota estimada é só informativa.")
        resultado = priorizar_por_estudo(alunos, capacidade, corte)
    else:
        resultado = priorizar_por_estimativa(
            alunos, None, capacidade, corte, estimativas=estimativas
        )
    return forma, capacidade, corte, filtros, resultado


def priorizar_apoio(alunos):
    st.markdown(
        "Uso previsto: uma turma nova, que ainda não fez a prova. A escola coleta os hábitos "
        "no início do período e a estimativa indica quem pode ficar abaixo do corte na próxima "
        "prova, a tempo de oferecer tutoria. Nesta base, a nota real serve só de gabarito "
        "para avaliar a seleção."
    )
    estimativas = obter_estimativas(alunos)
    with st.container(border=True):
        forma, capacidade, corte, filtros, resultado = configurar_prioridade(
            alunos, estimativas
        )
    with st.container(border=True):
        mostrar_resultado(resultado)
    mostrar_lista(lista_priorizados(
        alunos, None, forma, capacidade, corte, estimativas=estimativas, **filtros
    ))
    st.info(
        "A base histórica parece sintética. Os resultados podem ser otimistas.  \n"
        "A lista indica risco sem explicar o motivo. Converse com cada aluno."
    )
    with st.container(border=True):
        mostrar_comparacao(alunos, capacidade, corte, estimativas)
    st.caption("O gráfico abaixo mostra todos os alunos elegíveis antes de limitar as vagas.")
    limites = comparar_limites_estudo(alunos, [i / 2 for i in range(1, 13)], corte)
    mostrar_grafico(
        grafico_cobertura_regras(limites),
        limites.rename(columns={
            "limite_horas": "Estudo abaixo de (h/dia)", "selecionados": "Selecionados",
            "em_risco_selecionados": "Em risco", "acerto": "Acerto", "cobertura": "Cobertura",
        }).style.format({"Acerto": percentual, "Cobertura": percentual}, precision=1, decimal=","),
        "limites de estudo",
    )


def estimar(alunos, modelo):
    controles = {
        "horas_estudo_dia": ("Estudo (h/dia)", 3.0),
        "saude_mental_nota": ("Saúde mental (1 a 10)", 5),
        "horas_entretenimento": ("Redes sociais e Netflix (h/dia)", 4.0),
        "horas_sono": ("Sono (h/dia)", 7.0),
        "frequencia_exercicio": ("Exercício (vezes por semana)", 3),
        "frequencia_pct": ("Frequência às aulas (%)", 85.0),
    }
    destaque = st.container(border=True)
    colunas = st.container(border=True).columns(2, gap="large")
    habitos = {}
    for i, nome in enumerate(VARIAVEIS_MODELO):
        rotulo, padrao = controles[nome]
        inteiro = isinstance(padrao, int)
        minimo = round(alunos[nome].min().item(), 1)
        maximo = round(alunos[nome].max().item(), 1)
        habitos[nome] = colunas[i % 2].slider(
            rotulo, minimo, maximo, min(maximo, max(minimo, padrao)), 1 if inteiro else 0.1,
            key=nome, format="%d" if inteiro else "localized",
            help=("A base não informa a unidade. Assumimos vezes por semana."
                  if nome == "frequencia_exercicio" else None),
        )
    bruta = estimar_nota_bruta(modelo, habitos)
    nota = max(0.0, min(100.0, bruta))
    valor, margem = destaque.columns([1, 2])
    valor.metric("Nota estimada (0 a 100)", decimal(nota))
    limite = f"{modelo.erro_p90:.2f}".replace(".", ",")
    margem.markdown(
        f"Em **90% dos alunos de teste**, o erro ficou abaixo de **{limite} pontos**."
    )
    margem.caption(f"Erro médio no teste de {decimal(modelo.mae)} pontos.")
    if bruta != nota:
        destaque.warning(
            f"A previsão saiu da escala da prova. Limitamos a nota exibida a {nota:.0f}."
        )
    st.info(
        "O erro individual pode ser maior. A estimativa mostra associações. "
        "Mudar um hábito não garante uma nota melhor."
    )


alunos = obter_alunos()
modelo = obter_modelo(alunos)
st.html("""
<style>
[data-testid="stMainBlockContainer"] {max-width: 76rem; padding: 3.5rem 2rem;}
[data-testid="stLayoutWrapper"] {background: #fff; border-radius: .75rem;}
[data-testid="stDownloadButton"] button {background: #4F46E5; color: white;}
[data-testid="stSlider"] [disabled] p, [data-testid="stSliderTickBar"] p {color: #5B6577;}
[data-testid="stElementContainer"]:has(h1) + [data-testid="stElementContainer"] p {color: #5B6577;}
[data-testid="stMarkdownContainer"] p {max-width: 78ch;}
@media (max-width: 850px) {
    [data-testid="stMainBlockContainer"] {padding-inline: 1rem;}
}
</style>
""")
st.title(TITULO)
st.markdown(
    "A coordenação da escola ou faculdade tem poucas vagas de tutoria.  \n"
    "Veja quem priorizar e qual parcela dos alunos em risco cada opção alcança."
)
geral, apoio, estimativa = st.tabs(["Visão geral", "Priorizar apoio", "Estimar nota"])
with geral:
    visao_geral(alunos)
with apoio:
    priorizar_apoio(alunos)
with estimativa:
    estimar(alunos, modelo)

