import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_development_defaults_are_safe_for_local_use():
    settings = Settings(_env_file=None)
    assert "localhost" in settings.allowed_hosts
    assert settings.query_timeout_seconds == 15


def test_enabled_production_access_control_requires_credentials():
    with pytest.raises(ValidationError, match="BASIC_AUTH"):
        Settings(
            _env_file=None,
            app_env="production",
            neo4j_uri="bolt+s://example.databases.cognodb.cloud",
            neo4j_password="secret",
            cors_origins="https://supply.example",
            allowed_hosts="supply.example",
            basic_auth_enabled=True,
        )


def test_production_demo_is_public_by_default():
    settings = Settings(
        _env_file=None,
        app_env="production",
        neo4j_uri="bolt+s://example.databases.cognodb.cloud",
        neo4j_password="secret",
        cors_origins="https://supply.example",
        allowed_hosts="supply.example",
    )
    assert settings.basic_auth_enabled is False


def test_production_rejects_unencrypted_database_uri():
    with pytest.raises(ValidationError, match="bolt.s"):
        Settings(
            _env_file=None,
            app_env="production",
            neo4j_uri="bolt://database:7687",
            neo4j_password="secret",
            basic_auth_username="reviewer",
            basic_auth_password="long-secret",
            cors_origins="https://supply.example",
            allowed_hosts="supply.example",
        )
