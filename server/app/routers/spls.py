from fastapi import APIRouter, Query, status
from app.models.spl import SPLCategory, SPLCreate, SPLResponse, SPLUpdate
from app.routers.dependencies import SPLServiceDep

router = APIRouter()


@router.post("/", response_model=SPLResponse, status_code=status.HTTP_201_CREATED)
async def create_spl(
    payload: SPLCreate,
    service: SPLServiceDep,
) -> SPLResponse:
    return await service.create_spl(payload)


@router.get("/", response_model=list[SPLResponse])
async def list_spls(
    service: SPLServiceDep,
    category: SPLCategory | None = Query(default=None),
    supervisor: str | None = Query(default=None),
    tech: str | None = Query(default=None),
    student_roll: str | None = Query(default=None),
    q: str | None = Query(default=None, description="Keyword in title or description"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[SPLResponse]:
    return await service.search_spls(
        category=category,
        supervisor=supervisor,
        tech=tech,
        student_roll=student_roll,
        keyword=q,
        limit=limit,
        offset=offset,
    )


@router.get("/{spl_id}", response_model=SPLResponse)
async def get_spl(
    spl_id: int,
    service: SPLServiceDep,
) -> SPLResponse:
    return await service.get_spl(spl_id)


@router.patch("/{spl_id}", response_model=SPLResponse)
async def update_spl(
    spl_id: int,
    payload: SPLUpdate,
    service: SPLServiceDep,
) -> SPLResponse:
    return await service.update_spl(spl_id, payload)


@router.delete("/{spl_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_spl(
    spl_id: int,
    service: SPLServiceDep,
) -> None:
    await service.delete_spl(spl_id)