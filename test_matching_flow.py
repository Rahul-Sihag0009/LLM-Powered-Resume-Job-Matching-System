import pytest
from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


@pytest.mark.skip(reason="Integration-style test; requires heavy NLP/embedding stack.")
def test_end_to_end_matching_flow():
    # 1) Upload a resume
    resume_resp = client.post(
        "/upload_resume",
        files={"file": ("resume.txt", b"Experienced Python and ML engineer", "text/plain")},
        data={"candidate_name": "Test Candidate", "years_experience": "5"},
    )
    assert resume_resp.status_code == 200
    resume_id = resume_resp.json()["resume_id"]

    # 2) Upload a job
    job_payload = {
        "title": "Machine Learning Engineer",
        "description": "Looking for strong Python and machine learning skills",
        "company": "TestCorp",
        "required_years_experience": 3,
    }
    job_resp = client.post("/upload_job", json=job_payload)
    assert job_resp.status_code == 200
    job_id = job_resp.json()["job_id"]

    # 3) Match
    match_resp = client.get(f"/match/{job_id}")
    assert match_resp.status_code == 200
    matches = match_resp.json()["matches"]
    assert any(m["resume_id"] == resume_id for m in matches)


