"""
LMS Assessment Platform - Database Seeder
Creates initial data: admin, sample users, competency domains, and demo content
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models.models import (
    User, CompetencyDomain, CompetencyIndicator, RubricLevel,
    LearningModule, LearningContent, Assessment, Question, Option
)
from app.utils.auth import get_password_hash
from datetime import datetime, timezone

db = SessionLocal()

try:
    # ==================== USERS ====================
    print("Creating users...")
    users_data = [
        {"email": "admin@lms.id", "full_name": "Administrator", "password": "admin123", "role": "admin"},
        {"email": "mentor@lms.id", "full_name": "Dr. Budi Santoso", "password": "mentor123", "role": "mentor",
         "institution": "Universitas Indonesia", "position": "Dosen Senior"},
        {"email": "asesor@lms.id", "full_name": "Prof. Sri Wahyuni", "password": "asesor123", "role": "asesor",
         "institution": "BNSP", "position": "Asesor Kompetensi"},
        {"email": "sertifikasi@lms.id", "full_name": "Panel Sertifikasi", "password": "sertif123", "role": "sertifikasi",
         "institution": "LSP Nasional"},
        {"email": "peserta1@lms.id", "full_name": "Ahmad Fauzi", "password": "peserta123", "role": "peserta",
         "institution": "SMKN 1 Jakarta"},
        {"email": "peserta2@lms.id", "full_name": "Dewi Rahayu", "password": "peserta123", "role": "peserta",
         "institution": "SMKN 2 Bandung"},
    ]

    for u_data in users_data:
        existing = db.query(User).filter(User.email == u_data["email"]).first()
        if not existing:
            user = User(
                email=u_data["email"],
                full_name=u_data["full_name"],
                hashed_password=get_password_hash(u_data["password"]),
                role=u_data["role"],
                institution=u_data.get("institution"),
                position=u_data.get("position"),
                is_active=True
            )
            db.add(user)
    db.commit()
    print("✓ Users created")

    # ==================== COMPETENCY DOMAINS ====================
    print("Creating competency domains...")
    domains_data = [
        {
            "code": "KI-01",
            "name": "Perencanaan Pembelajaran",
            "description": "Kemampuan merencanakan proses pembelajaran yang efektif dan terstruktur",
            "order_index": 1,
            "indicators": [
                {"code": "KI-01.1", "description": "Mampu mengidentifikasi kebutuhan belajar peserta didik", "level": 1},
                {"code": "KI-01.2", "description": "Mampu merancang RPP sesuai kurikulum", "level": 2},
                {"code": "KI-01.3", "description": "Mampu mengintegrasikan berbagai strategi pembelajaran", "level": 3},
                {"code": "KI-01.4", "description": "Mampu mengembangkan kurikulum berbasis kompetensi", "level": 4},
            ],
            "rubric_levels": [
                {"level": 1, "name": "Pemula", "description": "Memahami konsep dasar perencanaan pembelajaran",
                 "criteria": ["Mengenal komponen RPP", "Memahami tujuan pembelajaran", "Mengetahui standar kompetensi"]},
                {"level": 2, "name": "Dasar", "description": "Mampu membuat RPP sederhana",
                 "criteria": ["Membuat RPP sesuai format", "Menentukan metode pembelajaran", "Menyusun materi ajar"]},
                {"level": 3, "name": "Mahir", "description": "Mampu merancang pembelajaran inovatif",
                 "criteria": ["Mengintegrasikan TIK dalam pembelajaran", "Merancang asesmen autentik", "Mengembangkan media pembelajaran"]},
                {"level": 4, "name": "Ahli", "description": "Mampu mengembangkan dan mengevaluasi kurikulum",
                 "criteria": ["Mengembangkan kurikulum adaptif", "Melakukan research-based teaching", "Mengevaluasi dan merevisi kurikulum"]},
            ]
        },
        {
            "code": "KI-02",
            "name": "Pelaksanaan Pembelajaran",
            "description": "Kemampuan melaksanakan proses pembelajaran yang interaktif dan bermakna",
            "order_index": 2,
            "indicators": [
                {"code": "KI-02.1", "description": "Mampu mengelola kelas dengan baik", "level": 1},
                {"code": "KI-02.2", "description": "Mampu menggunakan berbagai metode pembelajaran", "level": 2},
                {"code": "KI-02.3", "description": "Mampu menciptakan lingkungan belajar yang kondusif", "level": 3},
                {"code": "KI-02.4", "description": "Mampu mengembangkan komunitas belajar profesional", "level": 4},
            ],
            "rubric_levels": [
                {"level": 1, "name": "Pemula", "description": "Mampu menyampaikan materi secara terstruktur",
                 "criteria": ["Menyampaikan materi sesuai RPP", "Mengelola waktu pembelajaran", "Menjaga disiplin kelas"]},
                {"level": 2, "name": "Dasar", "description": "Mampu menggunakan variasi metode pembelajaran",
                 "criteria": ["Menggunakan minimal 3 metode pembelajaran", "Melibatkan peserta didik aktif", "Menggunakan media pembelajaran"]},
                {"level": 3, "name": "Mahir", "description": "Mampu menciptakan pembelajaran yang berpusat pada peserta didik",
                 "criteria": ["Menerapkan pembelajaran diferensiasi", "Menggunakan pendekatan HOTS", "Memfasilitasi diskusi produktif"]},
                {"level": 4, "name": "Ahli", "description": "Mampu menjadi pemimpin pembelajaran",
                 "criteria": ["Membimbing guru lain", "Mengembangkan inovasi pembelajaran", "Membangun komunitas belajar"]},
            ]
        },
        {
            "code": "KI-03",
            "name": "Penilaian dan Evaluasi",
            "description": "Kemampuan melakukan penilaian pembelajaran yang komprehensif dan valid",
            "order_index": 3,
            "indicators": [
                {"code": "KI-03.1", "description": "Mampu membuat instrumen penilaian", "level": 1},
                {"code": "KI-03.2", "description": "Mampu melakukan penilaian formatif dan sumatif", "level": 2},
                {"code": "KI-03.3", "description": "Mampu menganalisis hasil penilaian", "level": 3},
                {"code": "KI-03.4", "description": "Mampu mengembangkan sistem penilaian holistik", "level": 4},
            ],
            "rubric_levels": [
                {"level": 1, "name": "Pemula", "description": "Memahami konsep penilaian pembelajaran",
                 "criteria": ["Membuat soal pilihan ganda", "Membuat rubrik sederhana", "Melakukan penilaian tugas"]},
                {"level": 2, "name": "Dasar", "description": "Mampu menggunakan berbagai teknik penilaian",
                 "criteria": ["Menggunakan tes dan non-tes", "Melakukan penilaian portofolio", "Memberikan umpan balik"]},
                {"level": 3, "name": "Mahir", "description": "Mampu menganalisis dan menginterpretasi data penilaian",
                 "criteria": ["Menganalisis butir soal", "Membuat laporan penilaian", "Menggunakan data untuk perbaikan pembelajaran"]},
                {"level": 4, "name": "Ahli", "description": "Mampu mengembangkan sistem penilaian inovatif",
                 "criteria": ["Mengembangkan penilaian berbasis teknologi", "Melakukan penelitian penilaian", "Menjadi konsultan penilaian"]},
            ]
        },
    ]

    for d_data in domains_data:
        existing = db.query(CompetencyDomain).filter(CompetencyDomain.code == d_data["code"]).first()
        if not existing:
            domain = CompetencyDomain(
                code=d_data["code"],
                name=d_data["name"],
                description=d_data["description"],
                order_index=d_data["order_index"]
            )
            db.add(domain)
            db.commit()
            db.refresh(domain)

            for ind_data in d_data["indicators"]:
                indicator = CompetencyIndicator(
                    domain_id=domain.id,
                    code=ind_data["code"],
                    description=ind_data["description"],
                    level=ind_data["level"]
                )
                db.add(indicator)

            for rl_data in d_data["rubric_levels"]:
                rubric = RubricLevel(
                    domain_id=domain.id,
                    level=rl_data["level"],
                    name=rl_data["name"],
                    description=rl_data["description"],
                    criteria=rl_data["criteria"]
                )
                db.add(rubric)
            db.commit()
    print("✓ Competency domains created")

    # ==================== LEARNING MODULES ====================
    print("Creating learning modules...")
    admin_user = db.query(User).filter(User.role == "admin").first()
    domains = db.query(CompetencyDomain).all()

    for domain in domains:
        # Regular modules per level
        for level in range(1, 5):
            module_title = f"Modul {domain.code} - Level {level}: {domain.name}"
            existing = db.query(LearningModule).filter(
                LearningModule.title == module_title
            ).first()
            if not existing:
                module = LearningModule(
                    domain_id=domain.id,
                    title=module_title,
                    description=f"Modul pembelajaran untuk mencapai Level {level} pada domain {domain.name}",
                    target_level=level,
                    is_remediation=False,
                    is_published=True,
                    order_index=level,
                    created_by=admin_user.id if admin_user else None
                )
                db.add(module)
                db.commit()
                db.refresh(module)

                # Add sample contents
                contents = [
                    LearningContent(
                        module_id=module.id, content_type="reading",
                        title=f"Materi Dasar {domain.code} Level {level}",
                        content_text=f"""
# Materi Pembelajaran: {domain.name} - Level {level}

## Pendahuluan
Selamat datang di materi pembelajaran {domain.name} untuk Level {level}.

## Tujuan Pembelajaran
Setelah menyelesaikan modul ini, peserta diharapkan mampu:
- Memahami konsep dasar level {level} pada domain {domain.name}
- Mengaplikasikan pengetahuan dalam konteks nyata
- Mengembangkan keterampilan sesuai rubrik level {level}

## Konten Materi
[Konten pembelajaran akan ditambahkan oleh mentor]

## Latihan
Kerjakan tugas yang diberikan untuk mengukur pemahaman Anda.
                        """,
                        order_index=1, is_published=True
                    ),
                    LearningContent(
                        module_id=module.id, content_type="benchmark",
                        title=f"Contoh Tugas Level {level}",
                        content_text=f"Contoh benchmark tugas untuk {domain.name} Level {level}. Tugas yang baik harus menunjukkan kompetensi sesuai rubrik.",
                        order_index=2, is_published=True
                    )
                ]
                for c in contents:
                    db.add(c)
                db.commit()

        # Remediation module
        rem_title = f"Remediasi {domain.code}: {domain.name}"
        existing_rem = db.query(LearningModule).filter(
            LearningModule.title == rem_title
        ).first()
        if not existing_rem:
            rem_module = LearningModule(
                domain_id=domain.id,
                title=rem_title,
                description=f"Modul remediasi untuk peserta yang perlu peningkatan kompetensi di domain {domain.name}",
                is_remediation=True,
                is_published=True,
                order_index=10,
                created_by=admin_user.id if admin_user else None
            )
            db.add(rem_module)
            db.commit()
            db.refresh(rem_module)

            rem_content = LearningContent(
                module_id=rem_module.id, content_type="reading",
                title="Materi Remediasi",
                content_text="Modul remediasi ini dirancang untuk membantu peserta yang membutuhkan penguatan konsep dasar.",
                order_index=1, is_published=True
            )
            db.add(rem_content)
            db.commit()

    print("✓ Learning modules created")

    # ==================== ASSESSMENTS ====================
    print("Creating assessments...")
    for domain in domains:
        assess_title = f"Asesmen Diagnostik: {domain.name}"
        existing = db.query(Assessment).filter(Assessment.title == assess_title).first()
        if not existing:
            assessment = Assessment(
                domain_id=domain.id,
                title=assess_title,
                description=f"Asesmen diagnostik untuk mengukur level kompetensi awal pada domain {domain.name}",
                assessment_type="diagnostic",
                time_limit_minutes=60,
                passing_score=60,
                is_published=True,
                created_by=admin_user.id if admin_user else None
            )
            db.add(assessment)
            db.commit()
            db.refresh(assessment)

            # Sample questions
            questions_data = [
                {
                    "text": f"[{domain.code}] Apa yang dimaksud dengan kompetensi dasar dalam konteks {domain.name}?",
                    "level": 1, "points": 10,
                    "options": [
                        ("Kemampuan minimal yang harus dikuasai", True),
                        ("Nilai ujian yang harus dicapai", False),
                        ("Jumlah jam pelajaran", False),
                        ("Materi yang diajarkan", False),
                    ]
                },
                {
                    "text": f"[{domain.code}] Dalam konteks {domain.name}, bagaimana cara mengidentifikasi kebutuhan peserta didik?",
                    "level": 2, "points": 15,
                    "options": [
                        ("Melakukan asesmen awal dan analisis kebutuhan", True),
                        ("Langsung mengajar sesuai silabus", False),
                        ("Menunggu peserta bertanya", False),
                        ("Mengikuti buku teks saja", False),
                    ]
                },
                {
                    "text": f"[{domain.code}] Strategi terbaik untuk {domain.name} pada Level 3 adalah:",
                    "level": 3, "points": 20,
                    "options": [
                        ("Pembelajaran berbasis proyek dengan refleksi kritis", True),
                        ("Ceramah satu arah kepada peserta", False),
                        ("Hanya memberikan tugas mandiri", False),
                        ("Menggunakan metode yang sama untuk semua peserta", False),
                    ]
                },
                {
                    "text": f"[{domain.code}] Pada Level 4, seorang profesional di bidang {domain.name} diharapkan mampu:",
                    "level": 4, "points": 25,
                    "options": [
                        ("Mengembangkan inovasi dan membimbing orang lain", True),
                        ("Mengikuti instruksi atasan saja", False),
                        ("Hanya melakukan tugas rutin", False),
                        ("Menghindar dari tanggung jawab baru", False),
                    ]
                },
            ]

            for i, q_data in enumerate(questions_data):
                question = Question(
                    assessment_id=assessment.id,
                    question_text=q_data["text"],
                    question_type="multiple_choice",
                    points=q_data["points"],
                    order_index=i + 1,
                    difficulty_level=q_data["level"]
                )
                db.add(question)
                db.commit()
                db.refresh(question)

                for opt_text, is_correct in q_data["options"]:
                    option = Option(
                        question_id=question.id,
                        option_text=opt_text,
                        is_correct=is_correct
                    )
                    db.add(option)
                db.commit()

    print("✓ Assessments created")

    print("\n" + "="*50)
    print("🎉 Database seeded successfully!")
    print("="*50)
    print("\nLogin credentials:")
    print("  Admin:       admin@lms.id / admin123")
    print("  Mentor:      mentor@lms.id / mentor123")
    print("  Asesor:      asesor@lms.id / asesor123")
    print("  Sertifikasi: sertifikasi@lms.id / sertif123")
    print("  Peserta 1:   peserta1@lms.id / peserta123")
    print("  Peserta 2:   peserta2@lms.id / peserta123")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()
