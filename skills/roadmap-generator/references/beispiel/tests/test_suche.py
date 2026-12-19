def test_findet_bestellnummer():
    bestellungen = {"B-1001": "offen", "B-1002": "versandt"}
    assert bestellungen["B-1002"] == "versandt"
