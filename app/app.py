import sys
from pathlib import Path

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
    estimar_nota,
    lista_priorizados,
    priorizar_por_estimativa,
    treinar_modelo,
)

TITULO = "Hábitos e desempenho de estudantes"
st.set_page_config(page_title=TITULO, layout="wide")

obter_alunos = st.cache_data(carregar_alunos)
obter_modelo = st.cache_resource(treinar_modelo)


def decimal(valor):
    return f"{valor:.1f}".replace(".", ",")


def percentual(fracao):
    return decimal(fracao * 100) + "%"


def mostrar_grafico(figura):
    figura.update_layout(separators=",.")
    st.plotly_chart(figura, theme=None, config={"displayModeBar": False})


def visao_geral(alunos):
    notas = alunos["nota_prova"]
    total, media, risco = st.columns(3)
    total.metric("Alunos", f"{len(alunos):,}".replace(",", "."))
    media.metric("Nota média", decimal(notas.mean()))
    risco.metric("Abaixo de 60", percentual((notas < 60).mean()))
    mostrar_grafico(grafico_distribuicao_notas(alunos).update_layout(height=320))
    mostrar_grafico(grafico_mapa_correlacao(alunos))
    mostrar_grafico(grafico_estudo_nota(alunos))


def criterios():
    st.caption("O aluno precisa atender a todos os critérios ligados.")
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
    total, acerto, cobertura, fora, cabe = st.columns(5)
    total.metric("Selecionados", resultado.selecionados)
    acerto.metric("Acerto", percentual(resultado.acerto),
                  help="Parcela dos selecionados com nota abaixo do corte.")
    cobertura.metric("Cobertura", percentual(resultado.cobertura),
                     help="Parcela dos alunos abaixo do corte que recebeu prioridade.")
    fora.metric("Risco fora da lista", resultado.em_risco_fora,
                help="Alunos em risco que ficaram fora da seleção.")
    cabe.metric("Cabe nas vagas?", "Sim" if resultado.cabe_na_capacidade else "Não")


def mostrar_lista(lista):
    if lista.empty:
        return
    st.subheader("Alunos priorizados")
    st.dataframe(lista.style.format(precision=1, decimal=","), height=350, hide_index=True)
    conteudo = lista.to_csv(index=False, sep=";", decimal=",", float_format="%.1f")
    st.download_button(
        "Baixar lista (CSV)", conteudo.encode("utf-8-sig"),
        file_name="alunos_priorizados.csv", mime="text/csv",
    )
    st.caption(
        "Os hábitos indicam quem tem maior chance de ir mal na prova, mas não explicam "
        "o motivo. É preciso conversar com cada aluno."
    )


def mostrar_comparacao(alunos, modelo, capacidade, corte):
    st.markdown("**Comparação com regra fixa**")
    st.caption(
        "Os filtros não alteram esta tabela. A regra de menos de 2 h de estudo por dia "
        "seleciona todos que atendem ao critério, mesmo se faltarem vagas. A coluna “Em risco” conta os selecionados abaixo do corte."
    )
    tabela = comparar_priorizacoes(alunos, capacidade, corte, modelo=modelo).set_index("forma")
    for coluna in ("acerto", "cobertura"):
        tabela[coluna] = tabela[coluna].map(percentual)
    st.table(tabela.rename_axis("Prioridade").rename(columns={
        "selecionados": "Selecionados",
        "em_risco_selecionados": "Em risco",
        "acerto": "Acerto",
        "cobertura": "Cobertura",
        "vagas_sem_uso": "Vagas livres",
    }))
    st.caption(
        "A base histórica parece sintética e inclui alunos usados no treino. "
        "Os resultados podem ser otimistas e não garantem o mesmo desempenho em outra turma."
    )


def priorizar_apoio(alunos, modelo):
    forma = st.radio("Como priorizar?", ["Regra simples", "Ordem pela nota estimada"],
                     horizontal=True)
    esquerda, direita = st.columns(2)
    corte = esquerda.slider("Em risco se a nota for menor que", 0, 100, 60)
    capacidade = direita.slider("Capacidade (vagas)", 0, len(alunos), 150, key="capacidade")
    filtros = {}
    if forma == "Regra simples":
        filtros = criterios()
        resultado = avaliar_regra(alunos, nota_corte=corte, capacidade=capacidade, **filtros)
        if all(valor is None for valor in filtros.values()):
            st.info("Ligue pelo menos um critério para selecionar alunos.")
        elif not resultado.selecionados:
            st.warning("Nenhum aluno selecionado com esses critérios.")
    else:
        st.caption("Os alunos com as menores notas estimadas ocupam as vagas primeiro.")
        resultado = priorizar_por_estimativa(alunos, modelo, capacidade, corte)
    mostrar_resultado(resultado)
    mostrar_lista(lista_priorizados(alunos, modelo, forma, capacidade, corte, **filtros))
    mostrar_comparacao(alunos, modelo, capacidade, corte)
    st.caption("O gráfico considera apenas o tempo de estudo e a nota de corte escolhida.")
    limites = comparar_limites_estudo(alunos, [i / 2 for i in range(1, 13)], corte)
    mostrar_grafico(grafico_cobertura_regras(limites))


def estimar(modelo):
    controles = {
        "horas_estudo_dia": ("Estudo (h/dia)", 0.0, 12.0, 3.0, 0.5),
        "saude_mental_nota": ("Saúde mental (1 a 10)", 1, 10, 5, 1),
        "horas_entretenimento": ("Redes sociais e Netflix (h/dia)", 0.0, 13.0, 4.0, 0.5),
        "horas_sono": ("Sono (h/dia)", 0.0, 12.0, 7.0, 0.5),
        "frequencia_exercicio": ("Exercício (vezes por semana)", 0, 6, 3, 1),
        "frequencia_pct": ("Frequência às aulas (%)", 0, 100, 85, 1),
    }
    destaque = st.container(border=True)
    colunas = st.columns(2)
    habitos = {
        nome: colunas[i % 2].slider(
            *controles[nome], key=nome,
            format="localized" if nome.startswith("horas_") else "%d",
            help=("A base não informa a unidade. Assumimos vezes por semana."
                  if nome == "frequencia_exercicio" else None),
        )
        for i, nome in enumerate(VARIAVEIS_MODELO)
    }
    nota = estimar_nota(modelo, habitos)
    valor, margem = destaque.columns(2)
    valor.metric("Nota estimada (0 a 100)", decimal(nota))
    margem.metric("Erro médio no teste", f"± {decimal(modelo.mae)} pontos")
    destaque.caption(
        "A estimativa usa associações entre hábitos e notas nesta amostra. "
        "Mudar um hábito não garante uma mudança na nota. O erro individual pode ser maior."
    )


alunos = obter_alunos()
modelo = obter_modelo(alunos)
st.html('<style>[data-testid="stMainBlockContainer"] { padding-top: 3.75rem; }</style>')
st.title(TITULO)
st.markdown(
    "Com poucas vagas de tutoria, a coordenação da escola ou faculdade precisa decidir "
    "quem recebe apoio primeiro. Compare a proporção de alunos em risco que cada forma "
    "de seleção alcança."
)
geral, apoio, estimativa = st.tabs(["Visão geral", "Priorizar apoio", "Estimar nota"])
with geral:
    visao_geral(alunos)
with apoio:
    priorizar_apoio(alunos, modelo)
with estimativa:
    estimar(modelo)

