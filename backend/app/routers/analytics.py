from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timezone
from app.database import get_db
from app.models.models import (
    User, CompetencyDomain, CompetencyProgress, Submission, ModuleProgress,
    LearningModule, AssessmentAttempt, LearningRecommendation, Certification
)
from app.schemas.schemas import (
    UserAnalyticsResponse, DomainAnalyticsResponse, RecommendationResponse,
    CompetencyDomainResponse, CompetencyIndicatorResponse, RubricLevelResponse
)
from app.utils.auth import get_current_user, require_role

router = APIRouter(prefix="/api/analytics", tags=["Learning Analytics Dashboard"])


def build_user_analytics(user_id: int, db: Session) -> UserAnalyticsResponse:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")

    # Domain analytics
    domains = db.query(CompetencyDomain).filter(CompetencyDomain.is_active == True).all()
    domain_analytics = []
    total_levels = []

    for domain in domains:
        progress = db.query(CompetencyProgress).filter(
            CompetencyProgress.user_id == user_id,
            CompetencyProgress.domain_id == domain.id
        ).first()

        submissions = db.query(Submission).filter(
            Submission.user_id == user_id,
            Submission.domain_id == domain.id
        ).all()
        approved_submissions = [ev for ev in submissions if ev.status == "approved"]
        current_level = progress.current_level if progress else 0

        total_levels.append(current_level)
        is_weak = current_level < 3

        domain_analytics.append(DomainAnalyticsResponse(
            domain_id=domain.id,
            domain_name=domain.name,
            domain_code=domain.code,
            current_level=current_level,
            target_level=progress.target_level if progress else 4,
            submission_count=len(submissions),
            approved_submission_count=len(approved_submissions),
            last_assessed_at=progress.last_assessed_at if progress else None,
            is_weak=is_weak
        ))

    # Module progress
    module_progresses = db.query(ModuleProgress).filter(
        ModuleProgress.user_id == user_id
    ).all()
    total_modules = db.query(LearningModule).filter(
        LearningModule.is_published == True
    ).count()
    modules_completed = sum(1 for mp in module_progresses if mp.is_completed)

    # Evidence stats
    all_submissions = db.query(Submission).filter(Submission.user_id == user_id).all()
    submitted_submissions = [ev for ev in all_submissions if ev.status in ("submitted", "approved", "revision_needed")]
    approved_submissions_all = [ev for ev in all_submissions if ev.status == "approved"]

    # Average level
    average_level = sum(total_levels) / len(total_levels) if total_levels else 0

    # Certification readiness
    min_level_domains = sum(1 for lvl in total_levels if lvl >= 3)
    certification_ready = min_level_domains >= len(total_levels) and len(total_levels) > 0

    # Recent recommendations
    recs = db.query(LearningRecommendation).filter(
        LearningRecommendation.user_id == user_id,
        LearningRecommendation.is_completed == False
    ).order_by(
        LearningRecommendation.priority,
        LearningRecommendation.created_at.desc()
    ).limit(5).all()

    recent_recs = []
    for r in recs:
        domain = None
        if r.domain_id:
            d = db.query(CompetencyDomain).filter(CompetencyDomain.id == r.domain_id).first()
            if d:
                indicators = [CompetencyIndicatorResponse.model_validate(i) for i in d.indicators]
                rubrics = [RubricLevelResponse.model_validate(rb) for rb in d.rubric_levels]
                domain = CompetencyDomainResponse(
                    id=d.id, code=d.code, name=d.name, description=d.description,
                    order_index=d.order_index, is_active=d.is_active, created_at=d.created_at,
                    indicators=indicators, rubric_levels=rubrics
                )
        recent_recs.append(RecommendationResponse(
            id=r.id, user_id=r.user_id, domain_id=r.domain_id,
            module_id=r.module_id, assessment_id=r.assessment_id,
            recommendation_type=r.recommendation_type, title=r.title,
            description=r.description, priority=r.priority,
            is_completed=r.is_completed, triggered_by=r.triggered_by,
            created_at=r.created_at, completed_at=r.completed_at, domain=domain
        ))

    return UserAnalyticsResponse(
        user_id=user_id,
        user_name=user.full_name,
        total_domains=len(domains),
        modules_completed=modules_completed,
        modules_total=total_modules,
        submissions_submitted=len(submitted_submissions),
        submissions_approved=len(approved_submissions_all),
        average_level=round(average_level, 2),
        certification_ready=certification_ready,
        domain_analytics=domain_analytics,
        recent_recommendations=recent_recs
    )


@router.get("/me", response_model=UserAnalyticsResponse)
def get_my_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return build_user_analytics(current_user.id, db)


@router.get("/user/{user_id}", response_model=UserAnalyticsResponse)
def get_user_analytics(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.id != user_id and current_user.role == "peserta":
        raise HTTPException(status_code=403, detail="Tidak diizinkan")
    return build_user_analytics(user_id, db)


@router.get("/overview")
def get_overview(
    current_user: User = Depends(require_role("admin", "sertifikasi")),
    db: Session = Depends(get_db)
):
    """System-wide analytics for admin/sertifikasi panel"""
    total_users = db.query(User).filter(User.is_active == True).count()
    peserta_count = db.query(User).filter(User.role == "peserta", User.is_active == True).count()
    mentor_count = db.query(User).filter(User.role == "mentor", User.is_active == True).count()
    asesor_count = db.query(User).filter(User.role == "asesor", User.is_active == True).count()

    total_submissions = db.query(Submission).count()
    approved_submissions = db.query(Submission).filter(Submission.status == "approved").count()
    pending_submissions = db.query(Submission).filter(
        Submission.status.in_(["submitted", "revision_needed"])
    ).count()

    total_assessments = db.query(AssessmentAttempt).filter(
        AssessmentAttempt.status == "completed"
    ).count()
    passed_assessments = db.query(AssessmentAttempt).filter(
        AssessmentAttempt.status == "completed",
        AssessmentAttempt.passed == True
    ).count()

    certification_pending = db.query(Certification).filter(
        Certification.status.in_(["pending", "in_review"])
    ).count()
    certification_issued = db.query(Certification).filter(
        Certification.status == "issued"
    ).count()

    domains = db.query(CompetencyDomain).filter(CompetencyDomain.is_active == True).all()
    domain_stats = []
    for d in domains:
        avg_level_result = db.query(func.avg(CompetencyProgress.current_level)).filter(
            CompetencyProgress.domain_id == d.id
        ).scalar()
        domain_stats.append({
            "domain_id": d.id,
            "domain_name": d.name,
            "domain_code": d.code,
            "average_level": round(float(avg_level_result or 0), 2),
            "submission_count": db.query(Submission).filter(Submission.domain_id == d.id).count()
        })

    return {
        "users": {
            "total": total_users,
            "peserta": peserta_count,
            "mentor": mentor_count,
            "asesor": asesor_count
        },
        "submissions": {
            "total": total_submissions,
            "approved": approved_submissions,
            "pending": pending_submissions
        },
        "assessments": {
            "total_attempts": total_assessments,
            "passed": passed_assessments,
            "pass_rate": round((passed_assessments / total_assessments * 100) if total_assessments > 0 else 0, 1)
        },
        "certifications": {
            "pending": certification_pending,
            "issued": certification_issued
        },
        "domain_stats": domain_stats
    }


@router.get("/revision-history/{user_id}")
def get_revision_history(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.id != user_id and current_user.role == "peserta":
        raise HTTPException(status_code=403, detail="Tidak diizinkan")

    submissions = db.query(Submission).filter(Submission.user_id == user_id).all()
    history = []
    for ev in submissions:
        for rev in ev.revisions:
            history.append({
                "submission_id": ev.id,
                "submission_title": ev.title,
                "revision_number": rev.revision_number,
                "status_before": rev.status_before,
                "status_after": rev.status_after,
                "notes": rev.notes,
                "revised_at": rev.revised_at
            })
    history.sort(key=lambda x: x["revised_at"], reverse=True)
    return history
