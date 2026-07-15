from fastapi import APIRouter, HTTPException, status

from app.schemas.route import (
    RouteRequest,
    RouteResponse,
)
from app.services.route_service import (
    RouteConfigurationError,
    RouteProviderError,
    request_kakao_route,
)


router = APIRouter(
    prefix="/api/routes",
    tags=["routes"],
)


@router.post(
    "",
    response_model=RouteResponse,
    summary="여행 계획 자동차 경로 계산",
    status_code=status.HTTP_200_OK,
)
async def create_route(
    route_request: RouteRequest,
) -> RouteResponse:
    try:
        return await request_kakao_route(
            route_request
        )

    except RouteConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "ROUTE_CONFIGURATION_ERROR",
                "message": str(exc),
            },
        ) from exc

    except RouteProviderError as exc:
        provider_status = exc.status_code

        if provider_status in (400, 422):
            response_status = (
                status.HTTP_400_BAD_REQUEST
            )

        elif provider_status in (401, 403):
            response_status = (
                status.HTTP_502_BAD_GATEWAY
            )

        elif provider_status == 429:
            response_status = (
                status.HTTP_503_SERVICE_UNAVAILABLE
            )

        else:
            response_status = (
                status.HTTP_502_BAD_GATEWAY
            )

        raise HTTPException(
            status_code=response_status,
            detail={
                "code": "ROUTE_PROVIDER_ERROR",
                "message": str(exc),
                "provider_status": provider_status,
            },
        ) from exc