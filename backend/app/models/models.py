from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Text, Float,
    ForeignKey, Enum, JSON, UniqueConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import enum
from app.database import Base


# ==================== ENUMS ====================
class UserRole(str, enum.Enum):
    peserta = "peserta"
    mentor = "mentor"
    asesor = "asesor"
    admin = "admin"
    sertifikasi = "sertifikasi"


class CompetencyLevel(str, enum.Enum):
    level_1 = "1"
    level_2 = "2"
    level_3 = "3"
    level_4 = "4"


class SubmissionStatus(str, enum.Enum):
    draft = "draft"
    submitted = "submitted"
    revision_needed = "revision_needed"
    approved = "approved"
    rejected = "rejected"


class LearningContentType(str, enum.Enum):
    video = "video"
    reading = "reading"
    task = "task"
    forum = "forum"
    benchmark = "benchmark"


class AssessmentStatus(str, enum.Enum):
    not_started = "not_started"
    in_progress = "in_progress"
    completed = "completed"
    reassessment_needed = "reassessment_needed"


class CertificationStatus(str, enum.Enum):
    pending = "pending"
    in_review = "in_review"
    approved = "approved"
    rejected = "rejected"
    issued = "issued"


# ==================== USER MANAGEMENT ====================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="peserta")
    avatar = Column(String(500), nullable=True)
    phone = Column(String(50), nullable=True)
    institution = Column(String(255), nullable=True)
    position = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    mentor_assignments = relationship("MentorAssignment", foreign_keys="MentorAssignment.mentor_id",
                                       back_populates="mentor")
    peserta_assignments = relationship("MentorAssignment", foreign_keys="MentorAssignment.peserta_id",
                                        back_populates="peserta")
    asesor_assignments = relationship("AsesorAssignment", foreign_keys="AsesorAssignment.asesor_id",
                                       back_populates="asesor")
    peserta_asesor_assignments = relationship("AsesorAssignment", foreign_keys="AsesorAssignment.peserta_id",
                                               back_populates="peserta")
    competency_progress = relationship("CompetencyProgress", back_populates="user",
                                        cascade="all, delete-orphan")
    module_progress = relationship("ModuleProgress", back_populates="user",
                                    cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="user", cascade="all, delete-orphan")
    assessment_attempts = relationship("AssessmentAttempt", back_populates="user",
                                        cascade="all, delete-orphan")
    recommendations = relationship("LearningRecommendation", back_populates="user",
                                    cascade="all, delete-orphan")
    certifications = relationship("Certification", back_populates="user",
                                   foreign_keys="Certification.user_id",
                                   cascade="all, delete-orphan")
    forum_posts = relationship("ForumPost", back_populates="author",
                                cascade="all, delete-orphan")
    feedbacks = relationship("Feedback", back_populates="author",
                              cascade="all, delete-orphan")


class MentorAssignment(Base):
    __tablename__ = "mentor_assignments"
    __table_args__ = (UniqueConstraint('mentor_id', 'peserta_id', name='uq_mentor_peserta'),)

    id = Column(Integer, primary_key=True, index=True)
    mentor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    peserta_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_active = Column(Boolean, default=True)

    mentor = relationship("User", foreign_keys=[mentor_id], back_populates="mentor_assignments")
    peserta = relationship("User", foreign_keys=[peserta_id], back_populates="peserta_assignments")


class AsesorAssignment(Base):
    __tablename__ = "asesor_assignments"
    __table_args__ = (UniqueConstraint('asesor_id', 'peserta_id', name='uq_asesor_peserta'),)

    id = Column(Integer, primary_key=True, index=True)
    asesor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    peserta_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_active = Column(Boolean, default=True)

    asesor = relationship("User", foreign_keys=[asesor_id], back_populates="asesor_assignments")
    peserta = relationship("User", foreign_keys=[peserta_id], back_populates="peserta_asesor_assignments")


# ==================== COMPETENCY ENGINE ====================
class CompetencyDomain(Base):
    __tablename__ = "competency_domains"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    order_index = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    indicators = relationship("CompetencyIndicator", back_populates="domain",
                               cascade="all, delete-orphan")
    rubric_levels = relationship("RubricLevel", back_populates="domain",
                                  cascade="all, delete-orphan")
    progress = relationship("CompetencyProgress", back_populates="domain",
                             cascade="all, delete-orphan")
    learning_modules = relationship("LearningModule", back_populates="domain",
                                     cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="domain",
                                cascade="all, delete-orphan")


class CompetencyIndicator(Base):
    __tablename__ = "competency_indicators"

    id = Column(Integer, primary_key=True, index=True)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=False)
    code = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    level = Column(Integer, nullable=False)  # 1-4
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    domain = relationship("CompetencyDomain", back_populates="indicators")


class RubricLevel(Base):
    __tablename__ = "rubric_levels"

    id = Column(Integer, primary_key=True, index=True)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=False)
    level = Column(Integer, nullable=False)  # 1-4
    name = Column(String(100), nullable=False)  # e.g. "Pemula", "Dasar", "Mahir", "Ahli"
    description = Column(Text, nullable=False)
    criteria = Column(JSON, nullable=True)  # list of criteria strings
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    domain = relationship("CompetencyDomain", back_populates="rubric_levels")


class CompetencyProgress(Base):
    __tablename__ = "competency_progress"
    __table_args__ = (UniqueConstraint('user_id', 'domain_id', name='uq_user_domain'),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=False)
    current_level = Column(Integer, default=0)  # 0 = belum asesmen, 1-4
    target_level = Column(Integer, default=4)
    last_assessed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="competency_progress")
    domain = relationship("CompetencyDomain", back_populates="progress")


# ==================== LEARNING ENGINE ====================
class LearningModule(Base):
    __tablename__ = "learning_modules"

    id = Column(Integer, primary_key=True, index=True)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    thumbnail = Column(String(500), nullable=True)
    target_level = Column(Integer, nullable=True)  # which level this helps achieve
    is_remediation = Column(Boolean, default=False)
    is_published = Column(Boolean, default=True)
    order_index = Column(Integer, default=0)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    domain = relationship("CompetencyDomain", back_populates="learning_modules")
    contents = relationship("LearningContent", back_populates="module",
                             cascade="all, delete-orphan", order_by="LearningContent.order_index")
    progress = relationship("ModuleProgress", back_populates="module",
                             cascade="all, delete-orphan")
    task_templates = relationship("TaskTemplate", back_populates="module",
                                   cascade="all, delete-orphan")
    forum_threads = relationship("ForumThread", back_populates="module",
                                  cascade="all, delete-orphan")


class LearningContent(Base):
    __tablename__ = "learning_contents"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("learning_modules.id"), nullable=False)
    content_type = Column(String(50), nullable=False)  # video, reading, benchmark
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    content_url = Column(String(500), nullable=True)   # file path or URL
    content_text = Column(Text, nullable=True)          # inline text content
    duration_minutes = Column(Integer, nullable=True)   # for videos
    order_index = Column(Integer, default=0)
    is_published = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    module = relationship("LearningModule", back_populates="contents")


class TaskTemplate(Base):
    __tablename__ = "task_templates"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("learning_modules.id"), nullable=False)
    title = Column(String(500), nullable=False)
    instructions = Column(Text, nullable=False)
    template_file = Column(String(500), nullable=True)
    allowed_file_types = Column(JSON, nullable=True)  # ["pdf", "docx", "jpg"]
    max_file_size_mb = Column(Integer, default=10)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    module = relationship("LearningModule", back_populates="task_templates")


class ModuleProgress(Base):
    __tablename__ = "module_progress"
    __table_args__ = (UniqueConstraint('user_id', 'module_id', name='uq_user_module'),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    module_id = Column(Integer, ForeignKey("learning_modules.id"), nullable=False)
    progress_percent = Column(Float, default=0.0)
    is_completed = Column(Boolean, default=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    content_progress = Column(JSON, nullable=True)  # {content_id: True/False}

    user = relationship("User", back_populates="module_progress")
    module = relationship("LearningModule", back_populates="progress")


# ==================== FORUM ====================
class ForumThread(Base):
    __tablename__ = "forum_threads"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("learning_modules.id"), nullable=True)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=True)
    title = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_pinned = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    module = relationship("LearningModule", back_populates="forum_threads")
    posts = relationship("ForumPost", back_populates="thread", cascade="all, delete-orphan")
    author = relationship("User")


class ForumPost(Base):
    __tablename__ = "forum_posts"

    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(Integer, ForeignKey("forum_threads.id"), nullable=False)
    body = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    thread = relationship("ForumThread", back_populates="posts")
    author = relationship("User", back_populates="forum_posts")


# ==================== SUBMISSION ENGINE ====================
class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=False)
    indicator_id = Column(Integer, ForeignKey("competency_indicators.id"), nullable=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="draft")
    version = Column(Integer, default=1)
    claimed_level = Column(Integer, nullable=True)  # level peserta klaim
    validated_level = Column(Integer, nullable=True)  # level yang divalidasi asesor
    submitted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="submissions")
    domain = relationship("CompetencyDomain")
    indicator = relationship("CompetencyIndicator")
    artifacts = relationship("SubmissionArtifact", back_populates="submission",
                              cascade="all, delete-orphan")
    comments = relationship("Feedback", back_populates="submission",
                             cascade="all, delete-orphan")
    revisions = relationship("SubmissionVersion", back_populates="submission",
                              cascade="all, delete-orphan")


class SubmissionArtifact(Base):
    __tablename__ = "submission_artifacts"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    filename = Column(String(500), nullable=False)
    original_filename = Column(String(500), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=True)
    mime_type = Column(String(100), nullable=True)
    version = Column(Integer, default=1)
    uploaded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    submission = relationship("Submission", back_populates="artifacts")


class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    comment = Column(Text, nullable=False)
    comment_type = Column(String(50), default="general")  # general, revision_request, approval
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    submission = relationship("Submission", back_populates="comments")
    author = relationship("User", back_populates="feedbacks")


class SubmissionVersion(Base):
    __tablename__ = "submission_versions"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    revision_number = Column(Integer, nullable=False)
    status_before = Column(String(50), nullable=True)
    status_after = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    revised_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    revised_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    submission = relationship("Submission", back_populates="revisions")
    reviser = relationship("User")


# ==================== ASSESSMENT ENGINE ====================
class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    assessment_type = Column(String(50), default="diagnostic")  # diagnostic, formative, summative
    time_limit_minutes = Column(Integer, default=60)
    passing_score = Column(Integer, default=70)
    target_level = Column(Integer, nullable=True)
    is_published = Column(Boolean, default=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    domain = relationship("CompetencyDomain", back_populates="assessments")
    questions = relationship("Question", back_populates="assessment",
                              cascade="all, delete-orphan", order_by="Question.order_index")
    attempts = relationship("AssessmentAttempt", back_populates="assessment",
                             cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50), default="multiple_choice")
    points = Column(Integer, default=10)
    order_index = Column(Integer, default=0)
    difficulty_level = Column(Integer, default=1)  # 1-4 matching rubric
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    assessment = relationship("Assessment", back_populates="questions")
    options = relationship("Option", back_populates="question", cascade="all, delete-orphan")


class Option(Base):
    __tablename__ = "options"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    option_text = Column(Text, nullable=False)
    is_correct = Column(Boolean, default=False)

    question = relationship("Question", back_populates="options")


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=True)
    score = Column(Integer, default=0)
    total_points = Column(Integer, default=0)
    percentage = Column(Float, default=0.0)
    achieved_level = Column(Integer, nullable=True)  # computed level based on score
    passed = Column(Boolean, default=False)
    status = Column(String(50), default="in_progress")
    started_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="assessment_attempts")
    assessment = relationship("Assessment", back_populates="attempts")
    answers = relationship("AttemptAnswer", back_populates="attempt",
                            cascade="all, delete-orphan")


class AttemptAnswer(Base):
    __tablename__ = "attempt_answers"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("assessment_attempts.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    selected_option_id = Column(Integer, ForeignKey("options.id"), nullable=True)
    is_correct = Column(Boolean, default=False)

    attempt = relationship("AssessmentAttempt", back_populates="answers")
    question = relationship("Question")
    selected_option = relationship("Option")


# ==================== ADAPTIVE ASSESSMENT ENGINE ====================
class LearningRecommendation(Base):
    __tablename__ = "learning_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=True)
    module_id = Column(Integer, ForeignKey("learning_modules.id"), nullable=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=True)
    recommendation_type = Column(String(50), nullable=False)
    # types: remediation, reassessment, evidence_revision, module_study
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(Integer, default=1)  # 1=high, 2=medium, 3=low
    is_completed = Column(Boolean, default=False)
    triggered_by = Column(String(100), nullable=True)  # what triggered this recommendation
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="recommendations")
    domain = relationship("CompetencyDomain")
    module = relationship("LearningModule")
    assessment = relationship("Assessment")


# ==================== CERTIFICATION ENGINE ====================
class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(50), default="pending")
    application_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    review_date = Column(DateTime, nullable=True)
    issue_date = Column(DateTime, nullable=True)
    expiry_date = Column(DateTime, nullable=True)
    certificate_number = Column(String(100), unique=True, nullable=True)
    certificate_url = Column(String(500), nullable=True)
    badge_url = Column(String(500), nullable=True)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    notes = Column(Text, nullable=True)
    min_level_required = Column(Integer, default=3)
    submission_completeness = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="certifications",
                         foreign_keys=[user_id])
    reviewer = relationship("User", foreign_keys=[reviewed_by])
    panel_decisions = relationship("CertificationPanelDecision", back_populates="certification",
                                    cascade="all, delete-orphan")


class CertificationPanelDecision(Base):
    __tablename__ = "certification_panel_decisions"

    id = Column(Integer, primary_key=True, index=True)
    certification_id = Column(Integer, ForeignKey("certifications.id"), nullable=False)
    panelist_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    decision = Column(String(50), nullable=False)  # approved, rejected, needs_more_evidence
    domain_id = Column(Integer, ForeignKey("competency_domains.id"), nullable=True)
    notes = Column(Text, nullable=True)
    decided_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    certification = relationship("Certification", back_populates="panel_decisions")
    panelist = relationship("User")
    domain = relationship("CompetencyDomain")
