import subprocess
import sys
from pathlib import Path

import rodar_tudo


def test_modo_rapido_nao_inicia_subprocessos(monkeypatch):
    def impedir_execucao(*args, **kwargs):
        raise AssertionError("O modo rápido não deve iniciar pytest nem nbconvert.")

    monkeypatch.setattr(sys, "argv", ["rodar_tudo.py", "--rapido"])
    monkeypatch.setattr(subprocess, "run", impedir_execucao)
    assert rodar_tudo.main() == 0


def test_roda_de_outra_pasta(tmp_path, monkeypatch):
    # Evita uma suíte recursiva se o script deixar de respeitar --rapido.
    monkeypatch.setenv("PYTEST_ADDOPTS", "--collect-only")
    raiz = Path(__file__).resolve().parents[1]
    r = subprocess.run([sys.executable, str(raiz / "rodar_tudo.py"), "--rapido"],
                       cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0
    assert "Alunos carregados: 1000" in r.stdout and "13 de 13 OK" in r.stdout
