from ecom_order_bench.config import Settings


def test_settings_has_connection_string(monkeypatch):
    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "5434")
    monkeypatch.setenv("DB_NAME", "demo")
    monkeypatch.setenv("DB_USER", "postgres")
    monkeypatch.setenv("DB_PASSWORD", "postgres")
    monkeypatch.setenv("DB_SSLMODE", "require")

    settings = Settings.from_env()

    assert "host=localhost" in settings.conninfo
    assert "port=5434" in settings.conninfo
    assert "dbname=demo" in settings.conninfo
    assert "sslmode=require" in settings.conninfo
