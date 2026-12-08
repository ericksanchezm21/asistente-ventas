import importlib
import os
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError


@pytest.fixture
def config_module(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-secret")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://test-user:test-password@localhost/test-db",
    )
    return importlib.import_module("asistente_ventas.config")


@pytest.mark.parametrize("missing_variable", ["GROQ_API_KEY", "DATABASE_URL"])
def test_settings_falla_si_falta_una_variable_requerida(
    config_module,
    monkeypatch: pytest.MonkeyPatch,
    missing_variable: str,
):
    monkeypatch.delenv(missing_variable)

    with pytest.raises(ValidationError) as error:
        config_module.Settings(_env_file=None)

    assert missing_variable.lower() in str(error.value)


def test_settings_lee_las_variables_del_entorno(
    config_module,
):
    settings = config_module.Settings(_env_file=None)

    assert settings.groq_api_key.get_secret_value() == "test-groq-secret"
    assert (
        settings.database_url.get_secret_value()
        == "postgresql://test-user:test-password@localhost/test-db"
    )


def test_repr_no_expone_las_claves_secretas(config_module):
    settings = config_module.Settings(_env_file=None)

    assert "test-groq-secret" not in repr(settings)
    assert "test-password" not in repr(settings)


def test_import_falla_al_arrancar_si_falta_configuracion(
    tmp_path: Path,
):
    project_root = Path(__file__).resolve().parents[1]
    environment = os.environ.copy()
    environment.pop("GROQ_API_KEY", None)
    environment.pop("DATABASE_URL", None)
    environment["PYTHONPATH"] = str(project_root)

    result = subprocess.run(
        [sys.executable, "-c", "import asistente_ventas.config"],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "groq_api_key" in result.stderr
    assert "database_url" in result.stderr
