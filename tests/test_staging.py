def test_staging_tem_colunas_traduzidas(con_ficticio):
    colunas = [c[0] for c in con_ficticio.execute("DESCRIBE stg_alunos").fetchall()]
    assert colunas == ["id_aluno", "idade", "genero", "horas_estudo_dia", "horas_redes_sociais",
        "horas_netflix", "trabalha_meio_periodo", "frequencia_pct", "horas_sono", "qualidade_dieta",
        "frequencia_exercicio", "escolaridade_pais", "qualidade_internet", "saude_mental_nota",
        "participa_extracurricular", "nota_prova"]

def test_none_vira_nao_informado(con_ficticio):
    assert con_ficticio.execute(
        "SELECT count(*) FROM stg_alunos WHERE escolaridade_pais = 'Não informado'").fetchone()[0] == 1
    assert con_ficticio.execute(
        "SELECT count(*) FROM stg_alunos WHERE escolaridade_pais IS NULL").fetchone()[0] == 0

def test_tipos(con_ficticio):
    tipos = dict((c[0], c[1]) for c in con_ficticio.execute("DESCRIBE stg_alunos").fetchall())
    assert tipos["idade"] == "INTEGER" and tipos["nota_prova"] == "DOUBLE"
    assert tipos["trabalha_meio_periodo"] == "BOOLEAN"
    assert con_ficticio.execute(
        "SELECT DISTINCT qualidade_dieta FROM stg_alunos ORDER BY qualidade_dieta"
    ).fetchall() == [("Ruim",), ("Regular",), ("Boa",)]
    assert con_ficticio.execute(
        "SELECT DISTINCT qualidade_internet FROM stg_alunos ORDER BY qualidade_internet"
    ).fetchall() == [("Ruim",), ("Média",), ("Boa",)]

def test_real_mil_alunos_e_91_nao_informado(con_real):
    assert con_real.execute("SELECT count(*) FROM stg_alunos").fetchone()[0] == 1000
    assert con_real.execute(
        "SELECT count(*) FROM stg_alunos WHERE escolaridade_pais = 'Não informado'").fetchone()[0] == 91
