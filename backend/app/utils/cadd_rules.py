from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.models import (
    CompetencyDomain, CompetencyProgress, LearningRecommendation, 
    LearningModule, Assessment
)

def evaluate_and_update_cadd_rules(user_id: int, db: Session):
    """
    Evaluasi dan sync Learning Recommendations berdasarkan 5 aturan asesmen CADD:
    1. Semua domain Level 3 -> Peserta siap Sertifikasi
    2. Ada domain Level 2 -> Peserta mendapat rekomendasi modul di domain tersebut
    3. Dua atau lebih domain Level 2 -> Peserta diarahkan ke coaching/fasilitator
    4. Ada domain Level 1 -> Peserta wajib mengulang materi remedial & resit
    5. Semua domain Level 4 -> Peserta ditawarkan menjadi mentor/fasilitator
    """
    # Hapus rekomendasi otomatis yang belum diselesaikan agar tidak duplikat
    db.query(LearningRecommendation).filter(
        LearningRecommendation.user_id == user_id,
        LearningRecommendation.is_completed == False,
        LearningRecommendation.recommendation_type.in_([
            "remediation", "coaching", "mentor_offer", "certification_ready", "module_study"
        ])
    ).delete(synchronize_session=False)
    db.commit()

    # Dapatkan seluruh domain aktif
    domains = db.query(CompetencyDomain).filter(CompetencyDomain.is_active == True).all()
    if not domains:
        return

    # Dapatkan level progres saat ini untuk setiap domain
    domain_levels = {}
    for domain in domains:
        progress = db.query(CompetencyProgress).filter(
            CompetencyProgress.user_id == user_id,
            CompetencyProgress.domain_id == domain.id
        ).first()
        domain_levels[domain.id] = progress.current_level if progress else 0

    total_domains = len(domains)
    level_1_domains = [d for d in domains if domain_levels[d.id] == 1]
    level_2_domains = [d for d in domains if domain_levels[d.id] == 2]
    level_3_or_4_domains = [d for d in domains if domain_levels[d.id] >= 3]
    level_4_domains = [d for d in domains if domain_levels[d.id] == 4]

    # Aturan 1: Semua domain Level >= 3 -> Siap Sertifikasi
    if len(level_3_or_4_domains) == total_domains:
        rec = LearningRecommendation(
            user_id=user_id,
            recommendation_type="certification_ready",
            title="Siap Sertifikasi",
            description="Selamat! Semua domain kompetensi Anda telah mencapai minimal Level 3. Anda siap mengajukan sertifikasi.",
            priority=1,
            triggered_by="cadd_rule_1_all_l3"
        )
        db.add(rec)

    # Aturan 2: Ada domain Level 2 -> Rekomendasi modul di domain tersebut
    for domain in level_2_domains:
        # Cari modul dengan target level 3 di domain tersebut
        module = db.query(LearningModule).filter(
            LearningModule.domain_id == domain.id,
            LearningModule.target_level == 3,
            LearningModule.is_published == True
        ).first()
        if not module:
            module = db.query(LearningModule).filter(
                LearningModule.domain_id == domain.id,
                LearningModule.is_published == True
            ).first()

        rec = LearningRecommendation(
            user_id=user_id,
            domain_id=domain.id,
            module_id=module.id if module else None,
            recommendation_type="module_study",
            title=f"Rekomendasi Modul: {domain.name}",
            description=f"Domain {domain.code} Anda berada pada Level 2. Disarankan mempelajari modul ini untuk meningkatkan kompetensi ke Level 3.",
            priority=2,
            triggered_by=f"cadd_rule_2_domain_{domain.id}_l2"
        )
        db.add(rec)

    # Aturan 3: Dua atau lebih domain Level 2 -> Diarahkan ke coaching/fasilitator
    if len(level_2_domains) >= 2:
        rec = LearningRecommendation(
            user_id=user_id,
            recommendation_type="coaching",
            title="Coaching & Pendampingan Fasilitator",
            description="Anda memiliki 2 atau lebih domain di Level 2. Sistem menyarankan Anda untuk mengikuti pendampingan intensif bersama fasilitator/mentor.",
            priority=1,
            triggered_by="cadd_rule_3_multi_l2"
        )
        db.add(rec)

    # Aturan 4: Ada domain Level 1 -> Wajib remedial & resit (asesmen ulang)
    for domain in level_1_domains:
        module = db.query(LearningModule).filter(
            LearningModule.domain_id == domain.id,
            LearningModule.is_remediation == True,
            LearningModule.is_published == True
        ).first()
        if not module:
            module = db.query(LearningModule).filter(
                LearningModule.domain_id == domain.id,
                LearningModule.is_published == True
            ).first()

        assessment = db.query(Assessment).filter(
            Assessment.domain_id == domain.id,
            Assessment.is_published == True
        ).first()

        rec = LearningRecommendation(
            user_id=user_id,
            domain_id=domain.id,
            module_id=module.id if module else None,
            assessment_id=assessment.id if assessment else None,
            recommendation_type="remediation",
            title=f"Wajib Remedial & Resit: {domain.name}",
            description=f"Domain {domain.code} Anda berada di Level 1. Anda wajib mempelajari materi remediasi dan melakukan asesmen ulang (resit).",
            priority=1,
            triggered_by=f"cadd_rule_4_domain_{domain.id}_l1"
        )
        db.add(rec)

    # Aturan 5: Semua domain Level 4 -> Ditawarkan menjadi mentor/fasilitator
    if len(level_4_domains) == total_domains:
        rec = LearningRecommendation(
            user_id=user_id,
            recommendation_type="mentor_offer",
            title="Penawaran Menjadi Mentor / Fasilitator",
            description="Selamat! Seluruh domain kompetensi Anda telah mencapai Level 4 (Ahli). Anda ditawarkan untuk bergabung menjadi Mentor/Fasilitator program.",
            priority=1,
            triggered_by="cadd_rule_5_all_l4"
        )
        db.add(rec)

    db.commit()
