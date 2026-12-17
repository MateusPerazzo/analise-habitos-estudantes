import pytest

from src.dados import conectar, rodar_testes_qualidade


def falhas(con):
    resultado = rodar_testes_qualidade(con).set_index("teste")["falhas"]
    return resultado[resultado != 0].to_dict()


def test_real_passa_em_tudo(con_real):
    r = rodar_testes_qualidade(con_real)
    assert len(r) == r["teste"].nunique() == 13
    assert r["falhas"].eq(0).all()


def test_detecta_nota_invalida(con_ficticio):
    con_ficticio.execute("UPDATE alunos_analitico SET nota_prova = 120 WHERE id_aluno = 'F01'")
    assert falhas(con_ficticio) == {"nota fora de 0 a 100": 1}


def test_identificadores(con_ficticio):
    con_ficticio.execute("""
        UPDATE alunos_analitico SET id_aluno = CASE id_aluno
            WHEN 'F01' THEN NULL
            WHEN 'F02' THEN ''
            WHEN 'F03' THEN '   '
            WHEN 'F04' THEN 'F05'
            ELSE id_aluno END
    """)
    assert falhas(con_ficticio) == {
        "id repetido": 1, "id vazio": 3, "nulos na camada analítica": 1,
    }


def test_categorias_desconhecidas(con_ficticio):
    con_ficticio.execute("""
        UPDATE alunos_analitico SET
            genero = CASE WHEN id_aluno = 'F01' THEN NULL ELSE genero END,
            qualidade_dieta = CASE WHEN id_aluno = 'F02' THEN NULL ELSE qualidade_dieta END,
            qualidade_internet = CASE WHEN id_aluno = 'F03' THEN NULL ELSE qualidade_internet END,
            escolaridade_pais = CASE WHEN id_aluno = 'F04' THEN NULL ELSE escolaridade_pais END
    """)
    assert falhas(con_ficticio) == {
        "categoria fora do esperado": 4, "nulos na camada analítica": 4,
    }


def test_limites_e_contagem(con_ficticio):
    con_ficticio.execute("""
        UPDATE alunos_analitico SET frequencia_pct = -1, horas_sono = -1,
            saude_mental_nota = 11 WHERE id_aluno = 'F01';
        DELETE FROM stg_alunos WHERE id_aluno = 'F02';
    """)
    assert falhas(con_ficticio) == {
        "frequência fora de 0 a 100": 1,
        "horas negativas": 1,
        "saúde mental fora de 1 a 10": 1,
        "contagem diferente entre camadas": 1,
        "sono fora de 0 a 24 h": 1,
    }


def test_mutacoes_no_csv(tmp_path):
    caminho = tmp_path / "mutacoes.csv"
    caminho.write_text(
        """student_id,age,gender,study_hours_per_day,social_media_hours,netflix_hours,part_time_job,attendance_percentage,sleep_hours,diet_quality,exercise_frequency,parental_education_level,internet_quality,mental_health_rating,extracurricular_participation,exam_score
M01,18,Female,2,1,1,Yes,85,8,Good,3,None,Good,7,No,
M02,18,Female,2,1,1,Maybe,85,8,Good,3,None,Good,7,No,80
M03,18,Female,2,1,1,Yes,85,30,Good,3,None,Good,7,No,80
M04,5,Female,2,1,1,Yes,85,8,Good,3,None,Good,7,No,80
""",
        encoding="utf-8",
    )
    with conectar(caminho) as con:
        assert falhas(con) == {
            "nota fora de 0 a 100": 1,
            "nulos na camada analítica": 2,
            "idade fora de 10 a 100": 1,
            "sono fora de 0 a 24 h": 1,
            "soma de horas acima de 24 h": 1,
        }


@pytest.mark.parametrize("coluna, controles", [
    ("id_aluno", ["id vazio"]),
    ("idade", ["idade fora de 10 a 100"]),
    ("genero", ["categoria fora do esperado"]),
    ("horas_estudo_dia", ["horas negativas", "soma de horas acima de 24 h"]),
    ("horas_redes_sociais", ["horas negativas", "soma de horas acima de 24 h"]),
    ("horas_netflix", ["horas negativas", "soma de horas acima de 24 h"]),
    ("trabalha_meio_periodo", []),
    ("frequencia_pct", ["frequência fora de 0 a 100"]),
    ("horas_sono", ["horas negativas", "sono fora de 0 a 24 h", "soma de horas acima de 24 h"]),
    ("qualidade_dieta", ["categoria fora do esperado"]),
    ("frequencia_exercicio", ["exercício fora de 0 a 7"]),
    ("escolaridade_pais", ["categoria fora do esperado"]),
    ("qualidade_internet", ["categoria fora do esperado"]),
    ("saude_mental_nota", ["saúde mental fora de 1 a 10"]),
    ("participa_extracurricular", []),
    ("nota_prova", ["nota fora de 0 a 100"]),
    ("horas_entretenimento", []),
    ("faixa_estudo", []),
    ("faixa_saude_mental", []),
    ("faixa_entretenimento", []),
    ("faixa_sono", []),
    ("faixa_nota", []),
])
def test_nulo_em_cada_coluna(con_ficticio, coluna, controles):
    con_ficticio.execute(f"UPDATE alunos_analitico SET {coluna} = NULL WHERE id_aluno = 'F01'")
    assert falhas(con_ficticio) == dict.fromkeys(["nulos na camada analítica", *controles], 1)


@pytest.mark.parametrize("coluna, minimo, maximo, controle", [
    ("idade", 10, 100, "idade fora de 10 a 100"),
    ("horas_sono", 0, 24, "sono fora de 0 a 24 h"),
    ("frequencia_exercicio", 0, 7, "exercício fora de 0 a 7"),
])
def test_limites_inclusivos(con_ficticio, coluna, minimo, maximo, controle):
    con_ficticio.execute(f"""
        UPDATE alunos_analitico SET {coluna} = CASE id_aluno
            WHEN 'F01' THEN ?
            WHEN 'F02' THEN ?
            ELSE {coluna} END
    """, [minimo, maximo])
    assert controle not in falhas(con_ficticio)
    con_ficticio.execute(f"""
        UPDATE alunos_analitico SET {coluna} = {coluna} + CASE id_aluno
            WHEN 'F01' THEN -1 WHEN 'F02' THEN 1 ELSE 0 END
    """)
    assert falhas(con_ficticio)[controle] == 2


def test_soma_das_quatro_atividades(con_ficticio):
    con_ficticio.execute("""
        UPDATE alunos_analitico SET horas_estudo_dia = 8, horas_redes_sociais = 4,
            horas_netflix = 3, horas_sono = 9 WHERE id_aluno = 'F01'
    """)
    assert falhas(con_ficticio) == {}
    con_ficticio.execute("UPDATE alunos_analitico SET horas_netflix = 3.1 WHERE id_aluno = 'F01'")
    assert falhas(con_ficticio) == {"soma de horas acima de 24 h": 1}
