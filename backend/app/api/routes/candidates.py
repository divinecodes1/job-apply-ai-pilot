from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate, get_current_user
from app.core.database import get_db
from app.models.candidate import Candidate
from app.models.user import User
from app.schemas.candidate import CandidateCreate, CandidateRead, CandidateUpdate

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


@router.post("/me", response_model=CandidateRead, status_code=status.HTTP_201_CREATED)
def create_my_candidate_profile(
    payload: CandidateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Candidate:
    if db.query(Candidate).filter(Candidate.user_id == current_user.id).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Candidate profile already exists")
    candidate = Candidate(user_id=current_user.id, **payload.model_dump())
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


@router.get("/me", response_model=CandidateRead)
def get_my_candidate_profile(candidate: Candidate = Depends(get_current_candidate)) -> Candidate:
    return candidate


@router.patch("/me", response_model=CandidateRead)
def update_my_candidate_profile(
    payload: CandidateUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> Candidate:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(candidate, field, value)
    db.commit()
    db.refresh(candidate)
    return candidate
