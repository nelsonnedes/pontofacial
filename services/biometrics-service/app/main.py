from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import biometrics

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Serviço Oficial de Reconhecimento Facial e Anti-Spoofing do Sistema Ponto-Facial baseado em UniFace e ArcFace."
)

# Configuração de CORS estrita para backend/cloud functions
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção com Cloud Run, restringido via VPC Connector e IAM
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(biometrics.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8080, reload=True)
