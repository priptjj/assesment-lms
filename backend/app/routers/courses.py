from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.database import get_db
from app.models.models import User, Course, Module, Enrollment
from app.schemas.schemas import (
    CourseCreate, CourseUpdate, CourseResponse,
    ModuleCreate, ModuleUpdate, ModuleResponse
)
from app.utils.auth import get_current_user, require_role

router = APIRouter(prefix="/api/courses", tags=["Courses"])


def course_to_response(course):
    return CourseResponse(
        id=course.id, title=course.title, description=course.description,
        thumbnail=course.thumbnail, difficulty=course.difficulty,
        category=course.category, instructor_id=course.instructor_id,
        is_published=course.is_published, created_at=course.created_at,
        updated_at=course.updated_at, instructor=course.instructor,
        module_count=len(course.modules) if course.modules else 0,
        enrolled_count=len(course.enrollments) if course.enrollments else 0
    )


def load_course(db, course_id):
    return db.query(Course).options(
        joinedload(Course.instructor), joinedload(Course.modules),
        joinedload(Course.enrollments)
    ).filter(Course.id == course_id).first()


@router.get("", response_model=List[CourseResponse])
def list_courses(search: Optional[str] = None, category: Optional[str] = None,
                 difficulty: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Course).options(
        joinedload(Course.instructor), joinedload(Course.modules),
        joinedload(Course.enrollments)
    ).filter(Course.is_published == True)
    if search:
        q = q.filter(Course.title.ilike(f"%{search}%"))
    if category:
        q = q.filter(Course.category == category)
    if difficulty:
        q = q.filter(Course.difficulty == difficulty)
    return [course_to_response(c) for c in q.all()]


@router.get("/my-courses", response_model=List[CourseResponse])
def my_courses(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    courses = db.query(Course).options(
        joinedload(Course.instructor), joinedload(Course.modules),
        joinedload(Course.enrollments)
    ).filter(Course.instructor_id == current_user.id).all()
    return [course_to_response(c) for c in courses]


@router.post("", response_model=CourseResponse)
def create_course(data: CourseCreate, current_user: User = Depends(require_role("instructor")),
                  db: Session = Depends(get_db)):
    course = Course(**data.model_dump(), instructor_id=current_user.id)
    db.add(course)
    db.commit()
    course = load_course(db, course.id)
    return course_to_response(course)


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = load_course(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course_to_response(course)


@router.put("/{course_id}", response_model=CourseResponse)
def update_course(course_id: int, data: CourseUpdate,
                  current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(course, k, v)
    db.commit()
    course = load_course(db, course.id)
    return course_to_response(course)


@router.delete("/{course_id}")
def delete_course(course_id: int, current_user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    db.delete(course)
    db.commit()
    return {"message": "Course deleted successfully"}


@router.post("/{course_id}/enroll")
def enroll_course(course_id: int, current_user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    existing = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id, Enrollment.course_id == course_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled")
    db.add(Enrollment(user_id=current_user.id, course_id=course_id))
    db.commit()
    return {"message": "Enrolled successfully"}


@router.get("/{course_id}/enrollment-status")
def check_enrollment(course_id: int, current_user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    e = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id, Enrollment.course_id == course_id
    ).first()
    return {"enrolled": e is not None}


# ==================== MODULE ROUTES ====================
@router.get("/{course_id}/modules", response_model=List[ModuleResponse])
def list_modules(course_id: int, db: Session = Depends(get_db)):
    modules = db.query(Module).filter(Module.course_id == course_id).order_by(Module.order_index).all()
    return [ModuleResponse(id=m.id, course_id=m.course_id, title=m.title, content=m.content,
            order_index=m.order_index, created_at=m.created_at,
            assessment_count=len(m.assessments) if m.assessments else 0) for m in modules]


@router.post("/{course_id}/modules", response_model=ModuleResponse)
def create_module(course_id: int, data: ModuleCreate,
                  current_user: User = Depends(require_role("instructor")), db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    module = Module(**data.model_dump(), course_id=course_id)
    db.add(module)
    db.commit()
    db.refresh(module)
    return ModuleResponse(id=module.id, course_id=module.course_id, title=module.title,
                          content=module.content, order_index=module.order_index,
                          created_at=module.created_at, assessment_count=0)


@router.put("/modules/{module_id}", response_model=ModuleResponse)
def update_module(module_id: int, data: ModuleUpdate,
                  current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    module = db.query(Module).filter(Module.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    course = db.query(Course).filter(Course.id == module.course_id).first()
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(module, k, v)
    db.commit()
    db.refresh(module)
    return ModuleResponse(id=module.id, course_id=module.course_id, title=module.title,
                          content=module.content, order_index=module.order_index,
                          created_at=module.created_at,
                          assessment_count=len(module.assessments) if module.assessments else 0)


@router.delete("/modules/{module_id}")
def delete_module(module_id: int, current_user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    module = db.query(Module).filter(Module.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    course = db.query(Course).filter(Course.id == module.course_id).first()
    if course.instructor_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    db.delete(module)
    db.commit()
    return {"message": "Module deleted successfully"}
