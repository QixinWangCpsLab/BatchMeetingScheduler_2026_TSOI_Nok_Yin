from playwright.sync_api import expect


def test_allocation(page, new_context, submitted_meeting, close_meeting, student_password, select_rows):
    meeting_id, first, second = submitted_meeting
    close_meeting()
    teacher_password, = select_rows(f"SELECT password FROM exam WHERE examid = '{meeting_id}'")

    # Opening the teacher results after the deadline triggers allocation.
    page.goto("checkallresult.html")
    page.locator("#code").fill(meeting_id)
    page.locator("#Tpassword").fill(teacher_password)
    page.locator("#submit").click()
    expect(page.get_by_role("heading", name="Time slot allocation results")).to_be_visible()

    for student_id, slot in [("TEST1001", first), ("TEST1002", second)]:
        teacher_row = page.locator("tbody tr").filter(has_text=student_id)
        expect(teacher_row.locator("td")).to_have_text([slot, student_id])

        student = new_context().new_page()
        student.goto("checkstudentresult.html")
        student.locator("#code").fill(meeting_id)
        student.locator("#studentid").fill(student_id)
        student.locator("#stupassword").fill(student_password(student_id))
        student.locator("#submit").click()
        expect(student.locator("tbody td")).to_have_text([slot, student_id])
