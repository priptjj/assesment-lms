from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone, timedelta
import uuid
from app.database import get_db
from app.models.models import (
    User, Certification, CertificationPanelDecision, CompetencyProgress,
    Submission, CompetencyDomain
)
from app.schemas.schemas import (
    CertificationCreate, CertificationResponse,
    CertificationPanelDecisionCreate, CertificationPanelDecisionResponse,
    UserResponse
)
from app.utils.auth import get_current_user, require_role

router = APIRouter(prefix="/api/certification", tags=["Certification Engine"])

MIN_LEVEL_REQUIRED = 3  # Default minimum level for certification


def build_certification_response(cert: Certification, db: Session) -> CertificationResponse:
    user = db.query(User).filter(User.id == cert.user_id).first()
    decisions = []
    for d in (cert.panel_decisions or []):
        panelist = db.query(User).filter(User.id == d.panelist_id).first()
        decisions.append(CertificationPanelDecisionResponse(
            id=d.id, certification_id=d.certification_id,
            panelist_id=d.panelist_id, decision=d.decision,
            domain_id=d.domain_id, notes=d.notes, decided_at=d.decided_at,
            panelist=UserResponse.model_validate(panelist) if panelist else None
        ))
    return CertificationResponse(
        id=cert.id, user_id=cert.user_id, status=cert.status,
        application_date=cert.application_date, review_date=cert.review_date,
        issue_date=cert.issue_date, expiry_date=cert.expiry_date,
        certificate_number=cert.certificate_number, certificate_url=cert.certificate_url,
        badge_url=cert.badge_url, notes=cert.notes,
        min_level_required=cert.min_level_required,
        submission_completeness=cert.submission_completeness,
        created_at=cert.created_at,
        user=UserResponse.model_validate(user) if user else None,
        panel_decisions=decisions
    )


def check_certification_eligibility(user_id: int, min_level: int, db: Session) -> dict:
    """Check if user meets certification requirements"""
    domains = db.query(CompetencyDomain).filter(CompetencyDomain.is_active == True).all()
    if not domains:
        return {"eligible": False, "reason": "Tidak ada domain kompetensi aktif"}

    all_met = True
    domain_statuses = []
    submission_count = 0
    approved_submission_count = 0

    for domain in domains:
        progress = db.query(CompetencyProgress).filter(
            CompetencyProgress.user_id == user_id,
            CompetencyProgress.domain_id == domain.id
        ).first()
        current_level = progress.current_level if progress else 0
        met = current_level >= min_level

        submissions = db.query(Submission).filter(
            Submission.user_id == user_id,
            Submission.domain_id == domain.id,
            Submission.status == "approved"
        ).count()
        submission_count += db.query(Submission).filter(
            Submission.user_id == user_id,
            Submission.domain_id == domain.id
        ).count()
        approved_submission_count += submissions

        if not met or submissions == 0:
            all_met = False

        domain_statuses.append({
            "domain_id": domain.id,
            "domain_name": domain.name,
            "current_level": current_level,
            "required_level": min_level,
            "approved_submissions": submissions,
            "met": met and submissions > 0
        })

    submission_completeness = (approved_submission_count / submission_count * 100) if submission_count > 0 else 0

    return {
        "eligible": all_met,
        "domain_statuses": domain_statuses,
        "submission_completeness": round(submission_completeness, 1),
        "reason": "Semua syarat terpenuhi" if all_met else "Masih ada domain yang belum memenuhi syarat"
    }


# ==================== APPLY FOR CERTIFICATION ====================
@router.post("/apply", response_model=CertificationResponse)
def apply_for_certification(
    data: CertificationCreate,
    current_user: User = Depends(require_role("peserta")),
    db: Session = Depends(get_db)
):
    # Check existing pending certification
    existing = db.query(Certification).filter(
        Certification.user_id == current_user.id,
        Certification.status.in_(["pending", "in_review"])
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Sudah ada permohonan sertifikasi yang sedang diproses")

    # Check eligibility
    eligibility = check_certification_eligibility(current_user.id, data.min_level_required, db)

    cert = Certification(
        user_id=current_user.id,
        status="pending",
        min_level_required=data.min_level_required,
        submission_completeness=eligibility["submission_completeness"]
    )
    db.add(cert)
    db.commit()
    db.refresh(cert)
    return build_certification_response(cert, db)


@router.get("/eligibility")
def check_eligibility(
    current_user: User = Depends(get_current_user),
    min_level: int = MIN_LEVEL_REQUIRED,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    target_user_id = user_id if user_id and current_user.role in ("admin", "sertifikasi") else current_user.id
    return check_certification_eligibility(target_user_id, min_level, db)


# ==================== CERTIFICATION MANAGEMENT ====================
@router.get("/", response_model=List[CertificationResponse])
def list_certifications(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    q = db.query(Certification)
    if current_user.role == "peserta":
        q = q.filter(Certification.user_id == current_user.id)
    if status:
        q = q.filter(Certification.status == status)
    certs = q.order_by(Certification.created_at.desc()).all()
    return [build_certification_response(c, db) for c in certs]


@router.get("/me", response_model=List[CertificationResponse])
def get_my_certifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    certs = db.query(Certification).filter(
        Certification.user_id == current_user.id
    ).order_by(Certification.created_at.desc()).all()
    return [build_certification_response(c, db) for c in certs]


@router.get("/{cert_id}", response_model=CertificationResponse)
def get_certification(
    cert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cert = db.query(Certification).filter(Certification.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Sertifikasi tidak ditemukan")
    if cert.user_id != current_user.id and current_user.role not in ("admin", "sertifikasi", "asesor"):
        raise HTTPException(status_code=403, detail="Tidak diizinkan")
    return build_certification_response(cert, db)


@router.put("/{cert_id}/review")
def start_review(
    cert_id: int,
    current_user: User = Depends(require_role("admin", "sertifikasi")),
    db: Session = Depends(get_db)
):
    cert = db.query(Certification).filter(Certification.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Sertifikasi tidak ditemukan")
    if cert.status != "pending":
        raise HTTPException(status_code=400, detail="Sertifikasi tidak dalam status pending")
    cert.status = "in_review"
    cert.review_date = datetime.now(timezone.utc)
    cert.reviewed_by = current_user.id
    db.commit()
    return {"message": "Review dimulai"}


@router.post("/{cert_id}/panel-decision", response_model=CertificationPanelDecisionResponse)
def add_panel_decision(
    cert_id: int,
    data: CertificationPanelDecisionCreate,
    current_user: User = Depends(require_role("admin", "sertifikasi", "asesor")),
    db: Session = Depends(get_db)
):
    cert = db.query(Certification).filter(Certification.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Sertifikasi tidak ditemukan")
    if cert.status not in ("in_review", "pending"):
        raise HTTPException(status_code=400, detail="Sertifikasi tidak dalam proses review")

    decision = CertificationPanelDecision(
        certification_id=cert_id,
        panelist_id=current_user.id,
        decision=data.decision,
        domain_id=data.domain_id,
        notes=data.notes
    )
    db.add(decision)

    # Check if all panel members approved
    all_decisions = db.query(CertificationPanelDecision).filter(
        CertificationPanelDecision.certification_id == cert_id
    ).all() + [decision]

    all_approved = all(d.decision == "approved" for d in all_decisions)
    any_rejected = any(d.decision == "rejected" for d in all_decisions)

    if any_rejected:
        cert.status = "rejected"
    elif all_approved and len(all_decisions) >= 3:
        cert.status = "approved"

    db.commit()
    db.refresh(decision)
    return CertificationPanelDecisionResponse(
        id=decision.id, certification_id=decision.certification_id,
        panelist_id=decision.panelist_id, decision=decision.decision,
        domain_id=decision.domain_id, notes=decision.notes,
        decided_at=decision.decided_at,
        panelist=UserResponse.model_validate(current_user)
    )


@router.put("/{cert_id}/issue")
def issue_certificate(
    cert_id: int,
    notes: Optional[str] = None,
    current_user: User = Depends(require_role("admin", "sertifikasi")),
    db: Session = Depends(get_db)
):
    cert = db.query(Certification).filter(Certification.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Sertifikasi tidak ditemukan")
    if cert.status != "approved":
        raise HTTPException(status_code=400, detail="Sertifikasi harus disetujui oleh minimal 3 panelis sebelum diterbitkan")

    cert.status = "issued"
    cert.issue_date = datetime.now(timezone.utc)
    cert.expiry_date = datetime.now(timezone.utc) + timedelta(days=365 * 3)  # 3 years
    cert.certificate_number = f"CERT-{datetime.now().strftime('%Y%m')}-{str(uuid.uuid4())[:8].upper()}"
    cert.certificate_url = f"/certificates/{cert.certificate_number}.pdf"
    cert.badge_url = f"/badges/{cert.certificate_number}.png"
    if notes:
        cert.notes = notes
    db.commit()
    return {
        "message": "Sertifikat berhasil diterbitkan",
        "certificate_number": cert.certificate_number,
        "certificate_url": cert.certificate_url,
        "badge_url": cert.badge_url
    }


@router.put("/{cert_id}/reject")
def reject_certification(
    cert_id: int,
    notes: str,
    current_user: User = Depends(require_role("admin", "sertifikasi")),
    db: Session = Depends(get_db)
):
    cert = db.query(Certification).filter(Certification.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Sertifikasi tidak ditemukan")
    cert.status = "rejected"
    cert.notes = notes
    db.commit()
    return {"message": "Sertifikasi ditolak"}
