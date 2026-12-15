from fastapi import (
    APIRouter,
    Depends,
    Request,
)

from backend.app.api.auth import get_current_user

from backend.app.core.rate_limit import limiter

from backend.app.models.user import User

from backend.app.schemas.communication import (
    CommunicationRequest,
    CommunicationResponse,
)

from backend.app.intelligence.orchestrator import (
    analyze_communication,
)

from backend.app.services.ml_client import (
    call_ml_service,
)


router = APIRouter(
    prefix="/api/v1/communication",
    tags=["Communication Intelligence"],
)


@router.post(
    "/analyze",
    response_model=CommunicationResponse,
)
@limiter.limit("20/minute")
async def analyze(
    request: Request,
    data: CommunicationRequest,
    user: User = Depends(get_current_user),
):

    return await analyze_communication(
        user_id=user.id,
        request=data,
        infer=call_ml_service,
    )