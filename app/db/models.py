from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    time_limit_ms = Column(Integer, default=1000)

    testcases = relationship("Testcase", back_populates="problem", cascade="all,delete")


class Testcase(Base):
    __tablename__ = "testcases"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False)
    input_data = Column(Text, nullable=False)
    output_data = Column(Text, nullable=False)

    problem = relationship("Problem", back_populates="testcases")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False)
    language = Column(String(20), nullable=False)
    code = Column(Text, nullable=False)
    status = Column(String(30), nullable=False, default="PENDING")
    score = Column(Integer, default=0)

    problem = relationship("Problem")
    results = relationship("SubmissionResult", back_populates="submission", cascade="all,delete")


class SubmissionResult(Base):
    __tablename__ = "submission_results"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    testcase_id = Column(Integer, ForeignKey("testcases.id"), nullable=False)
    status = Column(String(30), nullable=False)
    actual_output = Column(Text, nullable=True)

    submission = relationship("Submission", back_populates="results")
