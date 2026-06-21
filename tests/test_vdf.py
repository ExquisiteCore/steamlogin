from steamlogin.vdf import parse_vdf, write_vdf


def test_parse_loginusers_vdf_preserves_account_fields():
    text = '''
    "users"
    {
        "76561198000000001"
        {
            "AccountName" "alice"
            "PersonaName" "Alice"
            "MostRecent" "1"
            "AllowAutoLogin" "1"
        }
    }
    '''

    data = parse_vdf(text)

    user = data["users"]["76561198000000001"]
    assert user["AccountName"] == "alice"
    assert user["PersonaName"] == "Alice"
    assert user["MostRecent"] == "1"
    assert user["AllowAutoLogin"] == "1"


def test_write_vdf_round_trips_nested_values():
    data = {
        "users": {
            "76561198000000001": {
                "AccountName": "alice",
                "PersonaName": "Alice",
                "MostRecent": "0",
            }
        }
    }

    parsed = parse_vdf(write_vdf(data))

    assert parsed == data

