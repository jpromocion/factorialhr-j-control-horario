import pytest

from factorialhr_j import config


@pytest.mark.parametrize(
    ("yaml_id", "expected_id"),
    [
        ('"900719925474099312345"', "900719925474099312345"),
        ("900719925474099312345", "900719925474099312345"),
    ],
)
def test_get_employee_id_preserves_quoted_and_legacy_numeric_yaml(
    tmp_path, monkeypatch, yaml_id, expected_id
):
    user_config = tmp_path / "config.yaml"
    user_config.write_text(f"id_empleado: {yaml_id}\n", encoding="utf-8")
    monkeypatch.setattr(config, "CONFIG_USER_PATH", user_config)
    monkeypatch.setattr(config, "CONFIG_BASE_PATH", tmp_path / "missing-base.yaml")

    assert config.get_employee_id() == expected_id
