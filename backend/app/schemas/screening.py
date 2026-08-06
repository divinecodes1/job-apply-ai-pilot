from pydantic import BaseModel


class ScreeningAnswerRequest(BaseModel):
    application_id: int
    questions: list[str]


class ScreeningAnswer(BaseModel):
    question: str
    answer: str
    source: str
    requires_review: bool = True


class ScreeningAnswerResponse(BaseModel):
    application_id: int
    answers: list[ScreeningAnswer]
