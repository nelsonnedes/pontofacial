from pydantic import BaseModel, Field
from typing import Optional, List

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str

class EnrollRequest(BaseModel):
    employee_id: str = Field(..., description="Identificador único do colaborador")
    image_base64: str = Field(..., description="Foto capturada em Base64 (JPEG/WebP)")

class EnrollResponse(BaseModel):
    success: bool
    employee_id: str
    embedding: Optional[List[float]] = Field(None, description="Vetor ArcFace 512D normalizado")
    dimensions: int = 512
    quality_score: float
    confidence: float
    message: str

class VerifyRequest(BaseModel):
    employee_id: str = Field(..., description="Identificador único do colaborador")
    image_base64: str = Field(..., description="Foto capturada no momento do ponto em Base64")
    reference_embedding: List[float] = Field(..., description="Vetor ArcFace 512D de referência previamente cadastrado")

class VerifyResponse(BaseModel):
    verified: bool = Field(..., description="True se a face corresponder e passar no teste de vivacidade")
    similarity: float = Field(..., description="Score de similaridade cosseno (0.0 a 1.0)")
    threshold_used: float = Field(..., description="Limiar mínimo exigido para aprovação")
    liveness_passed: bool = Field(..., description="True se passou no teste de vivacidade / anti-spoofing")
    quality_score: float = Field(..., description="Score de qualidade da imagem capturada")
    reason: str = Field(..., description="Código de motivo da decisão (ex: match_approved, liveness_failed, etc.)")
    details: Optional[dict] = None
