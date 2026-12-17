import pytest


@pytest.mark.parametrize("imported_meeting", ["students-names.xlsx"], indirect=True)
def test_extra_name_column(imported_meeting, select_rows):
    meeting_id, _ = imported_meeting
    assert select_rows(
        f"SELECT studentid FROM studentexammatch WHERE examid = '{meeting_id}' ORDER BY studentid"
    ) == ["TEST1001", "TEST1002"]


@pytest.mark.parametrize("workbook", [
    "students-duplicate.xlsx",
    "students-blank.xlsx",
    "students-no-header.xlsx",
])
def test_invalid_workbook(page, workbook, select_rows, upload_workbook):
    query = "SELECT examid, studentid FROM studentexammatch"
    before = set(select_rows(query))
    with page.expect_response("**/createmeeting.php") as response:
        upload_workbook(workbook)
    added = set(select_rows(query)) - before
    imported_ids = [row.split("\t")[1] for row in added]
    assert not imported_ids, f"Invalid workbook imported {imported_ids}"
    assert response.value.status < 500
    assert "status.php" not in page.url
