from typing import Optional, Literal
from pydantic import BaseModel, Field, model_validator
from datetime import datetime

# ==========================================
# COMPANY MODELS
# ==========================================
class CompanyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="The name of the company")
    linkedin_company_id: Optional[str] = Field(None, description="LinkedIn's unique ID for the company")
    industry: Optional[str] = Field(None, max_length=100)
    company_url: Optional[str] = Field(None, description="The company's website or LinkedIn URL")

class CompanyResponse(CompanyCreate):
    id: int
    created_at: datetime


# ==========================================
# JOB MODELS
# ==========================================
class JobCreate(BaseModel):
    linkedin_job_id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    job_url: str = Field(...)
    
    # Optional fields mapping to your DB
    company_id: Optional[int] = Field(None, gt=0, description="Foreign key to the companies table")
    
    # Location
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    is_remote: Optional[int] = Field(0, ge=0, le=1, description="0 for False, 1 for True")
    
    # Strict categorical fields using Literal
    job_type: Optional[Literal['full_time', 'part_time', 'contract', 'internship', 'temporary', 'volunteer', 'other']] = None
    job_level: Optional[Literal['internship', 'entry_level', 'associate', 'mid_senior_level', 'director', 'executive']] = None
    
    # Compensation
    min_salary: Optional[float] = Field(None, ge=0)
    max_salary: Optional[float] = Field(None, ge=0)
    currency: Optional[str] = Field("USD", min_length=3, max_length=3, description="3-letter currency code")
    interval: Optional[Literal['hourly', 'daily', 'weekly', 'monthly', 'yearly']] = "yearly"
    
    # Text Data
    description: Optional[str] = None
    extracted_emails: Optional[str] = Field(None, description="Comma-separated emails found in description")
    
    # Time Tracking
    date_posted: Optional[datetime] = None

    @model_validator(mode='after')
    def check_salary_range(self):
        if self.min_salary is not None and self.max_salary is not None:
            if self.max_salary < self.min_salary:
                raise ValueError('max_salary cannot be less than min_salary')
        return self

class JobResponse(JobCreate):
    id: int
    date_scraped: datetime


# ==========================================
# APPLICATION MODELS
# ==========================================
class ApplicationCreate(BaseModel):
    job_id: int = Field(..., gt=0)
    
    # Strict bot lifecycle statuses
    status: Literal['queued', 'applying', 'success', 'failed', 'skipped'] = 'queued'
    
    # Metadata
    resume_version_used: Optional[str] = None
    generated_cover_letter: Optional[str] = None
    error_log: Optional[str] = None

class ApplicationResponse(ApplicationCreate):
    id: int
    applied_at: Optional[datetime] = None

class SuccessResponse(BaseModel):
    message: str
    id: int
