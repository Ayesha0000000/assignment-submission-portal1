import pytest

from app import create_app

VALID = {
    "student_name": "Ayesha",
    "registration_no": "FA23-BSE-032",
    "assignment_title": "Jenkins Pipeline Automation",
    "submission_url": "https://github.com/Ayesha0000000/assignment-submission-portal",
}


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "submissions.json"))
    app.config["TESTING"] = True
    return app.test_client(), app.config["STORE"]


def test_valid_submission_is_saved(client):
    """Complete details and valid URL -> saved successfully."""
    c, store = client
    resp = c.post("/", data=VALID, follow_redirects=True)
    assert resp.status_code == 200
    assert b"Submission saved successfully" in resp.data
    assert len(store.all()) == 1


def test_missing_registration_number_is_rejected(client):
    """Missing registration number -> rejected."""
    c, store = client
    data = dict(VALID, registration_no="")
    resp = c.post("/", data=data)
    assert resp.status_code == 400
    assert b"Registration number is required" in resp.data
    assert store.all() == []


def test_invalid_url_is_rejected_and_not_saved(client):
    """Invalid submission URL -> rejected and not saved."""
    c, store = client
    data = dict(VALID, submission_url="not-a-valid-url")
    resp = c.post("/", data=data)
    assert resp.status_code == 400
    assert b"valid http" in resp.data
    assert store.all() == []


def test_saved_submissions_are_displayed(client):
    c, _ = client
    c.post("/", data=VALID)
    resp = c.get("/")
    assert b"FA23-BSE-032" in resp.data and b"Jenkins Pipeline Automation" in resp.data
