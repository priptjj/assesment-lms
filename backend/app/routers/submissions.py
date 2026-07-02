from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
import os, uuid, shutil
from app.database import get_db
from app.models.models import (
    User, Submission, SubmissionArtifact, Feedback, SubmissionVersion,
    CompetencyProgress, LearningRecommendation, CompetencyDomain
)
from app.schemas.schemas import (
    SubmissionCreate, SubmissionUpdate, SubmissionResponse, SubmissionArtifactResponse,
    FeedbackCreate, FeedbackResponse, SubmissionVersionResponse,
    UserResponse, CompetencyDomainResponse, CompetencyIndicatorResponse, RubricLevelResponse
)
from app.utils.auth import get_current_user, require_role
from app.config import get_settings
from app.utils.cadd_rules import evaluate_and_update_cadd_rules

settings = get_settings()

router = APIRouter(prefix="/api/submissions", tags=["Submission Engine"])


def build_submission_response(ev: Submission, db: Session) -> SubmissionResponse:
    artifacts = [SubmissionArtifactResponse.model_validate(a) for a in (ev.artifacts or [])]
    comments = []
    for c in (ev.comments or []):
        author = db.query(User).filter(User.id == c.author_id).first()
        comments.append(FeedbackResponse(
            id=c.id, submission_id=c.submission_id, author_id=c.author_id,
            comment=c.comment, comment_type=c.comment_type, created_at=c.created_at,
            author=UserResponse.model_validate(author) if author else None
        ))
    revisions = [SubmissionVersionResponse.model_validate(r) for r in (ev.revisions or [])]

    domain = db.query(CompetencyDomain).filter(CompetencyDomain.id == ev.domain_id).first()
    domain_resp = None
    if domain:
        indicators = [CompetencyIndicatorResponse.model_validate(i) for i in domain.indicators]
        rubrics = [RubricLevelResponse.model_validate(r) for r in domain.rubric_levels]
        domain_resp = CompetencyDomainResponse(
            id=domain.id, code=domain.code, name=domain.name,
            description=domain.description, order_index=domain.order_index,
            is_active=domain.is_active, created_at=domain.created_at,
            indicators=indicators, rubric_levels=rubrics
        )

    user = db.query(User).filter(User.id == ev.user_id).first()
    return SubmissionResponse(
        id=ev.id, user_id=ev.user_id, domain_id=ev.domain_id,
        indicator_id=ev.indicator_id, title=ev.title, description=ev.description,
        status=ev.status, version=ev.version, claimed_level=ev.claimed_level,
        validated_level=ev.validated_level, submitted_at=ev.submitted_at,
        created_at=ev.created_at, updated_at=ev.updated_at,
        artifacts=artifacts, comments=comments, revisions=revisions,
        domain=domain_resp,
        user=UserResponse.model_validate(user) if user else None
    )


# ==================== SUBMISSION CRUD ====================
@router.get("/", response_model=List[SubmissionResponse])
def list_submissions(
    user_id: Optional[int] = None,
    domain_id: Optional[int] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    q = db.query(Submission)
    # Peserta only sees their own
    if current_user.role == "peserta":
        q = q.filter(Submission.user_id == current_user.id)
    else:
        if user_id:
            q = q.filter(Submission.user_id == user_id)
    if domain_id:
        q = q.filter(Submission.domain_id == domain_id)
    if status:
        q = q.filter(Submission.status == status)
    submissions = q.order_by(Submission.updated_at.desc()).all()
    return [build_submission_response(ev, db) for ev in submissions]


@router.post("/", response_model=SubmissionResponse)
def create_submission(
    data: SubmissionCreate,
    current_user: User = Depends(require_role("peserta")),
    db: Session = Depends(get_db)
):
    ev = Submission(
        user_id=current_user.id,
        domain_id=data.domain_id,
        indicator_id=data.indicator_id,
        title=data.title,
        description=data.description,
        claimed_level=data.claimed_level,
        status="draft"
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return build_submission_response(ev, db)


@router.get("/{submission_id}", response_model=SubmissionResponse)
def get_submission(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ev = db.query(Submission).filter(Submission.id == submission_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    if current_user.role == "peserta" and ev.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Tidak diizinkan")
    return build_submission_response(ev, db)


@router.put("/{submission_id}", response_model=SubmissionResponse)
def update_submission(
    submission_id: int,
    data: SubmissionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ev = db.query(Submission).filter(Submission.id == submission_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    if ev.user_id != current_user.id and current_user.role not in ("admin", "mentor"):
        raise HTTPException(status_code=403, detail="Tidak diizinkan")
    if ev.status == "approved":
        raise HTTPException(status_code=400, detail="Tugas sudah disetujui, tidak bisa diubah")

    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(ev, k, v)
    db.commit()
    db.refresh(ev)
    return build_submission_response(ev, db)


@router.post("/{submission_id}/submit")
def submit_submission(
    submission_id: int,
    current_user: User = Depends(require_role("peserta")),
    db: Session = Depends(get_db)
):
    ev = db.query(Submission).filter(
        Submission.id == submission_id, Submission.user_id == current_user.id
    ).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    if not ev.artifacts:
        raise HTTPException(status_code=400, detail="Tambahkan lampiran sebelum mengumpulkan")
    ev.status = "submitted"
    ev.submitted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Tugas berhasil dikumpulkan"}


# ==================== ARTIFACTS ====================
@router.post("/{submission_id}/artifacts", response_model=SubmissionArtifactResponse)
async def upload_artifact(
    submission_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ev = db.query(Submission).filter(Submission.id == submission_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    if ev.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Tidak diizinkan")
    if ev.status == "approved":
        raise HTTPException(status_code=400, detail="Tugas sudah disetujui")

    # Determine version
    existing_count = len(ev.artifacts) if ev.artifacts else 0
    version = existing_count + 1

    upload_dir = os.path.join(settings.UPLOAD_DIR, "submission", str(submission_id))
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.split(".")[-1] if "." in file.filename else "bin"
    filename = f"v{version}_{uuid.uuid4()}.{ext}"
    filepath = os.path.join(upload_dir, filename)
    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    artifact = SubmissionArtifact(
        submission_id=submission_id,
        filename=filename,
        original_filename=file.filename,
        file_path=f"/uploads/submission/{submission_id}/{filename}",
        file_size=len(content),
        mime_type=file.content_type,
        version=version
    )
    db.add(artifact)

    # Reset to draft if was revision_needed
    if ev.status == "revision_needed":
        ev.status = "draft"
        ev.version += 1
        # Record revision
        rev = SubmissionVersion(
            submission_id=submission_id,
            revision_number=ev.version,
            status_before="revision_needed",
            status_after="draft",
            notes="Lampiran baru diunggah setelah permintaan revisi"
        )
        db.add(rev)
    db.commit()
    db.refresh(artifact)
    return SubmissionArtifactResponse.model_validate(artifact)


@router.delete("/{submission_id}/artifacts/{artifact_id}")
def delete_artifact(
    submission_id: int,
    artifact_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ev = db.query(Submission).filter(Submission.id == submission_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    if ev.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Tidak diizinkan")
    artifact = db.query(SubmissionArtifact).filter(
        SubmissionArtifact.id == artifact_id,
        SubmissionArtifact.submission_id == submission_id
    ).first()
    if not artifact:
        raise HTTPException(status_code=404, detail="Lampiran tidak ditemukan")
    db.delete(artifact)
    db.commit()
    return {"message": "Lampiran berhasil dihapus"}


# ==================== COMMENTS ====================
@router.post("/{submission_id}/comments", response_model=FeedbackResponse)
def add_comment(
    submission_id: int,
    data: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ev = db.query(Submission).filter(Submission.id == submission_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")

    # Only mentor/asesor/admin can request revision or approval
    if data.comment_type in ("revision_request", "approval") and \
       current_user.role not in ("mentor", "asesor", "admin"):
        raise HTTPException(status_code=403, detail="Tidak diizinkan")

    comment = Feedback(
        submission_id=submission_id,
        author_id=current_user.id,
        comment=data.comment,
        comment_type=data.comment_type
    )
    db.add(comment)

    # Update submission status based on comment type
    if data.comment_type == "revision_request":
        old_status = ev.status
        ev.status = "revision_needed"
        rev = SubmissionVersion(
            submission_id=submission_id,
            revision_number=ev.version,
            status_before=old_status,
            status_after="revision_needed",
            notes=data.comment,
            revised_by=current_user.id
        )
        db.add(rev)
    db.commit()
    db.refresh(comment)
    return FeedbackResponse(
        id=comment.id, submission_id=comment.submission_id,
        author_id=comment.author_id, comment=comment.comment,
        comment_type=comment.comment_type, created_at=comment.created_at,
        author=UserResponse.model_validate(current_user)
    )


# ==================== ASESOR VALIDATION ====================
@router.post("/{submission_id}/validate")
def validate_submission(
    submission_id: int,
    decision: str,  # approved, rejected
    validated_level: Optional[int] = None,
    notes: Optional[str] = None,
    current_user: User = Depends(require_role("asesor", "admin")),
    db: Session = Depends(get_db)
):
    if decision not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Keputusan harus 'approved' atau 'rejected'")

    ev = db.query(Submission).filter(Submission.id == submission_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")

    old_status = ev.status
    ev.status = decision
    if decision == "approved" and validated_level:
        ev.validated_level = validated_level
        # Update user competency progress
        progress = db.query(CompetencyProgress).filter(
            CompetencyProgress.user_id == ev.user_id,
            CompetencyProgress.domain_id == ev.domain_id
        ).first()
        if progress:
            if validated_level > progress.current_level:
                progress.current_level = validated_level
        else:
            progress = CompetencyProgress(
                user_id=ev.user_id,
                domain_id=ev.domain_id,
                current_level=validated_level
            )
            db.add(progress)
        if progress:
            progress.last_assessed_at = datetime.now(timezone.utc)

    # Add validation comment
    comment = Feedback(
        submission_id=submission_id,
        author_id=current_user.id,
        comment=notes or f"Tugas {decision} oleh asesor",
        comment_type="approval" if decision == "approved" else "revision_request"
    )
    db.add(comment)

    # Record revision
    rev = SubmissionVersion(
        submission_id=submission_id,
        revision_number=ev.version,
        status_before=old_status,
        status_after=decision,
        notes=notes,
        revised_by=current_user.id
    )
    db.add(rev)
    db.commit()
    # Evaluate CADD rules to update recommendations dynamically
    try:
        evaluate_and_update_cadd_rules(ev.user_id, db)
    except Exception as e:
        print(f"Error updating CADD recommendations: {e}")
    return {"message": f"Tugas {decision}", "validated_level": validated_level}


# ==================== PORTFOLIO ====================
@router.get("/portfolio/{user_id}")
def get_eportfolio(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.id != user_id and current_user.role == "peserta":
        raise HTTPException(status_code=403, detail="Tidak diizinkan")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")

    submissions = db.query(Submission).filter(Submission.user_id == user_id).all()
    domain_ids = list(set(ev.domain_id for ev in submissions))

    portfolio = {
        "user": UserResponse.model_validate(user),
        "total_submissions": len(submissions),
        "approved_submissions": sum(1 for ev in submissions if ev.status == "approved"),
        "by_domain": []
    }

    for domain_id in domain_ids:
        domain = db.query(CompetencyDomain).filter(CompetencyDomain.id == domain_id).first()
        domain_submissions = [ev for ev in submissions if ev.domain_id == domain_id]
        approved = [ev for ev in domain_submissions if ev.status == "approved"]

        portfolio["by_domain"].append({
            "domain_id": domain_id,
            "domain_name": domain.name if domain else "Unknown",
            "domain_code": domain.code if domain else "",
            "total_submissions": len(domain_submissions),
            "approved_submissions": len(approved),
            "latest_validated_level": max(
                (ev.validated_level for ev in approved if ev.validated_level), default=0
            ),
            "submissions": [build_submission_response(ev, db) for ev in domain_submissions]
        })

    return portfolio
