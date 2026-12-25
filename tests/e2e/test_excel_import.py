import pytest


@pytest.mark.parametrize("imported_meeting", [
    "student-import-test.xlsx",
    "student-import-test.xls",
    "student-import-test.csv",
], indirect=True)
def test_import_students(imported_meeting, select_rows):
    meeting_id, meeting_date = imported_meeting

    assert select_rows(
        f"SELECT studentid FROM studentexammatch WHERE examid = '{meeting_id}' ORDER BY studentid"
    ) == ["TEST1001", "TEST1002"]
    assert select_rows(
        f"SELECT timeslot FROM meetingtimeslots WHERE examid = '{meeting_id}' ORDER BY timeslot"
    ) == [
        f"{meeting_date}_10:00-10:20",
        f"{meeting_date}_10:20-10:40",
        f"{meeting_date}_10:40-11:00",
    ]
