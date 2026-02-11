# recuiter.py model file
from sqlalchemy import Column, Integer, String, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)

    resumes = relationship("Resume", back_populates="job")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String, nullable=False)
    overall_score = Column(Float, nullable=False)
    scoring_breakdown = Column(JSON)
    extracted_contact_info = Column(JSON)
    red_flags = Column(JSON)
    ai_summary = Column(String)
    job_id = Column(Integer, ForeignKey("job_descriptions.id"))

    job = relationship("JobDescription", back_populates="resumes")
