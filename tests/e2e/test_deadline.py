import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("already_open", [False, True], ids=["late-login", "late-submit"])
def test_deadline(page, new_context, imported_meeting, student_password, close_meeting, select_rows, already_open):
    meeting_id, date = imported_meeting
    student = new_context().new_page()
    student.goto("studentinput.html")
    student.locator("#code").fill(meeting_id)
    student.locator("#studentid").fill("TEST1001")
    student.locator("#stupassword").fill(student_password("TEST1001"))
    submit = student.get_by_role("button", name="Submit")

    if already_open:
        submit.click()
        student.locator("#date1").select_option(index=1)
        student.locator("#choose1").select_option(label=f"{date}_10:00-10:20")
        student.locator("#choose2").select_option(label=f"{date}_10:20-10:40")
        close_meeting()
        with student.expect_response("**/chooseform.php") as response:
            student.get_by_role("button", name="Next").click()
        assert response.value.headers.get("location") == f"result.php?examid={meeting_id}"
    else:
        close_meeting()
        messages = []

        def dismiss(dialog):
            messages.append(dialog.message)
            dialog.dismiss()

        student.once("dialog", dismiss)
        submit.click()
        student.wait_for_url("**/studentview.html")
        assert messages == ["you have passed the deadline"]

    assert select_rows(f"SELECT studentid FROM preference WHERE examid = '{meeting_id}'") == []
    page.reload()
    count = page.locator('h5:has-text("Student who have made a choice") + h1')
    expect(count).to_have_text("0/2")
