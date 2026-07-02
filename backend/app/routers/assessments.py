from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
from app.database import get_db
from app.models.models import (
    User, Assessment, Question, Option, AssessmentAttempt, AttemptAnswer,
    CompetencyProgress, LearningRecommendation, LearningModule
)
from app.schemas.schemas import (
    AssessmentCreate, AssessmentResponse, QuestionCreate,
    QuestionResponse, OptionResponse, QuestionStudentResponse, OptionStudentResponse,
    AttemptSubmit, AttemptResponse, AttemptAnswerResponse, RecommendationResponse,
    CompetencyDomainResponse, CompetencyIndicatorResponse, RubricLevelResponse
)
from app.utils.auth import get_current_user, require_role
from app.models.models import CompetencyDomain
from app.utils.cadd_rules import evaluate_and_update_cadd_rules

router = APIRouter(prefix="/api/assessment", tags=["Adaptive Assessment Engine"])


def compute_level_from_percentage(percentage: float) -> int:
    """Map score percentage to competency level 1-4"""
    if percentage >= 90:
        return 4
    elif percentage >= 75:
        return 3
    elif percentage >= 60:
        return 2
    elif percentage >= 40:
        return 1
    return 0


def build_assessment_response(a: Assessment) -> AssessmentResponse:
    questions = []
    for q in (a.questions or []):
        options = [OptionResponse.model_validate(o) for o in (q.options or [])]
        questions.append(QuestionResponse(
            id=q.id, question_text=q.question_text, question_type=q.question_type,
            points=q.points, order_index=q.order_index,
            difficulty_level=q.difficulty_level, options=options
        ))
    return AssessmentResponse(
        id=a.id, domain_id=a.domain_id, title=a.title, description=a.description,
        assessment_type=a.assessment_type, time_limit_minutes=a.time_limit_minutes,
        passing_score=a.passing_score, target_level=a.target_level,
        is_published=a.is_published, created_at=a.created_at,
        question_count=len(questions), questions=questions
    )


# ==================== ASSESSMENT CRUD ====================
@router.get("/", response_model=List[AssessmentResponse])
def list_assessments(
    domain_id: Optional[int] = None,
    assessment_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Assessment).filter(Assessment.is_published == True)
    if domain_id:
        q = q.filter(Assessment.domain_id == domain_id)
    if assessment_type:
        q = q.filter(Assessment.assessment_type == assessment_type)
    return [build_assessment_response(a) for a in q.all()]


@router.post("/", response_model=AssessmentResponse)
def create_assessment(
    data: AssessmentCreate,
    current_user: User = Depends(require_role("admin", "asesor")),
    db: Session = Depends(get_db)
):
    assessment = Assessment(
        domain_id=data.domain_id, title=data.title, description=data.description,
        assessment_type=data.assessment_type, time_limit_minutes=data.time_limit_minutes,
        passing_score=data.passing_score, target_level=data.target_level,
        created_by=current_user.id
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    for q_data in data.questions:
        question = Question(
            assessment_id=assessment.id, question_text=q_data.question_text,
            question_type=q_data.question_type, points=q_data.points,
            order_index=q_data.order_index, difficulty_level=q_data.difficulty_level
        )
        db.add(question)
        db.commit()
        db.refresh(question)
        for o_data in q_data.options:
            option = Option(question_id=question.id, option_text=o_data.option_text,
                            is_correct=o_data.is_correct)
            db.add(option)
        db.commit()

    db.refresh(assessment)
    return build_assessment_response(assessment)


@router.get("/{assessment_id}", response_model=AssessmentResponse)
def get_assessment(assessment_id: int, db: Session = Depends(get_db)):
    a = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Asesmen tidak ditemukan")
    return build_assessment_response(a)


@router.delete("/{assessment_id}")
def delete_assessment(
    assessment_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    a = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Asesmen tidak ditemukan")
    db.delete(a)
    db.commit()
    return {"message": "Asesmen berhasil dihapus"}


# ==================== TAKE ASSESSMENT ====================
@router.post("/{assessment_id}/start")
def start_assessment(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    a = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Asesmen tidak ditemukan")

    # Create attempt
    attempt = AssessmentAttempt(
        user_id=current_user.id,
        assessment_id=assessment_id,
        domain_id=a.domain_id,
        status="in_progress"
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # Return questions without answers
    questions = []
    for q in a.questions:
        options = [OptionStudentResponse(id=o.id, option_text=o.option_text) for o in q.options]
        questions.append(QuestionStudentResponse(
            id=q.id, question_text=q.question_text, question_type=q.question_type,
            points=q.points, order_index=q.order_index, options=options
        ))

    return {
        "attempt_id": attempt.id,
        "assessment": {
            "id": a.id, "title": a.title, "description": a.description,
            "time_limit_minutes": a.time_limit_minutes,
            "passing_score": a.passing_score, "questions": questions
        }
    }


@router.post("/attempts/{attempt_id}/submit", response_model=AttemptResponse)
def submit_attempt(
    attempt_id: int,
    data: AttemptSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    attempt = db.query(AssessmentAttempt).filter(
        AssessmentAttempt.id == attempt_id,
        AssessmentAttempt.user_id == current_user.id
    ).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt tidak ditemukan")
    if attempt.completed_at:
        raise HTTPException(status_code=400, detail="Attempt sudah selesai")

    total_points = 0
    earned_points = 0
    for ans in data.answers:
        question = db.query(Question).filter(Question.id == ans.question_id).first()
        if not question:
            continue
        total_points += question.points
        selected_option = None
        is_correct = False
        if ans.selected_option_id:
            selected_option = db.query(Option).filter(Option.id == ans.selected_option_id).first()
            is_correct = selected_option.is_correct if selected_option else False
        if is_correct:
            earned_points += question.points

        answer = AttemptAnswer(
            attempt_id=attempt_id, question_id=ans.question_id,
            selected_option_id=ans.selected_option_id, is_correct=is_correct
        )
        db.add(answer)

    assessment = db.query(Assessment).filter(Assessment.id == attempt.assessment_id).first()
    percentage = (earned_points / total_points * 100) if total_points > 0 else 0
    achieved_level = compute_level_from_percentage(percentage)

    attempt.score = earned_points
    attempt.total_points = total_points
    attempt.percentage = percentage
    attempt.achieved_level = achieved_level
    attempt.passed = percentage >= assessment.passing_score
    attempt.status = "completed"
    attempt.completed_at = datetime.now(timezone.utc)
    db.commit()

    # ==================== ADAPTIVE ENGINE ====================
    # Update competency progress
    if attempt.domain_id:
        progress = db.query(CompetencyProgress).filter(
            CompetencyProgress.user_id == current_user.id,
            CompetencyProgress.domain_id == attempt.domain_id
        ).first()
        if progress:
            if achieved_level > progress.current_level:
                progress.current_level = achieved_level
            progress.last_assessed_at = datetime.now(timezone.utc)
        else:
            progress = CompetencyProgress(
                user_id=current_user.id, domain_id=attempt.domain_id,
                current_level=achieved_level,
                last_assessed_at=datetime.now(timezone.utc)
            )
            db.add(progress)
        db.commit()

        # Generate recommendations based on CADD rules
        try:
            evaluate_and_update_cadd_rules(current_user.id, db)
        except Exception as e:
            print(f"Error executing CADD rules: {e}")
            _generate_recommendations(current_user.id, attempt, assessment, achieved_level, percentage, db)

    db.refresh(attempt)
    answers_resp = [
        AttemptAnswerResponse(
            id=a.id, question_id=a.question_id,
            selected_option_id=a.selected_option_id, is_correct=a.is_correct
        ) for a in attempt.answers
    ]
    return AttemptResponse(
        id=attempt.id, user_id=attempt.user_id, assessment_id=attempt.assessment_id,
        domain_id=attempt.domain_id, score=attempt.score, total_points=attempt.total_points,
        percentage=attempt.percentage, achieved_level=attempt.achieved_level,
        passed=attempt.passed, status=attempt.status,
        started_at=attempt.started_at, completed_at=attempt.completed_at,
        answers=answers_resp
    )


def _generate_recommendations(user_id: int, attempt: AssessmentAttempt, assessment: Assessment,
                                achieved_level: int, percentage: float, db: Session):
    """Adaptive engine: generate learning recommendations based on assessment results"""
    # Remove old pending recommendations for same domain
    old_recs = db.query(LearningRecommendation).filter(
        LearningRecommendation.user_id == user_id,
        LearningRecommendation.domain_id == assessment.domain_id,
        LearningRecommendation.is_completed == False
    ).all()
    for old in old_recs:
        db.delete(old)
    db.commit()

    if not attempt.passed:
        # Failed: recommend remediation modules
        remediation_modules = db.query(LearningModule).filter(
            LearningModule.domain_id == assessment.domain_id,
            LearningModule.is_remediation == True,
            LearningModule.is_published == True
        ).all()

        for module in remediation_modules:
            rec = LearningRecommendation(
                user_id=user_id,
                domain_id=assessment.domain_id,
                module_id=module.id,
                recommendation_type="remediation",
                title=f"Pelajari Materi Remediasi: {module.title}",
                description=f"Berdasarkan hasil asesmen (skor {percentage:.1f}%), disarankan untuk mempelajari modul ini untuk meningkatkan kompetensi.",
                priority=1,
                triggered_by=f"assessment_{attempt.assessment_id}_failed"
            )
            db.add(rec)

        # Recommend reassessment
        rec = LearningRecommendation(
            user_id=user_id,
            domain_id=assessment.domain_id,
            assessment_id=assessment.id,
            recommendation_type="reassessment",
            title=f"Asesmen Ulang: {assessment.title}",
            description=f"Setelah mempelajari materi remediasi, lakukan asesmen ulang.",
            priority=2,
            triggered_by=f"assessment_{attempt.assessment_id}_failed"
        )
        db.add(rec)

    else:
        # Passed but may need higher level study
        if achieved_level < 4:
            next_level_modules = db.query(LearningModule).filter(
                LearningModule.domain_id == assessment.domain_id,
                LearningModule.target_level == achieved_level + 1,
                LearningModule.is_published == True
            ).all()

            for module in next_level_modules[:3]:
                rec = LearningRecommendation(
                    user_id=user_id,
                    domain_id=assessment.domain_id,
                    module_id=module.id,
                    recommendation_type="module_study",
                    title=f"Tingkatkan Kompetensi: {module.title}",
                    description=f"Anda telah mencapai Level {achieved_level}. Pelajari modul ini untuk mencapai Level {achieved_level + 1}.",
                    priority=2,
                    triggered_by=f"assessment_{attempt.assessment_id}_passed"
                )
                db.add(rec)

    db.commit()


# ==================== RESULTS & HISTORY ====================
@router.get("/attempts/me", response_model=List[AttemptResponse])
def my_attempts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    attempts = db.query(AssessmentAttempt).filter(
        AssessmentAttempt.user_id == current_user.id
    ).order_by(AssessmentAttempt.started_at.desc()).all()
    result = []
    for att in attempts:
        result.append(AttemptResponse(
            id=att.id, user_id=att.user_id, assessment_id=att.assessment_id,
            domain_id=att.domain_id, score=att.score, total_points=att.total_points,
            percentage=att.percentage, achieved_level=att.achieved_level,
            passed=att.passed, status=att.status,
            started_at=att.started_at, completed_at=att.completed_at, answers=[]
        ))
    return result


@router.get("/attempts/{attempt_id}", response_model=AttemptResponse)
def get_attempt(
    attempt_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    attempt = db.query(AssessmentAttempt).filter(AssessmentAttempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt tidak ditemukan")
    if attempt.user_id != current_user.id and current_user.role not in ("admin", "asesor"):
        raise HTTPException(status_code=403, detail="Tidak diizinkan")

    answers_resp = []
    for a in attempt.answers:
        q = db.query(Question).filter(Question.id == a.question_id).first()
        q_resp = None
        if q:
            opts = [OptionResponse.model_validate(o) for o in q.options]
            q_resp = QuestionResponse(
                id=q.id, question_text=q.question_text, question_type=q.question_type,
                points=q.points, order_index=q.order_index,
                difficulty_level=q.difficulty_level, options=opts
            )
        sel_opt = None
        if a.selected_option:
            sel_opt = OptionResponse.model_validate(a.selected_option)
        answers_resp.append(AttemptAnswerResponse(
            id=a.id, question_id=a.question_id, selected_option_id=a.selected_option_id,
            is_correct=a.is_correct, question=q_resp, selected_option=sel_opt
        ))

    return AttemptResponse(
        id=attempt.id, user_id=attempt.user_id, assessment_id=attempt.assessment_id,
        domain_id=attempt.domain_id, score=attempt.score, total_points=attempt.total_points,
        percentage=attempt.percentage, achieved_level=attempt.achieved_level,
        passed=attempt.passed, status=attempt.status,
        started_at=attempt.started_at, completed_at=attempt.completed_at,
        answers=answers_resp
    )


# ==================== RECOMMENDATIONS ====================
@router.get("/recommendations/me", response_model=List[RecommendationResponse])
def get_my_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    recs = db.query(LearningRecommendation).filter(
        LearningRecommendation.user_id == current_user.id
    ).order_by(
        LearningRecommendation.priority,
        LearningRecommendation.created_at.desc()
    ).all()
    result = []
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
        result.append(RecommendationResponse(
            id=r.id, user_id=r.user_id, domain_id=r.domain_id,
            module_id=r.module_id, assessment_id=r.assessment_id,
            recommendation_type=r.recommendation_type, title=r.title,
            description=r.description, priority=r.priority,
            is_completed=r.is_completed, triggered_by=r.triggered_by,
            created_at=r.created_at, completed_at=r.completed_at, domain=domain
        ))
    return result


@router.put("/recommendations/{rec_id}/complete")
def complete_recommendation(
    rec_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rec = db.query(LearningRecommendation).filter(
        LearningRecommendation.id == rec_id,
        LearningRecommendation.user_id == current_user.id
    ).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Rekomendasi tidak ditemukan")
    rec.is_completed = True
    rec.completed_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Rekomendasi ditandai selesai"}
