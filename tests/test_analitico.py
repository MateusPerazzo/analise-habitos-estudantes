def test_entretenimento_e_soma(con_ficticio):
    assert con_ficticio.execute("""SELECT count(*) FROM alunos_analitico
        WHERE abs(horas_entretenimento - (horas_redes_sociais + horas_netflix)) > 1e-9""").fetchone()[0] == 0


def test_limites_das_faixas(con_ficticio):
    # o CSV fictício tem um aluno com exatamente 2,0 h de estudo e um com 0,0 h
    linhas = dict(con_ficticio.execute(
        "SELECT horas_estudo_dia, faixa_estudo FROM alunos_analitico WHERE horas_estudo_dia IN (0, 2)").fetchall())
    assert linhas == {0.0: "< 1 h", 2.0: "2–3 h"}


def test_faixas_cobrem_tudo(con_real):
    for faixa in ["faixa_estudo", "faixa_saude_mental", "faixa_entretenimento", "faixa_sono", "faixa_nota"]:
        assert con_real.execute(f"SELECT count(*) FROM alunos_analitico WHERE {faixa} IS NULL").fetchone()[0] == 0


def test_faixa_sono_real(con_real):
    contagem = dict(con_real.execute("SELECT faixa_sono, count(*) FROM alunos_analitico GROUP BY 1").fetchall())
    assert contagem == {"< 5 h": 109, "5–6 h": 234, "6–7 h": 312, "7–8 h": 226, "8 h ou mais": 119}


def test_carregar_alunos_e_ordem():
    from src.dados import carregar_alunos, ORDEM_FAIXAS
    df = carregar_alunos()
    assert len(df) == 1000
    assert set(df["faixa_estudo"]) <= set(ORDEM_FAIXAS["faixa_estudo"])
