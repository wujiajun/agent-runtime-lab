import os
from pathlib import Path

import pytest
from pydantic import ValidationError

import agent_runtime_lab.config as config
from agent_runtime_lab.config import Settings, load_settings

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove every ARL_ variable, so the developer's shell cannot leak in."""
    for name in list(os.environ):
        if name.startswith("ARL_"):
            monkeypatch.delenv(name)


@pytest.fixture
def required(monkeypatch: pytest.MonkeyPatch) -> None:
    """Set the settings that have no default."""
    monkeypatch.setenv("ARL_ORDER_SERVICE_URL", "http://orders.test")
    monkeypatch.setenv("ARL_LLM_API_KEY", "test-key-123")
    monkeypatch.setenv("ARL_LLM_MODEL", "claude-test-model")


@pytest.mark.usefixtures("required")
def test_settings_come_from_the_environment_with_defaults() -> None:
    settings = load_settings(env_file=None)
    assert settings.order_service_url == "http://orders.test"
    assert settings.environment == "dev"
    assert settings.order_service_timeout_seconds == 5.0
    assert settings.llm_model == "claude-test-model"


@pytest.mark.usefixtures("required")
def test_a_value_is_converted_from_text(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARL_ORDER_SERVICE_TIMEOUT_SECONDS", "2.5")
    assert load_settings(env_file=None).order_service_timeout_seconds == 2.5


@pytest.mark.usefixtures("required")
@pytest.mark.parametrize(
    ("name", "value", "error_type"),
    [
        ("ARL_ORDER_SERVICE_TIMEOUT_SECONDS", "0", "greater_than"),
        ("ARL_ENVIRONMENT", "staging", "literal_error"),
    ],
)
def test_an_invalid_value_stops_start_up(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str, error_type: str
) -> None:
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError) as exc_info:
        load_settings(env_file=None)
    assert [error["type"] for error in exc_info.value.errors()] == [error_type]


def test_a_missing_secret_stops_start_up(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARL_ORDER_SERVICE_URL", "http://orders.test")
    monkeypatch.setenv("ARL_LLM_MODEL", "claude-test-model")
    with pytest.raises(ValidationError) as exc_info:
        load_settings(env_file=None)
    errors = exc_info.value.errors()
    assert [(error["loc"], error["type"]) for error in errors] == [
        (("llm_api_key",), "missing")
    ]


@pytest.mark.usefixtures("required")
def test_the_secret_never_appears_in_output() -> None:
    settings = load_settings(env_file=None)
    assert "test-key-123" not in repr(settings)
    assert "test-key-123" not in str(settings)
    assert "test-key-123" not in settings.model_dump_json()
    assert settings.llm_api_key.get_secret_value() == "test-key-123"


def test_values_are_read_from_an_env_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "ARL_ORDER_SERVICE_URL=http://from-file.test\n"
        "ARL_LLM_API_KEY=file-key\n"
        "ARL_LLM_MODEL=claude-test-model\n"
        "ARL_ENVIRONMENT=test\n"
    )
    monkeypatch.setenv("ARL_ENVIRONMENT", "prod")
    settings = load_settings(env_file=env_file)
    assert settings.order_service_url == "http://from-file.test"
    assert settings.environment == "prod"


def test_the_example_file_lists_every_setting() -> None:
    lines = (PROJECT_ROOT / ".env.example").read_text().splitlines()
    names = {
        line.split("=", 1)[0] for line in lines if line and not line.startswith("#")
    }
    assert names == {f"ARL_{field.upper()}" for field in Settings.model_fields}


def test_importing_the_module_does_not_load_settings() -> None:
    assert not any(isinstance(value, Settings) for value in vars(config).values())
