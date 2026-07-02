from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
import os, uuid, shutil
from app.database import get_db
from app.models.models import User, LearningModule, LearningContent, TaskTemplate, ModuleProgress, ForumThread, ForumPost
from app.schemas.schemas import (
    LearningModuleCreate, LearningModuleResponse,
    LearningContentCreate, LearningContentResponse,
    TaskTemplateCreate, TaskTemplateResponse,
    ModuleProgressResponse, ForumThreadCreate, ForumThreadResponse,
    ForumPostCreate, ForumPostResponse, UserResponse
)
from app.utils.auth import get_current_user, require_role
from app.config import get_settings

settings = get_settings()

router = APIRouter(prefix="/api/learning", tags=["Learning Engine"])


def build_module_response(module: LearningModule) -> LearningModuleResponse:
    contents = [LearningContentResponse.model_validate(c) for c in (module.contents or [])]
    tasks = [TaskTemplateResponse.model_validate(t) for t in (module.task_templates or [])]
    return LearningModuleResponse(
        id=module.id, domain_id=module.domain_id, title=module.title,
        description=module.description, thumbnail=module.thumbnail,
        target_level=module.target_level, is_remediation=module.is_remediation,
        is_published=module.is_published, order_index=module.order_index,
        created_at=module.created_at, contents=contents, task_templates=tasks
    )


# ==================== MODULES ====================
@router.get("/modules", response_model=List[LearningModuleResponse])
def list_modules(
    domain_id: Optional[int] = None,
    is_remediation: Optional[bool] = None,
    is_published: Optional[bool] = True,
    db: Session = Depends(get_db)
):
    q = db.query(LearningModule)
    if domain_id:
        q = q.filter(LearningModule.domain_id == domain_id)
    if is_remediation is not None:
        q = q.filter(LearningModule.is_remediation == is_remediation)
    if is_published is not None:
        q = q.filter(LearningModule.is_published == is_published)
    modules = q.order_by(LearningModule.order_index).all()
    return [build_module_response(m) for m in modules]


@router.post("/modules", response_model=LearningModuleResponse)
def create_module(
    data: LearningModuleCreate,
    current_user: User = Depends(require_role("admin", "mentor")),
    db: Session = Depends(get_db)
):
    module = LearningModule(**data.model_dump(), created_by=current_user.id)
    db.add(module)
    db.commit()
    db.refresh(module)
    return build_module_response(module)


@router.get("/modules/{module_id}", response_model=LearningModuleResponse)
def get_module(module_id: int, db: Session = Depends(get_db)):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")
    return build_module_response(module)


@router.put("/modules/{module_id}", response_model=LearningModuleResponse)
def update_module(
    module_id: int, data: LearningModuleCreate,
    current_user: User = Depends(require_role("admin", "mentor")),
    db: Session = Depends(get_db)
):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")
    for k, v in data.model_dump().items():
        setattr(module, k, v)
    db.commit()
    db.refresh(module)
    return build_module_response(module)


@router.delete("/modules/{module_id}")
def delete_module(
    module_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")
    db.delete(module)
    db.commit()
    return {"message": "Modul berhasil dihapus"}


# ==================== MODULE THUMBNAIL UPLOAD ====================
@router.post("/modules/{module_id}/thumbnail")
async def upload_thumbnail(
    module_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("admin", "mentor")),
    db: Session = Depends(get_db)
):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")

    allowed_types = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Format file tidak didukung")

    upload_dir = os.path.join(settings.UPLOAD_DIR, "thumbnails")
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = os.path.join(upload_dir, filename)
    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)

    module.thumbnail = f"/uploads/thumbnails/{filename}"
    db.commit()
    return {"thumbnail_url": module.thumbnail}


# ==================== CONTENTS ====================
@router.post("/modules/{module_id}/contents", response_model=LearningContentResponse)
def add_content(
    module_id: int, data: LearningContentCreate,
    current_user: User = Depends(require_role("admin", "mentor")),
    db: Session = Depends(get_db)
):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")
    content = LearningContent(module_id=module_id, **data.model_dump())
    db.add(content)
    db.commit()
    db.refresh(content)
    return LearningContentResponse.model_validate(content)


@router.post("/modules/{module_id}/upload-content")
async def upload_content_file(
    module_id: int,
    title: str = Form(...),
    content_type: str = Form(...),
    description: str = Form(None),
    order_index: int = Form(0),
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("admin", "mentor")),
    db: Session = Depends(get_db)
):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")

    upload_dir = os.path.join(settings.UPLOAD_DIR, "contents", str(module_id))
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = os.path.join(upload_dir, filename)
    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)

    content_url = f"/uploads/contents/{module_id}/{filename}"
    content = LearningContent(
        module_id=module_id, content_type=content_type,
        title=title, description=description,
        content_url=content_url, order_index=order_index
    )
    db.add(content)
    db.commit()
    db.refresh(content)
    return LearningContentResponse.model_validate(content)


@router.delete("/contents/{content_id}")
def delete_content(
    content_id: int,
    current_user: User = Depends(require_role("admin", "mentor")),
    db: Session = Depends(get_db)
):
    content = db.query(LearningContent).filter(LearningContent.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Konten tidak ditemukan")
    db.delete(content)
    db.commit()
    return {"message": "Konten berhasil dihapus"}


# ==================== TASK TEMPLATES ====================
@router.post("/modules/{module_id}/task-templates", response_model=TaskTemplateResponse)
def create_task_template(
    module_id: int, data: TaskTemplateCreate,
    current_user: User = Depends(require_role("admin", "mentor")),
    db: Session = Depends(get_db)
):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")
    task = TaskTemplate(module_id=module_id, **data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return TaskTemplateResponse.model_validate(task)


# ==================== MODULE PROGRESS ====================
@router.get("/progress/me", response_model=List[ModuleProgressResponse])
def get_my_module_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    progress_list = db.query(ModuleProgress).filter(
        ModuleProgress.user_id == current_user.id
    ).all()
    result = []
    for p in progress_list:
        module = db.query(LearningModule).filter(LearningModule.id == p.module_id).first()
        module_resp = build_module_response(module) if module else None
        result.append(ModuleProgressResponse(
            id=p.id, user_id=p.user_id, module_id=p.module_id,
            progress_percent=p.progress_percent, is_completed=p.is_completed,
            started_at=p.started_at, completed_at=p.completed_at,
            content_progress=p.content_progress, module=module_resp
        ))
    return result


@router.post("/modules/{module_id}/start")
def start_module(
    module_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul tidak ditemukan")

    progress = db.query(ModuleProgress).filter(
        ModuleProgress.user_id == current_user.id,
        ModuleProgress.module_id == module_id
    ).first()
    if not progress:
        progress = ModuleProgress(
            user_id=current_user.id, module_id=module_id,
            started_at=datetime.now(timezone.utc), content_progress={}
        )
        db.add(progress)
        db.commit()
    return {"message": "Modul dimulai", "progress_id": progress.id}


@router.put("/modules/{module_id}/progress")
def update_module_progress(
    module_id: int,
    content_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    progress = db.query(ModuleProgress).filter(
        ModuleProgress.user_id == current_user.id,
        ModuleProgress.module_id == module_id
    ).first()
    if not progress:
        raise HTTPException(status_code=404, detail="Mulai modul terlebih dahulu")

    module = db.query(LearningModule).filter(LearningModule.id == module_id).first()
    content_prog = progress.content_progress or {}
    content_prog[str(content_id)] = True
    progress.content_progress = content_prog

    total_contents = len(module.contents) if module.contents else 1
    completed = sum(1 for v in content_prog.values() if v)
    progress.progress_percent = (completed / total_contents) * 100

    if progress.progress_percent >= 100:
        progress.is_completed = True
        progress.completed_at = datetime.now(timezone.utc)

    db.commit()
    return {"progress_percent": progress.progress_percent, "is_completed": progress.is_completed}


# ==================== FORUM ====================
@router.get("/modules/{module_id}/forum", response_model=List[ForumThreadResponse])
def get_forum_threads(module_id: int, db: Session = Depends(get_db)):
    threads = db.query(ForumThread).filter(
        ForumThread.module_id == module_id
    ).order_by(ForumThread.is_pinned.desc(), ForumThread.created_at.desc()).all()
    result = []
    for t in threads:
        author_resp = UserResponse.model_validate(t.author) if t.author else None
        posts = [
            ForumPostResponse(
                id=p.id, thread_id=p.thread_id, body=p.body,
                author_id=p.author_id, created_at=p.created_at,
                author=UserResponse.model_validate(p.author) if p.author else None
            ) for p in t.posts
        ]
        result.append(ForumThreadResponse(
            id=t.id, module_id=t.module_id, domain_id=t.domain_id,
            title=t.title, body=t.body, author_id=t.author_id,
            is_pinned=t.is_pinned, created_at=t.created_at,
            author=author_resp, posts=posts
        ))
    return result


@router.post("/forum/threads", response_model=ForumThreadResponse)
def create_thread(
    data: ForumThreadCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    thread = ForumThread(
        title=data.title, body=data.body,
        module_id=data.module_id, domain_id=data.domain_id,
        author_id=current_user.id
    )
    db.add(thread)
    db.commit()
    db.refresh(thread)
    author_resp = UserResponse.model_validate(current_user)
    return ForumThreadResponse(
        id=thread.id, module_id=thread.module_id, domain_id=thread.domain_id,
        title=thread.title, body=thread.body, author_id=thread.author_id,
        is_pinned=thread.is_pinned, created_at=thread.created_at,
        author=author_resp, posts=[]
    )


@router.post("/forum/threads/{thread_id}/posts", response_model=ForumPostResponse)
def add_post(
    thread_id: int, data: ForumPostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    thread = db.query(ForumThread).filter(ForumThread.id == thread_id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread tidak ditemukan")
    post = ForumPost(thread_id=thread_id, body=data.body, author_id=current_user.id)
    db.add(post)
    db.commit()
    db.refresh(post)
    return ForumPostResponse(
        id=post.id, thread_id=post.thread_id, body=post.body,
        author_id=post.author_id, created_at=post.created_at,
        author=UserResponse.model_validate(current_user)
    )
