from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import User, MentorAssignment, AsesorAssignment
from app.schemas.schemas import (
    UserResponse, UserUpdate, MentorAssignmentCreate,
    AsesorAssignmentCreate, AssignmentResponse
)
from app.utils.auth import get_current_user, require_role, get_password_hash

router = APIRouter(prefix="/api/users", tags=["User Management"])


@router.get("/", response_model=List[UserResponse])
def list_users(
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    if is_active is not None:
        q = q.filter(User.is_active == is_active)
    return [UserResponse.model_validate(u) for u in q.all()]


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Admin can view any user; others can only view themselves or assigned users
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    return UserResponse.model_validate(user)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Tidak diizinkan")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


@router.patch("/{user_id}/role")
def change_user_role(
    user_id: int,
    role: str,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    valid_roles = {"peserta", "mentor", "asesor", "admin", "sertifikasi"}
    if role not in valid_roles:
        raise HTTPException(status_code=400, detail=f"Role tidak valid: {role}")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    user.role = role
    db.commit()
    return {"message": f"Role berhasil diubah menjadi {role}"}


@router.patch("/{user_id}/activate")
def toggle_user_active(
    user_id: int,
    is_active: bool,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    user.is_active = is_active
    db.commit()
    return {"message": f"Status user diubah menjadi {'aktif' if is_active else 'nonaktif'}"}


# ==================== MENTOR ASSIGNMENTS ====================
@router.post("/mentor-assignments", response_model=AssignmentResponse)
def assign_mentor(
    data: MentorAssignmentCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    # Verify mentor role
    mentor = db.query(User).filter(User.id == data.mentor_id, User.role == "mentor").first()
    if not mentor:
        raise HTTPException(status_code=404, detail="Mentor tidak ditemukan")
    peserta = db.query(User).filter(User.id == data.peserta_id, User.role == "peserta").first()
    if not peserta:
        raise HTTPException(status_code=404, detail="Peserta tidak ditemukan")

    # Check existing assignment
    existing = db.query(MentorAssignment).filter(
        MentorAssignment.mentor_id == data.mentor_id,
        MentorAssignment.peserta_id == data.peserta_id,
        MentorAssignment.is_active == True
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Penugasan sudah ada")

    assignment = MentorAssignment(mentor_id=data.mentor_id, peserta_id=data.peserta_id)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    result = AssignmentResponse(
        id=assignment.id,
        mentor_id=assignment.mentor_id,
        peserta_id=assignment.peserta_id,
        assigned_at=assignment.assigned_at,
        is_active=assignment.is_active,
        mentor=UserResponse.model_validate(mentor),
        peserta=UserResponse.model_validate(peserta)
    )
    return result


@router.get("/mentor-assignments/my-peserta", response_model=List[UserResponse])
def get_my_peserta(
    current_user: User = Depends(require_role("mentor")),
    db: Session = Depends(get_db)
):
    assignments = db.query(MentorAssignment).filter(
        MentorAssignment.mentor_id == current_user.id,
        MentorAssignment.is_active == True
    ).all()
    return [UserResponse.model_validate(a.peserta) for a in assignments]


@router.get("/mentor-assignments/my-mentor", response_model=List[UserResponse])
def get_my_mentor(
    current_user: User = Depends(require_role("peserta")),
    db: Session = Depends(get_db)
):
    assignments = db.query(MentorAssignment).filter(
        MentorAssignment.peserta_id == current_user.id,
        MentorAssignment.is_active == True
    ).all()
    return [UserResponse.model_validate(a.mentor) for a in assignments]


# ==================== ASESOR ASSIGNMENTS ====================
@router.post("/asesor-assignments", response_model=AssignmentResponse)
def assign_asesor(
    data: AsesorAssignmentCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    asesor = db.query(User).filter(User.id == data.asesor_id, User.role == "asesor").first()
    if not asesor:
        raise HTTPException(status_code=404, detail="Asesor tidak ditemukan")
    peserta = db.query(User).filter(User.id == data.peserta_id, User.role == "peserta").first()
    if not peserta:
        raise HTTPException(status_code=404, detail="Peserta tidak ditemukan")

    existing = db.query(AsesorAssignment).filter(
        AsesorAssignment.asesor_id == data.asesor_id,
        AsesorAssignment.peserta_id == data.peserta_id,
        AsesorAssignment.is_active == True
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Penugasan sudah ada")

    assignment = AsesorAssignment(asesor_id=data.asesor_id, peserta_id=data.peserta_id)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    result = AssignmentResponse(
        id=assignment.id,
        asesor_id=assignment.asesor_id,
        peserta_id=assignment.peserta_id,
        assigned_at=assignment.assigned_at,
        is_active=assignment.is_active,
        asesor=UserResponse.model_validate(asesor),
        peserta=UserResponse.model_validate(peserta)
    )
    return result


@router.get("/asesor-assignments/my-peserta", response_model=List[UserResponse])
def get_asesor_peserta(
    current_user: User = Depends(require_role("asesor")),
    db: Session = Depends(get_db)
):
    assignments = db.query(AsesorAssignment).filter(
        AsesorAssignment.asesor_id == current_user.id,
        AsesorAssignment.is_active == True
    ).all()
    return [UserResponse.model_validate(a.peserta) for a in assignments]
