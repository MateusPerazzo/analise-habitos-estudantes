CREATE OR REPLACE TABLE alunos_analitico AS
SELECT
    *,
    horas_redes_sociais + horas_netflix AS horas_entretenimento,
    CASE
        WHEN horas_estudo_dia < 1 THEN '< 1 h'
        WHEN horas_estudo_dia < 2 THEN '1–2 h'
        WHEN horas_estudo_dia < 3 THEN '2–3 h'
        WHEN horas_estudo_dia < 4 THEN '3–4 h'
        WHEN horas_estudo_dia < 5 THEN '4–5 h'
        WHEN horas_estudo_dia < 6 THEN '5–6 h'
        WHEN horas_estudo_dia >= 6 THEN '6 h ou mais'
    END AS faixa_estudo,
    CASE
        WHEN saude_mental_nota BETWEEN 1 AND 3 THEN 'Baixa (1–3)'
        WHEN saude_mental_nota BETWEEN 4 AND 7 THEN 'Média (4–7)'
        WHEN saude_mental_nota BETWEEN 8 AND 10 THEN 'Alta (8–10)'
    END AS faixa_saude_mental,
    CASE
        WHEN horas_entretenimento < 3 THEN '< 3 h'
        WHEN horas_entretenimento < 6 THEN '3–6 h'
        WHEN horas_entretenimento >= 6 THEN '6 h ou mais'
    END AS faixa_entretenimento,
    CASE
        WHEN horas_sono < 5 THEN '< 5 h'
        WHEN horas_sono < 6 THEN '5–6 h'
        WHEN horas_sono < 7 THEN '6–7 h'
        WHEN horas_sono < 8 THEN '7–8 h'
        WHEN horas_sono >= 8 THEN '8 h ou mais'
    END AS faixa_sono,
    CASE
        WHEN nota_prova < 40 THEN '< 40'
        WHEN nota_prova < 50 THEN '40–49'
        WHEN nota_prova < 60 THEN '50–59'
        WHEN nota_prova < 70 THEN '60–69'
        WHEN nota_prova < 80 THEN '70–79'
        WHEN nota_prova < 90 THEN '80–89'
        WHEN nota_prova <= 100 THEN '90–100'
    END AS faixa_nota
FROM stg_alunos;
