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
WHERE nota_prova NOT BETWEEN 0 AND 100

UNION ALL
SELECT 'frequência fora de 0 a 100', count(*)
FROM alunos_analitico
WHERE frequencia_pct NOT BETWEEN 0 AND 100

UNION ALL
SELECT 'horas negativas', count(*)
FROM alunos_analitico
WHERE horas_estudo_dia < 0 OR horas_redes_sociais < 0
   OR horas_netflix < 0 OR horas_sono < 0

UNION ALL
SELECT 'saúde mental fora de 1 a 10', count(*)
FROM alunos_analitico
WHERE saude_mental_nota NOT BETWEEN 1 AND 10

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
) AS contagens;
