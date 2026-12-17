# Dicionário de dados

> **Aprovado pelo Mateus em 16/12/2026.** Os nomes em português são aplicados na camada de staging (`sql/01_staging.sql`); o CSV original não muda.

| Coluna original (CSV) | Nome no projeto | Tipo | Valores na base | Tratamento previsto |
|---|---|---|---|---|
| `student_id` | `id_aluno` | texto | S1000 a S1999, sem repetição | chave; teste de unicidade |
| `age` | `idade` | inteiro | 17 a 24 | — |
| `gender` | `genero` | texto | Female, Male, Other | traduzir para Feminino, Masculino, Outro |
| `study_hours_per_day` | `horas_estudo_dia` | decimal | 0 a 8,3 | — |
| `social_media_hours` | `horas_redes_sociais` | decimal | 0 a 7,2 | — |
| `netflix_hours` | `horas_netflix` | decimal | 0 a 5,4 | — |
| `part_time_job` | `trabalha_meio_periodo` | booleano | Yes, No | Yes/No → verdadeiro/falso |
| `attendance_percentage` | `frequencia_pct` | decimal | 56 a 100 | teste 0–100 |
| `sleep_hours` | `horas_sono` | decimal | 3,2 a 10 | — |
| `diet_quality` | `qualidade_dieta` | texto ordenado | Poor, Fair, Good | Ruim, Regular, Boa (com ordem) |
| `exercise_frequency` | `frequencia_exercicio` | inteiro | 0 a 6 | unidade não informada no enunciado (provavelmente vezes por semana); citar como suposição |
| `parental_education_level` | `escolaridade_pais` | texto | High School, Bachelor, Master, None | Ensino médio, Graduação, Mestrado, **Não informado** (os 91 "None" viram categoria própria) |
| `internet_quality` | `qualidade_internet` | texto ordenado | Poor, Average, Good | Ruim, Média, Boa (com ordem) |
| `mental_health_rating` | `saude_mental_nota` | inteiro | 1 a 10 | teste 1–10 |
| `extracurricular_participation` | `participa_extracurricular` | booleano | Yes, No | Yes/No → verdadeiro/falso |
| `exam_score` | `nota_prova` | decimal | 18,4 a 100 | teste 0–100; 48 alunos no teto de 100 |

Na escolaridade dos pais, `None` pode significar "nenhuma escolaridade" ou "não informado". Mantivemos os 91 casos como categoria separada para não presumir nenhum dos dois sentidos. "Não informado" é apenas o rótulo da categoria. A variável fica fora da seleção para tutoria e da estimativa de nota.

## Variáveis derivadas (camada analítica)

| Nome | Regra |
|---|---|
| `horas_entretenimento` | `horas_redes_sociais + horas_netflix` |
| `faixa_estudo` | < 1 h, 1–2 h, 2–3 h, 3–4 h, 4–5 h, 5–6 h, 6 h ou mais |
| `faixa_saude_mental` | 1–3 (baixa), 4–7 (média), 8–10 (alta) |
| `faixa_entretenimento` | < 3 h, 3–6 h, 6 h ou mais |
| `faixa_sono` | menos de 5 h, de 5 a menos de 6 h, de 6 a menos de 7 h, de 7 a menos de 8 h, 8 h ou mais |
| `faixa_nota` | abaixo de 40, blocos de 10 pontos entre 40 e 90 e uma última faixa de 90 a 100, inclusive |

Nada derivado da nota entra no modelo de estimativa da aba "estimar nota".
