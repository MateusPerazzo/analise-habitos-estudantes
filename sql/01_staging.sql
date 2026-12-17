-- Mantém o identificador como texto e converte as medidas sem arredondar.
-- Os CASE sem ELSE deixam valores desconhecidos nulos para a verificação de qualidade.
CREATE OR REPLACE TABLE stg_alunos AS
SELECT
    CAST(student_id AS VARCHAR) AS id_aluno,
    CAST(age AS INTEGER) AS idade,
    CASE gender
        WHEN 'Female' THEN 'Feminino'
        WHEN 'Male' THEN 'Masculino'
        WHEN 'Other' THEN 'Outro'
    END AS genero,
    CAST(study_hours_per_day AS DOUBLE) AS horas_estudo_dia,
    CAST(social_media_hours AS DOUBLE) AS horas_redes_sociais,
    CAST(netflix_hours AS DOUBLE) AS horas_netflix,
    -- Somente respostas Yes e No correspondem a valores booleanos.
    CASE part_time_job
        WHEN 'Yes' THEN TRUE
        WHEN 'No' THEN FALSE
    END AS trabalha_meio_periodo,
    CAST(attendance_percentage AS DOUBLE) AS frequencia_pct,
    CAST(sleep_hours AS DOUBLE) AS horas_sono,
    -- Os dois ENUM ordenam a qualidade da pior para a melhor.
    CAST(CASE diet_quality
        WHEN 'Poor' THEN 'Ruim'
        WHEN 'Fair' THEN 'Regular'
        WHEN 'Good' THEN 'Boa'
    END AS ENUM('Ruim', 'Regular', 'Boa')) AS qualidade_dieta,
    CAST(exercise_frequency AS INTEGER) AS frequencia_exercicio,
    -- A palavra None no CSV representa uma categoria própria.
    CASE parental_education_level
        WHEN 'High School' THEN 'Ensino médio'
        WHEN 'Bachelor' THEN 'Graduação'
        WHEN 'Master' THEN 'Mestrado'
        WHEN 'None' THEN 'Não informado'
    END AS escolaridade_pais,
    CAST(CASE internet_quality
        WHEN 'Poor' THEN 'Ruim'
        WHEN 'Average' THEN 'Média'
        WHEN 'Good' THEN 'Boa'
    END AS ENUM('Ruim', 'Média', 'Boa')) AS qualidade_internet,
    CAST(mental_health_rating AS INTEGER) AS saude_mental_nota,
    CASE extracurricular_participation
        WHEN 'Yes' THEN TRUE
        WHEN 'No' THEN FALSE
    END AS participa_extracurricular,
    CAST(exam_score AS DOUBLE) AS nota_prova
FROM raw_alunos;
