from src.dados import rodar_testes_qualidade

def test_real_passa_em_tudo(con_real):
    r = rodar_testes_qualidade(con_real)
    assert len(r) == 8 and r["falhas"].sum() == 0

def test_detecta_nota_invalida(con_ficticio):
    con_ficticio.execute("UPDATE alunos_analitico SET nota_prova = 120 WHERE id_aluno = (SELECT min(id_aluno) FROM alunos_analitico)")
    r = rodar_testes_qualidade(con_ficticio).set_index("teste")["falhas"]
    assert r.filter(like="nota").iloc[0] == 1

def test_identificadores(con_ficticio):
    con_ficticio.execute("""
        UPDATE alunos_analitico SET id_aluno = CASE id_aluno
            WHEN 'F01' THEN NULL
            WHEN 'F02' THEN ''
            WHEN 'F03' THEN '   '
            WHEN 'F04' THEN 'F05'
            ELSE id_aluno END
    """)
    assert rodar_testes_qualidade(con_ficticio)["falhas"].tolist() == [1, 3, 0, 0, 0, 0, 0, 0]


def test_categorias_desconhecidas(con_ficticio):
    con_ficticio.execute("""
        UPDATE alunos_analitico SET
            genero = CASE WHEN id_aluno = 'F01' THEN NULL ELSE genero END,
            qualidade_dieta = CASE WHEN id_aluno = 'F02' THEN NULL ELSE qualidade_dieta END,
            qualidade_internet = CASE WHEN id_aluno = 'F03' THEN NULL ELSE qualidade_internet END,
            escolaridade_pais = CASE WHEN id_aluno = 'F04' THEN NULL ELSE escolaridade_pais END
    """)
    assert rodar_testes_qualidade(con_ficticio)["falhas"].iloc[6] == 4


def test_limites_e_contagem(con_ficticio):
    con_ficticio.execute("""
        UPDATE alunos_analitico SET frequencia_pct = -1, horas_sono = -1,
            saude_mental_nota = 11 WHERE id_aluno = 'F01';
        DELETE FROM stg_alunos WHERE id_aluno = 'F02';
    """)
    assert rodar_testes_qualidade(con_ficticio)["falhas"].tolist() == [0, 0, 0, 1, 1, 1, 0, 1]
