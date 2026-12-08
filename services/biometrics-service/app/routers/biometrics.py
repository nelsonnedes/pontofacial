from fastapi import APIRouter, HTTPException, Security, status, Depends
from fastapi.security.api_key import APIKeyHeader
from app.config import settings
from app.schemas import (
    EnrollRequest,
    EnrollResponse,
    VerifyRequest,
    VerifyResponse,
    HealthResponse
)
from app.services.face_engine import face_engine

router = APIRouter()
api_key_header = APIKeyHeader(name="X-Biometric-Api-Key", auto_error=False)

def verify_api_key(api_key: str = Security(api_key_header)):
    # Se configurado em produção, exigir chave válida
    if settings.BIOMETRIC_API_KEY and api_key != settings.BIOMETRIC_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação inválida para o microsserviço biométrico."
        )
    return api_key

@router.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="healthy" if face_engine.ready else "degraded",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT
    )

@router.post(
    "/v1/biometrics/enroll",
    response_model=EnrollResponse,
    dependencies=[Depends(verify_api_key)]
)
def enroll_employee_face(payload: EnrollRequest):
    try:
        result = face_engine.enroll(payload.image_base64)
        return EnrollResponse(
            success=result["success"],
            employee_id=payload.employee_id,
            embedding=result.get("embedding"),
            dimensions=result.get("dimensions", 512),
            quality_score=result["quality_score"],
            confidence=result.get("confidence", 0.0),
            message=result["message"]
        )
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao processar cadastro biométrico: {str(e)}"
        )

@router.post(
    "/v1/biometrics/verify",
    response_model=VerifyResponse,
    dependencies=[Depends(verify_api_key)]
)
def verify_point_face(payload: VerifyRequest):
    try:
        result = face_engine.verify(payload.image_base64, payload.reference_embedding)
        return VerifyResponse(
            verified=result["verified"],
            similarity=result["similarity"],
            threshold_used=result["threshold_used"],
            liveness_passed=result["liveness_passed"],
            quality_score=result["quality_score"],
            reason=result["reason"],
            details=result.get("details")
        )
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao verificar biometria de ponto: {str(e)}"
        )
