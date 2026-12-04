from pipeline.feedback import build_payload


def test_payload_adds_interpretation():
    analysis = {
        "meta": {"club": "iron", "view": "dtl", "handedness": "right"},
        "events": {"top": 10, "impact": 20, "address": None},
        "results": [
            {"criterion_id": "early_extension", "status": "fault", "value": 12.0, "unit": "deg",
             "target": "-3 – 5", "confidence": 0.9, "reason": None, "details": {"deviation": "too_high"}},
            {"criterion_id": "tempo", "status": "not_evaluated", "value": None, "unit": None, "target": None,
             "confidence": 0, "reason": "pas de timing", "details": {}},
        ],
    }
    p = build_payload(analysis)
    assert p["club"] == "fer" and p["phases_detectees"] == ["top", "impact"]
    assert "relève" in p["resultats"][0]["interpretation"]
    assert p["resultats"][1] == {"critere": "Tempo", "id": "tempo", "statut": "not_evaluated", "raison": "pas de timing"}
