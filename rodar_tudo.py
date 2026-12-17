"""Valida os dados, roda a suíte de testes e atualiza o notebook."""

import argparse
import re
import subprocess
import sys

from src.dados import RAIZ, conectar, rodar_testes_qualidade

NOTEBOOK = "notebooks/analise.ipynb"


def executar_testes() -> int:
    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--color=no"],
        cwd=RAIZ, stdout=subprocess.PIPE, text=True,
    )
    print(resultado.stdout, end="", flush=True)
    resultado.check_returncode()
    contagens = re.findall(r"\b(\d+) passed\b", resultado.stdout)
    if not contagens:
        raise RuntimeError("Não foi possível obter a contagem de testes do pytest.")
    return int(contagens[-1])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rapido", action="store_true", help="Valida apenas os dados.")
    args = parser.parse_args()

    etapa = "carregamento dos alunos"
    try:
        with conectar() as con:
            alunos = con.execute("SELECT count(*) FROM alunos_analitico").fetchone()[0]
            etapa = "testes de qualidade dos dados"
            qualidade = rodar_testes_qualidade(con)
            falhas = qualidade.loc[qualidade["falhas"] != 0]
            if not falhas.empty:
                raise RuntimeError(falhas.to_string(index=False))

        if not args.rapido:
            etapa = "testes automáticos"
            aprovados = executar_testes()
            etapa = "execução do notebook"
            subprocess.run(
                [sys.executable, "-m", "nbconvert", "--to", "notebook",
                 "--execute", "--inplace", "--ExecutePreprocessor.kernel_name=python3",
                 NOTEBOOK],
                cwd=RAIZ, check=True,
            )
    except Exception as erro:
        print(f"Falha na etapa de {etapa}: {erro}", file=sys.stderr)
        return 1

    total = len(qualidade)
    print("=== Resumo ===")
    print(f"Alunos carregados: {alunos}")
    print(f"Testes de qualidade dos dados: {total} de {total} OK")
    if args.rapido:
        print("Modo rápido: testes automáticos e notebook não executados.")
    else:
        print(f"Testes automáticos: {aprovados} passed")
        print(f"Notebook executado: {NOTEBOOK}")
        print("Para abrir o app: python -m streamlit run app/app.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
