from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.achievement_service import AchievementService
from app.services.spl_service import SPLService
from app.services.student_service import StudentService

DBSessionDep = Annotated[AsyncSession, Depends(get_db)]


def get_student_service(session: DBSessionDep) -> StudentService:
    return StudentService(session)


def get_spl_service(session: DBSessionDep) -> SPLService:
    return SPLService(session)


def get_achievement_service(session: DBSessionDep) -> AchievementService:
    return AchievementService(session)


StudentServiceDep = Annotated[StudentService, Depends(get_student_service)]
SPLServiceDep = Annotated[SPLService, Depends(get_spl_service)]
AchievementServiceDep = Annotated[AchievementService, Depends(get_achievement_service)]