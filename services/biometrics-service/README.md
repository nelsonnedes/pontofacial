# Microsserviço de Biometria UniFace — Ponto-Facial

Serviço de alta performance em Python (FastAPI + ONNX Runtime + UniFace) responsável pela detecção de vivacidade (*liveness/anti-spoofing*) e verificação facial biométrica com **ArcFace (512 dimensões)** para o sistema **Ponto-Facial**.

---

## 🚀 Modelos e Tecnologias

- **Framework:** FastAPI / Uvicorn (Stateless, escalável em Cloud Run).
- **Detecção Facial:** SCRFD / RetinaFace via UniFace (alta precisão com variações de ângulo, pose e iluminação).
- **Extração de Embeddings:** ArcFace (ResNet-50) gerando vetores normalizados de **512 dimensões** (padrão ouro para evitar falsos positivos).
- **Anti-Spoofing / Liveness (PAD):** MiniFASNet nativo para detecção de fraudes com fotos impressas e telas.
- **Filtro de Qualidade:** eDifFIQA (Face Image Quality Assessment) e análise Laplaciana de nitidez.

---

## 📦 Estrutura de Diretórios

```
biometrics-service/
├── Dockerfile              # Imagem Linux otimizada para Cloud Run
├── requirements.txt        # Dependências Python (FastAPI, UniFace, OpenCV, NumPy)
├── app/
│   ├── main.py             # Entrada da aplicação FastAPI
│   ├── config.py           # Variáveis de ambiente e limiares (0.82 similaridade)
│   ├── schemas.py          # Modelos Pydantic (EnrollRequest, VerifyRequest)
│   ├── routers/
│   │   └── biometrics.py   # Endpoints de cadastro e verificação
│   └── services/
│       └── face_engine.py  # Motor UniFace e cálculos de similaridade cosseno
```

---

## 🛠️ Execução Local

### Pré-requisitos
- Python 3.11+
- Virtualenv ou Conda

### Instalação
```bash
python -m venv venv
# No Windows PowerShell:
.\venv\Scripts\Activate.ps1
# No Linux/Mac:
# source venv/bin/activate

pip install -r requirements.txt
```

### Inicializar Servidor Local
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

A documentação interativa OpenAPI/Swagger estará disponível em:
- `http://localhost:8080/docs`

---

## ☁️ Deploy no Google Cloud Run

O serviço foi projetado para rodar no Google Cloud Run com conexão direta às Firebase Cloud Functions:

### 1. Build da Imagem no Google Artifact Registry
```bash
gcloud artifacts repositories create ponto-facial-repo \
    --repository-format=docker \
    --location=us-east1 \
    --description="Imagens Docker do Ponto-Facial"

gcloud builds submit --tag us-east1-docker.pkg.dev/dbponto-facial/ponto-facial-repo/biometrics-service:1.0.0 .
```

### 2. Deploy no Cloud Run
```bash
gcloud run deploy biometrics-service \
    --image us-east1-docker.pkg.dev/dbponto-facial/ponto-facial-repo/biometrics-service:1.0.0 \
    --region us-east1 \
    --platform managed \
    --memory 2Gi \
    --cpu 2 \
    --min-instances 0 \
    --max-instances 10 \
    --timeout 30s \
    --set-env-vars ENVIRONMENT=production,MIN_SIMILARITY_THRESHOLD=0.82,LIVENESS_ENABLED=true \
    --set-secrets BIOMETRIC_API_KEY=BIOMETRIC_API_KEY:latest \
    --no-allow-unauthenticated
```

---

## 🔐 Endpoints da API

### `GET /health`
Verificação de integridade do container.

### `POST /v1/biometrics/enroll`
Cadastra a foto de referência de um colaborador.
- **Payload:**
  ```json
  {
    "employee_id": "emp_12345",
    "image_base64": "data:image/jpeg;base64,..."
  }
  ```
- **Retorno:** Vetor numérico ArcFace de 512 posições (`embedding`) para persistência cifrada no banco Firestore.

### `POST /v1/biometrics/verify`
Valida o ponto com liveness e similaridade cosseno.
- **Payload:**
  ```json
  {
    "employee_id": "emp_12345",
    "image_base64": "data:image/jpeg;base64,...",
    "reference_embedding": [0.023, -0.045, ...]
  }
  ```
- **Retorno:**
  ```json
  {
    "verified": true,
    "similarity": 0.942,
    "threshold_used": 0.82,
    "liveness_passed": true,
    "quality_score": 0.88,
    "reason": "match_approved"
  }
  ```
