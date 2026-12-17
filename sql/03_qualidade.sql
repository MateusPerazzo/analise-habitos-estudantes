SELECT 'id repetido' AS teste, count(id_aluno) - count(DISTINCT id_aluno) AS falhas
FROM alunos_analitico
WHERE trim(id_aluno) <> ''

UNION ALL
SELECT 'id vazio', count(*)
FROM alunos_analitico
WHERE id_aluno IS NULL OR trim(id_aluno) = ''

UNION ALL
SELECT 'nota fora de 0 a 100', count(*)
FROM alunos_analitico
WHERE (nota_prova BETWEEN 0 AND 100) IS NOT TRUE

UNION ALL
SELECT 'frequência fora de 0 a 100', count(*)
FROM alunos_analitico
WHERE (frequencia_pct BETWEEN 0 AND 100) IS NOT TRUE

UNION ALL
SELECT 'horas negativas', count(*)
FROM alunos_analitico
WHERE (horas_estudo_dia >= 0 AND horas_redes_sociais >= 0
   AND horas_netflix >= 0 AND horas_sono >= 0) IS NOT TRUE

UNION ALL
SELECT 'saúde mental fora de 1 a 10', count(*)
FROM alunos_analitico
WHERE (saude_mental_nota BETWEEN 1 AND 10) IS NOT TRUE

UNION ALL
SELECT 'categoria fora do esperado', count(*)
FROM alunos_analitico
-- Uma categoria desconhecida vira NULL no staging.
WHERE (genero IN ('Feminino', 'Masculino', 'Outro')
   AND qualidade_dieta IN ('Ruim', 'Regular', 'Boa')
   AND qualidade_internet IN ('Ruim', 'Média', 'Boa')
   AND escolaridade_pais IN ('Ensino médio', 'Graduação', 'Mestrado', 'Não informado')
) IS NOT TRUE

UNION ALL
SELECT 'contagem diferente entre camadas',
       CASE WHEN bruta = tratada AND tratada = analitica THEN 0 ELSE 1 END
FROM (
    SELECT (SELECT count(*) FROM raw_alunos) AS bruta,
           (SELECT count(*) FROM stg_alunos) AS tratada,
           (SELECT count(*) FROM alunos_analitico) AS analitica
) AS contagens

UNION ALL
-- Desconta as linhas completas para contar cada linha com nulos uma única vez.
SELECT 'nulos na camada analítica',
       (SELECT count(*) FROM alunos_analitico) - count(*)
FROM alunos_analitico
WHERE COLUMNS(*) IS NOT NULL

UNION ALL
SELECT 'idade fora de 10 a 100', count(*)
FROM alunos_analitico
WHERE (idade BETWEEN 10 AND 100) IS NOT TRUE

UNION ALL
SELECT 'sono fora de 0 a 24 h', count(*)
FROM alunos_analitico
WHERE (horas_sono BETWEEN 0 AND 24) IS NOT TRUE

UNION ALL
SELECT 'exercício fora de 0 a 7', count(*)
FROM alunos_analitico
WHERE (frequencia_exercicio BETWEEN 0 AND 7) IS NOT TRUE

UNION ALL
SELECT 'soma de horas acima de 24 h', count(*)
FROM alunos_analitico
WHERE (horas_estudo_dia + horas_redes_sociais + horas_netflix + horas_sono <= 24) IS NOT TRUE;
