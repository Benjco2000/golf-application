from pipeline.ingest import CLUB_ALIASES, VIEW_ALIASES, _match
from pipeline.metrics import Measure
from pipeline.rules import evaluate
from pipeline.schemas import ClubType, Status, View


def test_status_bands():
    ok = evaluate("tempo", Measure(3.0, 0.9), View.FACE_ON, ClubType.IRON)
    warn = evaluate("tempo", Measure(3.6, 0.9), View.FACE_ON, ClubType.IRON)
    fault = evaluate("tempo", Measure(5.0, 0.9), View.FACE_ON, ClubType.IRON)
    assert (ok.status, warn.status, fault.status) == (Status.OK, Status.WARNING, Status.FAULT)
    assert warn.details["deviation"] == "too_high"


def test_not_evaluated_cases():
    assert evaluate("early_extension", Measure(2, 0.9), View.FACE_ON, ClubType.IRON).status == Status.NOT_EVALUATED
    assert evaluate("tempo", Measure(3.0, 0.2), View.DTL, ClubType.IRON).status == Status.NOT_EVALUATED
    assert evaluate("tempo", Measure(reason="x"), View.DTL, ClubType.IRON).reason == "x"


def test_folder_aliases():
    assert _match("Down the line", VIEW_ALIASES) == View.DTL
    assert _match("face on", VIEW_ALIASES) == View.FACE_ON
    assert _match("Fers", CLUB_ALIASES) == ClubType.IRON
