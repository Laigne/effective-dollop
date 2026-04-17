from pydantic import BaseModel


class TestcaseCreate(BaseModel):
    input_data: str
    output_data: str


class ProblemCreate(BaseModel):
    title: str
    description: str
    time_limit_ms: int = 1000
    testcases: list[TestcaseCreate]


class ProblemOut(BaseModel):
    id: int
    title: str
    description: str
    time_limit_ms: int

    class Config:
        from_attributes = True


class SubmissionCreate(BaseModel):
    problem_id: int
    language: str
    code: str


class SubmissionOut(BaseModel):
    id: int
    problem_id: int
    language: str
    status: str
    score: int

    class Config:
        from_attributes = True
