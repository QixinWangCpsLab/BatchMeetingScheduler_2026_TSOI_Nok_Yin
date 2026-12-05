from playwright.sync_api import Page, expect


def test_homepage_shows_teacher_and_student_options(page: Page):
    response = page.goto("index.html")

    assert response is not None and response.status == 200
    expect(page.get_by_role("heading", name="PolyU reservation system")).to_be_visible()
    expect(page.get_by_role("button", name="I am teacher")).to_be_visible()
    expect(page.get_by_role("button", name="I am student")).to_be_visible()
