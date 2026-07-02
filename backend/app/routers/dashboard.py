from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List
from app.database import get_db
from app.models.models import (
    User, Course, Module, Assessment, Enrollment,
    AssessmentAttempt
)
from app.schemas.schemas import (
    StudentDashboard, InstructorDashboard, LeaderboardEntry,
    AttemptResponse, EnrollmentResponse, CourseResponse
)
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api", tags=["Dashboard"])


@router.get("/dashboard/student", response_model=StudentDashboard)
def student_dashboard(current_user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    enrollments = db.query(Enrollment).options(
        joinedload(Enrollment.course).joinedload(Course.instructor),
        joinedload(Enrollment.course).joinedload(Course.modules),
        joinedload(Enrollment.course).joinedload(Course.enrollments)
    ).filter(Enrollment.user_id == current_user.id).all()

    attempts = db.query(AssessmentAttempt).filter(
        AssessmentAttempt.user_id == current_user.id,
        AssessmentAttempt.completed_at.isnot(None)
    ).order_by(AssessmentAttempt.completed_at.desc()).limit(10).all()

    total_score = sum(a.score for a in attempts)
    total_points = sum(a.total_points for a in attempts)
    avg_score = (total_score / total_points * 100) if total_points > 0 else 0

    enrolled_resp = []
    for e in enrollments:
        c = e.course
        enrolled_resp.append(EnrollmentResponse(
            id=e.id, user_id=e.user_id, course_id=e.course_id,
            progress=e.progress, enrolled_at=e.enrolled_at,
            course=CourseResponse(
                id=c.id, title=c.title, description=c.description,
                thumbnail=c.thumbnail, difficulty=c.difficulty,
                category=c.category, instructor_id=c.instructor_id,
                is_published=c.is_published, created_at=c.created_at,
                updated_at=c.updated_at, instructor=c.instructor,
                module_count=len(c.modules) if c.modules else 0,
                enrolled_count=len(c.enrollments) if c.enrollments else 0
            )
        ))

    recent = []
    for att in attempts:
        pct = (att.score / att.total_points * 100) if att.total_points > 0 else 0
        recent.append(AttemptResponse(
            id=att.id, user_id=att.user_id, assessment_id=att.assessment_id,
            score=att.score, total_points=att.total_points, passed=att.passed,
            started_at=att.started_at, completed_at=att.completed_at,
            answers=[], percentage=pct
        ))

    return StudentDashboard(
        total_enrolled=len(enrollments),
        completed_courses=0,
        total_assessments_taken=len(attempts),
        average_score=round(avg_score, 1),
        recent_attempts=recent,
        enrolled_courses=enrolled_resp
    )


@router.get("/dashboard/instructor", response_model=InstructorDashboard)
def instructor_dashboard(current_user: User = Depends(get_current_user),
                         db: Session = Depends(get_db)):
    courses = db.query(Course).options(
        joinedload(Course.instructor), joinedload(Course.modules),
        joinedload(Course.enrollments)
    ).filter(Course.instructor_id == current_user.id).all()

    total_students = sum(len(c.enrollments) for c in courses)
    total_assessments = 0
    total_attempts = 0
    total_passed = 0

    for c in courses:
        for m in c.modules:
            for a in m.assessments:
                total_assessments += 1
                attempts = db.query(AssessmentAttempt).filter(
                    AssessmentAttempt.assessment_id == a.id,
                    AssessmentAttempt.completed_at.isnot(None)
                ).all()
                total_attempts += len(attempts)
                total_passed += sum(1 for att in attempts if att.passed)

    avg_pass = (total_passed / total_attempts * 100) if total_attempts > 0 else 0

    courses_resp = []
    for c in courses:
        courses_resp.append(CourseResponse(
            id=c.id, title=c.title, description=c.description,
            thumbnail=c.thumbnail, difficulty=c.difficulty,
            category=c.category, instructor_id=c.instructor_id,
            is_published=c.is_published, created_at=c.created_at,
            updated_at=c.updated_at, instructor=c.instructor,
            module_count=len(c.modules) if c.modules else 0,
            enrolled_count=len(c.enrollments) if c.enrollments else 0
        ))

    return InstructorDashboard(
        total_courses=len(courses),
        total_students=total_students,
        total_assessments=total_assessments,
        total_attempts=total_attempts,
        average_pass_rate=round(avg_pass, 1),
        courses=courses_resp
    )


@router.get("/leaderboard", response_model=List[LeaderboardEntry])
def leaderboard(db: Session = Depends(get_db)):
    # Get all users with completed attempts
    users = db.query(User).all()
    entries = []
    for user in users:
        attempts = db.query(AssessmentAttempt).filter(
            AssessmentAttempt.user_id == user.id,
            AssessmentAttempt.completed_at.isnot(None)
        ).all()
        if not attempts:
            continue
        total_score = sum(a.score for a in attempts)
        total_points = sum(a.total_points for a in attempts)
        avg_pct = (total_score / total_points * 100) if total_points > 0 else 0
        entries.append(LeaderboardEntry(
            rank=0, user_id=user.id, full_name=user.full_name,
            avatar=user.avatar, total_score=total_score,
            assessments_completed=len(attempts),
            average_percentage=round(avg_pct, 1)
        ))

    entries.sort(key=lambda x: x.total_score, reverse=True)
    for i, e in enumerate(entries):
        e.rank = i + 1

    return entries[:20]
