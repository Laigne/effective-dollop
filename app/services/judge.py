import subprocess
import tempfile
from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import Submission, SubmissionResult, Testcase


def _run_python(code: str, stdin: str, timeout_ms: int) -> tuple[str, str | None]:
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "main.py"
        file_path.write_text(code, encoding="utf-8")
        try:
            proc = subprocess.run(
                ["python", str(file_path)],
                input=stdin,
                text=True,
                capture_output=True,
                timeout=timeout_ms / 1000,
                check=False,
            )
            if proc.returncode != 0:
                return "RUNTIME_ERROR", proc.stderr.strip()
            return proc.stdout.rstrip("\n"), None
        except subprocess.TimeoutExpired:
            return "TIME_LIMIT_EXCEEDED", None


def judge_submission(db: Session, submission_id: int) -> None:
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if submission is None:
        return

    submission.status = "RUNNING"
    db.commit()

    if submission.language.lower() != "python":
        submission.status = "COMPILE_ERROR"
        submission.score = 0
        db.commit()
        return

    testcases = db.query(Testcase).filter(Testcase.problem_id == submission.problem_id).all()
    passed = 0

    for testcase in testcases:
        actual, err = _run_python(submission.code, testcase.input_data, submission.problem.time_limit_ms)
        if actual == "TIME_LIMIT_EXCEEDED":
            status = "TIME_LIMIT_EXCEEDED"
        elif err is not None:
            status = "RUNTIME_ERROR"
        elif actual.strip() == testcase.output_data.strip():
            status = "ACCEPTED"
            passed += 1
        else:
            status = "WRONG_ANSWER"

        db.add(
            SubmissionResult(
                submission_id=submission.id,
                testcase_id=testcase.id,
                status=status,
                actual_output=actual if err is None else err,
            )
        )
        db.commit()

    total = len(testcases)
    submission.score = int((passed / total) * 100) if total else 0
    submission.status = "ACCEPTED" if passed == total else "WRONG_ANSWER"
    db.commit()
