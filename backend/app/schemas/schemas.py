from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Any, Dict
from datetime import datetime


# ==================== USER SCHEMAS ====================
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: str = "peserta"
    phone: Optional[str] = None
    institution: Optional[str] = None
    position: Optional[str] = None

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):
        allowed = {"peserta", "mentor", "asesor", "admin", "sertifikasi"}
        if v not in allowed:
            raise ValueError(f"Role must be one of {allowed}")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    institution: Optional[str] = None
    position: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    avatar: Optional[str] = None
    phone: Optional[str] = None
    institution: Optional[str] = None
    position: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class MentorAssignmentCreate(BaseModel):
    mentor_id: int
    peserta_id: int


class AsesorAssignmentCreate(BaseModel):
    asesor_id: int
    peserta_id: int


class AssignmentResponse(BaseModel):
    id: int
    mentor_id: Optional[int] = None
    peserta_id: int
    asesor_id: Optional[int] = None
    assigned_at: datetime
    is_active: bool
    mentor: Optional[UserResponse] = None
    peserta: Optional[UserResponse] = None
    asesor: Optional[UserResponse] = None

    model_config = {"from_attributes": True}


# ==================== COMPETENCY SCHEMAS ====================
class CompetencyIndicatorCreate(BaseModel):
    code: str
    description: str
    level: int
    order_index: int = 0


class CompetencyIndicatorResponse(BaseModel):
    id: int
    domain_id: int
    code: str
    description: str
    level: int
    order_index: int

    model_config = {"from_attributes": True}


class RubricLevelCreate(BaseModel):
    level: int
    name: str
    description: str
    criteria: Optional[List[str]] = None


class RubricLevelResponse(BaseModel):
    id: int
    domain_id: int
    level: int
    name: str
    description: str
    criteria: Optional[List[str]] = None

    model_config = {"from_attributes": True}


class CompetencyDomainCreate(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    order_index: int = 0


class CompetencyDomainResponse(BaseModel):
    id: int
    code: str
    name: str
    description: Optional[str] = None
    order_index: int
    is_active: bool
    created_at: datetime
    indicators: List[CompetencyIndicatorResponse] = []
    rubric_levels: List[RubricLevelResponse] = []

    model_config = {"from_attributes": True}


class CompetencyProgressResponse(BaseModel):
    id: int
    user_id: int
    domain_id: int
    current_level: int
    target_level: int
    last_assessed_at: Optional[datetime] = None
    domain: Optional[CompetencyDomainResponse] = None

    model_config = {"from_attributes": True}


# ==================== LEARNING ENGINE SCHEMAS ====================
class LearningContentCreate(BaseModel):
    content_type: str  # video, reading, benchmark
    title: str
    description: Optional[str] = None
    content_url: Optional[str] = None
    content_text: Optional[str] = None
    duration_minutes: Optional[int] = None
    order_index: int = 0


class LearningContentResponse(BaseModel):
    id: int
    module_id: int
    content_type: str
    title: str
    description: Optional[str] = None
    content_url: Optional[str] = None
    content_text: Optional[str] = None
    duration_minutes: Optional[int] = None
    order_index: int
    is_published: bool

    model_config = {"from_attributes": True}


class TaskTemplateCreate(BaseModel):
    title: str
    instructions: str
    allowed_file_types: Optional[List[str]] = None
    max_file_size_mb: int = 10


class TaskTemplateResponse(BaseModel):
    id: int
    module_id: int
    title: str
    instructions: str
    template_file: Optional[str] = None
    allowed_file_types: Optional[List[str]] = None
    max_file_size_mb: int

    model_config = {"from_attributes": True}


class LearningModuleCreate(BaseModel):
    title: str
    description: Optional[str] = None
    domain_id: Optional[int] = None
    target_level: Optional[int] = None
    is_remediation: bool = False
    order_index: int = 0


class LearningModuleResponse(BaseModel):
    id: int
    domain_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    thumbnail: Optional[str] = None
    target_level: Optional[int] = None
    is_remediation: bool
    is_published: bool
    order_index: int
    created_at: datetime
    contents: List[LearningContentResponse] = []
    task_templates: List[TaskTemplateResponse] = []

    model_config = {"from_attributes": True}


class ModuleProgressResponse(BaseModel):
    id: int
    user_id: int
    module_id: int
    progress_percent: float
    is_completed: bool
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    content_progress: Optional[Dict[str, Any]] = None
    module: Optional[LearningModuleResponse] = None

    model_config = {"from_attributes": True}


# ==================== FORUM SCHEMAS ====================
class ForumThreadCreate(BaseModel):
    title: str
    body: str
    module_id: Optional[int] = None
    domain_id: Optional[int] = None


class ForumPostCreate(BaseModel):
    body: str


class ForumPostResponse(BaseModel):
    id: int
    thread_id: int
    body: str
    author_id: int
    created_at: datetime
    author: Optional[UserResponse] = None

    model_config = {"from_attributes": True}


class ForumThreadResponse(BaseModel):
    id: int
    module_id: Optional[int] = None
    domain_id: Optional[int] = None
    title: str
    body: str
    author_id: int
    is_pinned: bool
    created_at: datetime
    author: Optional[UserResponse] = None
    posts: List[ForumPostResponse] = []

    model_config = {"from_attributes": True}


# ==================== SUBMISSION SCHEMAS ====================
class SubmissionCreate(BaseModel):
    domain_id: int
    indicator_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    claimed_level: Optional[int] = None


class SubmissionUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    claimed_level: Optional[int] = None


class FeedbackCreate(BaseModel):
    comment: str
    comment_type: str = "general"  # general, revision_request, approval


class SubmissionArtifactResponse(BaseModel):
    id: int
    submission_id: int
    filename: str
    original_filename: str
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    version: int
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class FeedbackResponse(BaseModel):
    id: int
    submission_id: int
    author_id: int
    comment: str
    comment_type: str
    created_at: datetime
    author: Optional[UserResponse] = None

    model_config = {"from_attributes": True}


class SubmissionVersionResponse(BaseModel):
    id: int
    submission_id: int
    revision_number: int
    status_before: Optional[str] = None
    status_after: Optional[str] = None
    notes: Optional[str] = None
    revised_at: datetime

    model_config = {"from_attributes": True}


class SubmissionResponse(BaseModel):
    id: int
    user_id: int
    domain_id: int
    indicator_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    status: str
    version: int
    claimed_level: Optional[int] = None
    validated_level: Optional[int] = None
    submitted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    artifacts: List[SubmissionArtifactResponse] = []
    comments: List[FeedbackResponse] = []
    revisions: List[SubmissionVersionResponse] = []
    domain: Optional["CompetencyDomainResponse"] = None
    user: Optional[UserResponse] = None

    model_config = {"from_attributes": True}


# ==================== ASSESSMENT SCHEMAS ====================
class OptionCreate(BaseModel):
    option_text: str
    is_correct: bool = False


class QuestionCreate(BaseModel):
    question_text: str
    question_type: str = "multiple_choice"
    points: int = 10
    order_index: int = 0
    difficulty_level: int = 1
    options: List[OptionCreate] = []


class AssessmentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    domain_id: Optional[int] = None
    assessment_type: str = "diagnostic"
    time_limit_minutes: int = 60
    passing_score: int = 70
    target_level: Optional[int] = None
    questions: List[QuestionCreate] = []


class OptionResponse(BaseModel):
    id: int
    option_text: str
    is_correct: bool = False

    model_config = {"from_attributes": True}


class OptionStudentResponse(BaseModel):
    id: int
    option_text: str

    model_config = {"from_attributes": True}


class QuestionResponse(BaseModel):
    id: int
    question_text: str
    question_type: str
    points: int
    order_index: int
    difficulty_level: int = 1
    options: List[OptionResponse] = []

    model_config = {"from_attributes": True}


class QuestionStudentResponse(BaseModel):
    id: int
    question_text: str
    question_type: str
    points: int
    order_index: int
    options: List[OptionStudentResponse] = []

    model_config = {"from_attributes": True}


class AssessmentResponse(BaseModel):
    id: int
    domain_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    assessment_type: str
    time_limit_minutes: int
    passing_score: int
    target_level: Optional[int] = None
    is_published: bool
    created_at: datetime
    question_count: int = 0
    questions: List[QuestionResponse] = []

    model_config = {"from_attributes": True}


class AnswerSubmit(BaseModel):
    question_id: int
    selected_option_id: Optional[int] = None


class AttemptSubmit(BaseModel):
    answers: List[AnswerSubmit]


class AttemptAnswerResponse(BaseModel):
    id: int
    question_id: int
    selected_option_id: Optional[int] = None
    is_correct: bool
    question: Optional[QuestionResponse] = None
    selected_option: Optional[OptionResponse] = None

    model_config = {"from_attributes": True}


class AttemptResponse(BaseModel):
    id: int
    user_id: int
    assessment_id: int
    domain_id: Optional[int] = None
    score: int
    total_points: int
    percentage: float
    achieved_level: Optional[int] = None
    passed: bool
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    answers: List[AttemptAnswerResponse] = []

    model_config = {"from_attributes": True}


# ==================== RECOMMENDATION SCHEMAS ====================
class RecommendationResponse(BaseModel):
    id: int
    user_id: int
    domain_id: Optional[int] = None
    module_id: Optional[int] = None
    assessment_id: Optional[int] = None
    recommendation_type: str
    title: str
    description: Optional[str] = None
    priority: int
    is_completed: bool
    triggered_by: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    domain: Optional[CompetencyDomainResponse] = None

    model_config = {"from_attributes": True}


# ==================== CERTIFICATION SCHEMAS ====================
class CertificationCreate(BaseModel):
    min_level_required: int = 3


class CertificationPanelDecisionCreate(BaseModel):
    decision: str  # approved, rejected, needs_more_evidence
    domain_id: Optional[int] = None
    notes: Optional[str] = None


class CertificationPanelDecisionResponse(BaseModel):
    id: int
    certification_id: int
    panelist_id: int
    decision: str
    domain_id: Optional[int] = None
    notes: Optional[str] = None
    decided_at: datetime
    panelist: Optional[UserResponse] = None

    model_config = {"from_attributes": True}


class CertificationResponse(BaseModel):
    id: int
    user_id: int
    status: str
    application_date: datetime
    review_date: Optional[datetime] = None
    issue_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    certificate_number: Optional[str] = None
    certificate_url: Optional[str] = None
    badge_url: Optional[str] = None
    notes: Optional[str] = None
    min_level_required: int
    submission_completeness: float
    created_at: datetime
    user: Optional[UserResponse] = None
    panel_decisions: List[CertificationPanelDecisionResponse] = []

    model_config = {"from_attributes": True}


# ==================== ANALYTICS SCHEMAS ====================
class DomainAnalyticsResponse(BaseModel):
    domain_id: int
    domain_name: str
    domain_code: str
    current_level: int
    target_level: int
    submission_count: int
    approved_submission_count: int
    last_assessed_at: Optional[datetime] = None
    is_weak: bool = False


class UserAnalyticsResponse(BaseModel):
    user_id: int
    user_name: str
    total_domains: int
    modules_completed: int
    modules_total: int
    submissions_submitted: int
    submissions_approved: int
    average_level: float
    certification_ready: bool
    domain_analytics: List[DomainAnalyticsResponse] = []
    recent_recommendations: List[RecommendationResponse] = []
