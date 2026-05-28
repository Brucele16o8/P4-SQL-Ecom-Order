from ecom_order_bench.config import Settings


def test_settings_has_password_safe_connection_params(monkeypatch):
    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "5434")
    monkeypatch.setenv("DB_NAME", "demo")
    monkeypatch.setenv("DB_USER", "postgres")
    monkeypatch.setenv("DB_PASSWORD", "P@ss:w0rd/2024?")
    monkeypatch.setenv("DB_SSLMODE", "require")

    settings = Settings.from_env()
    conninfo = settings.get_conninfo_dict()
    safe_conninfo = settings.get_safe_conninfo()

    assert conninfo["host"] == "localhost"
    assert conninfo["port"] == 5434
    assert conninfo["dbname"] == "demo"
    assert conninfo["user"] == "postgres"
    assert conninfo["password"] == "P@ss:w0rd/2024?"
    assert conninfo["sslmode"] == "require"
    assert safe_conninfo["password"] == "***"
    assert "P@ss:w0rd/2024?" not in str(safe_conninfo)


def test_settings_template_values_include_order_dates(monkeypatch):
    monkeypatch.setenv("ORDER_START_DATE", "2025-08-01")
    monkeypatch.setenv("ORDER_END_DATE", "2025-11-01")

    values = Settings.from_env().template_values()

    assert values["ORDER_START_DATE"] == "2025-08-01"
    assert values["ORDER_END_DATE"] == "2025-11-01"
