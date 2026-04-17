import asyncio

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_healthcheck():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_submission_accept_flow():
    problem_resp = client.post(
        "/problems",
        json={
            "title": "A+B",
            "description": "두 수 합",
            "time_limit_ms": 1000,
            "testcases": [
                {"input_data": "1 2\n", "output_data": "3"},
                {"input_data": "3 5\n", "output_data": "8"},
            ],
        },
    )
    assert problem_resp.status_code == 200

    submit_resp = client.post(
        "/submissions",
        json={
            "problem_id": problem_resp.json()["id"],
            "language": "python",
            "code": "a,b=map(int,input().split());print(a+b)",
        },
    )
    assert submit_resp.status_code == 200
    submission_id = submit_resp.json()["id"]

    async def poll():
        for _ in range(20):
            response = client.get(f"/submissions/{submission_id}")
            body = response.json()
            if body["status"] in ("ACCEPTED", "WRONG_ANSWER", "RUNTIME_ERROR", "TIME_LIMIT_EXCEEDED"):
                return body
            await asyncio.sleep(0.1)
        return body

    result = asyncio.run(poll())
    assert result["status"] == "ACCEPTED"
    assert result["score"] == 100
