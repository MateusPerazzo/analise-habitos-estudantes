import pytest

from src.dados import carregar_alunos, conectar


@pytest.fixture
def alunos(con_real):
    return carregar_alunos(con_real)


@pytest.fixture
def con_ficticio(tmp_path):
    caminho = tmp_path / "amostra d'alunos.csv"
    caminho.write_text(
        """student_id,age,gender,study_hours_per_day,social_media_hours,netflix_hours,part_time_job,attendance_percentage,sleep_hours,diet_quality,exercise_frequency,parental_education_level,internet_quality,mental_health_rating,extracurricular_participation,exam_score
F01,18,Female,0,4,2,Yes,75,4,Poor,0,None,Poor,3,No,35
F02,19,Male,1,2,1,No,85,5,Fair,1,High School,Average,4,Yes,55
F03,20,Other,2,1,1,No,90,6,Good,2,Bachelor,Good,7,No,65
F04,21,Female,3,3,1,Yes,95,7,Fair,3,Master,Average,8,Yes,75
F05,22,Male,5,1,0,No,98,8,Good,4,High School,Good,9,No,85
F06,23,Female,6,0,1,No,100,9,Good,5,Bachelor,Good,10,Yes,100
""",
        encoding="utf-8",
    )
    with conectar(caminho) as conexao:
        yield conexao


@pytest.fixture(scope="session")
def con_real():
    with conectar() as conexao:
        yield conexao
