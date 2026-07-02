from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import (
    User, CompetencyDomain, CompetencyIndicator, RubricLevel, CompetencyProgress
)
from app.schemas.schemas import (
    CompetencyDomainCreate, CompetencyDomainResponse,
    CompetencyIndicatorCreate, CompetencyIndicatorResponse,
    RubricLevelCreate, RubricLevelResponse,
    CompetencyProgressResponse
)
from app.utils.auth import get_current_user, require_role
from datetime import datetime, timezone

router = APIRouter(prefix="/api/competency", tags=["Competency Engine"])


# ==================== DOMAINS ====================
@router.get("/domains", response_model=List[CompetencyDomainResponse])
def list_domains(
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    q = db.query(CompetencyDomain)
    if is_active is not None:
        q = q.filter(CompetencyDomain.is_active == is_active)
    domains = q.order_by(CompetencyDomain.order_index).all()
    result = []
    for d in domains:
        indicators = [CompetencyIndicatorResponse.model_validate(i) for i in d.indicators]
        rubrics = [RubricLevelResponse.model_validate(r) for r in d.rubric_levels]
        dom = CompetencyDomainResponse(
            id=d.id, code=d.code, name=d.name, description=d.description,
            order_index=d.order_index, is_active=d.is_active, created_at=d.created_at,
            indicators=indicators, rubric_levels=rubrics
        )
        result.append(dom)
    return result


@router.post("/domains", response_model=CompetencyDomainResponse)
def create_domain(
    data: CompetencyDomainCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    existing = db.query(CompetencyDomain).filter(CompetencyDomain.code == data.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Kode domain sudah ada")
    domain = CompetencyDomain(**data.model_dump())
    db.add(domain)
    db.commit()
    db.refresh(domain)
    return CompetencyDomainResponse(
        id=domain.id, code=domain.code, name=domain.name, description=domain.description,
        order_index=domain.order_index, is_active=domain.is_active, created_at=domain.created_at,
        indicators=[], rubric_levels=[]
    )


@router.get("/domains/{domain_id}", response_model=CompetencyDomainResponse)
def get_domain(domain_id: int, db: Session = Depends(get_db)):
    d = db.query(CompetencyDomain).filter(CompetencyDomain.id == domain_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Domain tidak ditemukan")
    indicators = [CompetencyIndicatorResponse.model_validate(i) for i in d.indicators]
    rubrics = [RubricLevelResponse.model_validate(r) for r in d.rubric_levels]
    return CompetencyDomainResponse(
        id=d.id, code=d.code, name=d.name, description=d.description,
        order_index=d.order_index, is_active=d.is_active, created_at=d.created_at,
        indicators=indicators, rubric_levels=rubrics
    )


@router.put("/domains/{domain_id}", response_model=CompetencyDomainResponse)
def update_domain(
    domain_id: int, data: CompetencyDomainCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    d = db.query(CompetencyDomain).filter(CompetencyDomain.id == domain_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Domain tidak ditemukan")
    for k, v in data.model_dump().items():
        setattr(d, k, v)
    db.commit()
    db.refresh(d)
    indicators = [CompetencyIndicatorResponse.model_validate(i) for i in d.indicators]
    rubrics = [RubricLevelResponse.model_validate(r) for r in d.rubric_levels]
    return CompetencyDomainResponse(
        id=d.id, code=d.code, name=d.name, description=d.description,
        order_index=d.order_index, is_active=d.is_active, created_at=d.created_at,
        indicators=indicators, rubric_levels=rubrics
    )


@router.delete("/domains/{domain_id}")
def delete_domain(
    domain_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    d = db.query(CompetencyDomain).filter(CompetencyDomain.id == domain_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Domain tidak ditemukan")
    db.delete(d)
    db.commit()
    return {"message": "Domain berhasil dihapus"}


# ==================== INDICATORS ====================
@router.post("/domains/{domain_id}/indicators", response_model=CompetencyIndicatorResponse)
def create_indicator(
    domain_id: int, data: CompetencyIndicatorCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    domain = db.query(CompetencyDomain).filter(CompetencyDomain.id == domain_id).first()
    if not domain:
        raise HTTPException(status_code=404, detail="Domain tidak ditemukan")
    indicator = CompetencyIndicator(domain_id=domain_id, **data.model_dump())
    db.add(indicator)
    db.commit()
    db.refresh(indicator)
    return CompetencyIndicatorResponse.model_validate(indicator)


@router.delete("/indicators/{indicator_id}")
def delete_indicator(
    indicator_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    ind = db.query(CompetencyIndicator).filter(CompetencyIndicator.id == indicator_id).first()
    if not ind:
        raise HTTPException(status_code=404, detail="Indikator tidak ditemukan")
    db.delete(ind)
    db.commit()
    return {"message": "Indikator berhasil dihapus"}


# ==================== RUBRIC LEVELS ====================
@router.post("/domains/{domain_id}/rubric-levels", response_model=RubricLevelResponse)
def create_rubric_level(
    domain_id: int, data: RubricLevelCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    domain = db.query(CompetencyDomain).filter(CompetencyDomain.id == domain_id).first()
    if not domain:
        raise HTTPException(status_code=404, detail="Domain tidak ditemukan")
    rubric = RubricLevel(domain_id=domain_id, **data.model_dump())
    db.add(rubric)
    db.commit()
    db.refresh(rubric)
    return RubricLevelResponse.model_validate(rubric)


@router.get("/domains/{domain_id}/rubric-levels", response_model=List[RubricLevelResponse])
def get_rubric_levels(domain_id: int, db: Session = Depends(get_db)):
    levels = db.query(RubricLevel).filter(
        RubricLevel.domain_id == domain_id
    ).order_by(RubricLevel.level).all()
    return [RubricLevelResponse.model_validate(r) for r in levels]


# ==================== COMPETENCY PROGRESS ====================
@router.get("/progress/me", response_model=List[CompetencyProgressResponse])
def get_my_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    progress_list = db.query(CompetencyProgress).filter(
        CompetencyProgress.user_id == current_user.id
    ).all()
    result = []
    for p in progress_list:
        domain = db.query(CompetencyDomain).filter(CompetencyDomain.id == p.domain_id).first()
        indicators = [CompetencyIndicatorResponse.model_validate(i) for i in domain.indicators] if domain else []
        rubrics = [RubricLevelResponse.model_validate(r) for r in domain.rubric_levels] if domain else []
        domain_resp = CompetencyDomainResponse(
            id=domain.id, code=domain.code, name=domain.name,
            description=domain.description, order_index=domain.order_index,
            is_active=domain.is_active, created_at=domain.created_at,
            indicators=indicators, rubric_levels=rubrics
        ) if domain else None

        result.append(CompetencyProgressResponse(
            id=p.id, user_id=p.user_id, domain_id=p.domain_id,
            current_level=p.current_level, target_level=p.target_level,
            last_assessed_at=p.last_assessed_at, domain=domain_resp
        ))
    return result


@router.get("/progress/user/{user_id}", response_model=List[CompetencyProgressResponse])
def get_user_progress(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Allow admin, mentor, asesor, sertifikasi to view any user
    if current_user.id != user_id and current_user.role == "peserta":
        raise HTTPException(status_code=403, detail="Tidak diizinkan")

    progress_list = db.query(CompetencyProgress).filter(
        CompetencyProgress.user_id == user_id
    ).all()
    result = []
    for p in progress_list:
        domain = db.query(CompetencyDomain).filter(CompetencyDomain.id == p.domain_id).first()
        indicators = [CompetencyIndicatorResponse.model_validate(i) for i in domain.indicators] if domain else []
        rubrics = [RubricLevelResponse.model_validate(r) for r in domain.rubric_levels] if domain else []
        domain_resp = CompetencyDomainResponse(
            id=domain.id, code=domain.code, name=domain.name,
            description=domain.description, order_index=domain.order_index,
            is_active=domain.is_active, created_at=domain.created_at,
            indicators=indicators, rubric_levels=rubrics
        ) if domain else None
        result.append(CompetencyProgressResponse(
            id=p.id, user_id=p.user_id, domain_id=p.domain_id,
            current_level=p.current_level, target_level=p.target_level,
            last_assessed_at=p.last_assessed_at, domain=domain_resp
        ))
    return result


@router.put("/progress/{domain_id}")
def update_my_progress(
    domain_id: int,
    current_level: int,
    current_user: User = Depends(require_role("admin", "asesor")),
    user_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    target_user_id = user_id if user_id else current_user.id
    if current_level < 0 or current_level > 4:
        raise HTTPException(status_code=400, detail="Level harus antara 0-4")

    progress = db.query(CompetencyProgress).filter(
        CompetencyProgress.user_id == target_user_id,
        CompetencyProgress.domain_id == domain_id
    ).first()
    if not progress:
        progress = CompetencyProgress(
            user_id=target_user_id, domain_id=domain_id, current_level=current_level
        )
        db.add(progress)
    else:
        progress.current_level = current_level
    progress.last_assessed_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Progress kompetensi diperbarui", "current_level": current_level}
