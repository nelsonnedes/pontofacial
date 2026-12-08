import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Ponto Facial - Biometrics Service (UniFace)"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "production")
    
    # Chave secreta de autenticação inter-serviços (Functions -> Cloud Run)
    BIOMETRIC_API_KEY: str = os.getenv("BIOMETRIC_API_KEY", "")
    
    # Parâmetros Biométricos de Precisão
    MIN_SIMILARITY_THRESHOLD: float = float(os.getenv("MIN_SIMILARITY_THRESHOLD", "0.82"))
    MIN_DETECTION_CONFIDENCE: float = float(os.getenv("MIN_DETECTION_CONFIDENCE", "0.80"))
    LIVENESS_ENABLED: bool = os.getenv("LIVENESS_ENABLED", "true").lower() in ("true", "1", "yes")
    MIN_QUALITY_SCORE: float = float(os.getenv("MIN_QUALITY_SCORE", "0.60"))
    
    # Modelos UniFace (SCRFD para detecção, ArcFace para 512D embeddings, MiniFASNet para Liveness)
    DETECTOR_MODEL: str = os.getenv("DETECTOR_MODEL", "scrfd_500m_bnkps")
    RECOGNITION_MODEL: str = os.getenv("RECOGNITION_MODEL", "arcface_r50")
    LIVENESS_MODEL: str = os.getenv("LIVENESS_MODEL", "minifasnet")

    class Config:
        env_file = ".env"

settings = Settings()
