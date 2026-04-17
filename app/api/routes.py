from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import models
from app.db.session import get_db
from app.schemas import ProblemCreate, ProblemOut, SubmissionCreate, SubmissionOut
from app.services.queue import JudgeQueue

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/problems", response_model=ProblemOut)
def create_problem(problem: ProblemCreate, db: Session = Depends(get_db)):
    row = models.Problem(
        title=problem.title,
        description=problem.description,
        time_limit_ms=problem.time_limit_ms,
    )
    db.add(row)
    db.flush()
    for tc in problem.testcases:
        db.add(models.Testcase(problem_id=row.id, input_data=tc.input_data, output_data=tc.output_data))
    db.commit()
    db.refresh(row)
    return row


@router.get("/problems", response_model=list[ProblemOut])
def list_problems(db: Session = Depends(get_db)):
    return db.query(models.Problem).all()


@router.post("/submissions", response_model=SubmissionOut)
async def create_submission(
    payload: SubmissionCreate,
    queue: JudgeQueue,
    db: Session = Depends(get_db),
):
    problem = db.query(models.Problem).filter(models.Problem.id == payload.problem_id).first()
    if problem is None:
        raise HTTPException(status_code=404, detail="problem not found")

    submission = models.Submission(
        problem_id=payload.problem_id,
        language=payload.language,
        code=payload.code,
        status="PENDING",
        score=0,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    await queue.enqueue(submission.id)
    return submission


@router.get("/submissions/{submission_id}", response_model=SubmissionOut)
def get_submission(submission_id: int, db: Session = Depends(get_db)):
    submission = db.query(models.Submission).filter(models.Submission.id == submission_id).first()
    if submission is None:
        raise HTTPException(status_code=404, detail="submission not found")
    return submission
