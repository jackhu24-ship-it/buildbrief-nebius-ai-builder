from src.nebius_client import DEFAULT_BASE_URL, DEFAULT_MODEL


def test_defaults():
    assert DEFAULT_BASE_URL.startswith('https://')
    assert 'tokenfactory' in DEFAULT_BASE_URL
    assert len(DEFAULT_MODEL) > 0
