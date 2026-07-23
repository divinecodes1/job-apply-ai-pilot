from pydantic import BaseModel, ConfigDict


class CandidateBase(BaseModel):
    full_name: str
    headline: str | None = None

    education: list = []
    experience: list = []
    skills: list = []
    projects: list = []
    certifications: list = []
    languages: list = []

    work_authorization: dict = {}

    weekly_availability_hours: int | None = None
    preferred_start_date: str | None = None
    preferred_locations: list = []
    remote_preference: str | None = None
    relocation_willingness: bool = False
    target_job_categories: list = []
    salary_expectation: str | None = None

    portfolio_url: str | None = None
    github_url: str | None = None
    linkedin_url: str | None = None


class CandidateCreate(CandidateBase):
    pass


class CandidateUpdate(BaseModel):
    full_name: str | None = None
    headline: str | None = None
    education: list | None = None
    experience: list | None = None
    skills: list | None = None
    projects: list | None = None
    certifications: list | None = None
    languages: list | None = None
    work_authorization: dict | None = None
    weekly_availability_hours: int | None = None
    preferred_start_date: str | None = None
    preferred_locations: list | None = None
    remote_preference: str | None = None
    relocation_willingness: bool | None = None
    target_job_categories: list | None = None
    salary_expectation: str | None = None
    portfolio_url: str | None = None
    github_url: str | None = None
    linkedin_url: str | None = None


class CandidateRead(CandidateBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    approved_answers: dict = {}
