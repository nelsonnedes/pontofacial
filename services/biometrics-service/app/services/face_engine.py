import base64
import numpy as np
import cv2
import logging
from app.config import settings

logger = logging.getLogger(__name__)

class UniFaceEngine:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(UniFaceEngine, cls).__new__(cls)
            cls._instance._initialize_models()
        return cls._instance

    def _initialize_models(self):
        """Inicializa os pipelines do UniFace sob demanda com ONNX Runtime."""
        logger.info("Iniciando carregamento dos pipelines UniFace (ONNX Runtime)...")
        try:
            from uniface.detection import RetinaFace
            from uniface.recognition import ArcFace
            from uniface.face_utils import face_alignment
            from uniface import MiniFASNet

            self.detector = RetinaFace(confidence_threshold=settings.MIN_DETECTION_CONFIDENCE)
            self.recognizer = ArcFace()
            self.face_alignment = face_alignment
            self.anti_spoofing = MiniFASNet() if settings.LIVENESS_ENABLED else None
            self.ready = True
            logger.info(
                "UniFace inicializado com sucesso (Detector: RetinaFace, Recognizer: ArcFace, Liveness: %s)",
                "MiniFASNet" if self.anti_spoofing else "disabled",
            )
        except Exception as e:
            logger.warning("UniFace runtime não disponível diretamente neste ambiente: %s", e)
            self.detector = None
            self.recognizer = None
            self.face_alignment = None
            self.anti_spoofing = None
            self.ready = False

    def decode_image_base64(self, image_base64: str) -> np.ndarray:
        """Converte imagem Base64 (com ou sem data:image/...) para matriz OpenCV BGR."""
        if "," in image_base64:
            image_base64 = image_base64.split(",")[1]
        image_bytes = base64.b64decode(image_base64)
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Não foi possível decodificar a imagem fornecida.")
        return img

    def assess_quality(self, img: np.ndarray, bbox: list) -> float:
        """Avalia a nitidez (variância do Laplaciano) e iluminação da face."""
        x1, y1, x2, y2 = [int(v) for v in bbox]
        h, w, _ = img.shape
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)
        
        face_roi = img[y1:y2, x1:x2]
        if face_roi.size == 0:
            return 0.0

        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        # Mapeia nitidez (0 a 300) para score 0.0 a 1.0
        sharpness_score = min(1.0, laplacian_var / 150.0)
        
        # Avalia iluminação (média dos tons de cinza entre 40 e 220)
        mean_brightness = float(np.mean(gray))
        brightness_score = 1.0 - (abs(mean_brightness - 128.0) / 128.0)
        
        quality = float(np.clip((sharpness_score * 0.6) + (brightness_score * 0.4), 0.0, 1.0))
        return quality

    def cosine_similarity(self, v1: list[float], v2: list[float]) -> float:
        """Calcula similaridade de cosseno exata entre dois vetores normalizados."""
        a = np.array(v1, dtype=np.float32)
        b = np.array(v2, dtype=np.float32)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))

    def _extract_face_crop(self, img: np.ndarray, bbox: list) -> np.ndarray:
        x1, y1, x2, y2 = [int(v) for v in bbox]
        h, w, _ = img.shape
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)
        return img[y1:y2, x1:x2]

    def _extract_embedding(self, img: np.ndarray, face) -> np.ndarray:
        aligned_crop = self.face_alignment(img, face.landmarks)
        return self.recognizer.forward(aligned_crop)

    def _assert_engine_ready(self):
        if not self.ready:
            raise RuntimeError("Motor biométrico UniFace não está inicializado neste ambiente.")

    def enroll(self, image_base64: str) -> dict:
        """Gera embedding facial ArcFace (512D) para cadastro."""
        img = self.decode_image_base64(image_base64)

        if not self.ready:
            if settings.ENVIRONMENT == "test":
                return self._mock_enroll(img)
            self._assert_engine_ready()

        faces = self.detector.detect(img)
        if not faces or len(faces) == 0:
            return {"success": False, "message": "Nenhum rosto detectado na foto de cadastro.", "quality_score": 0.0, "confidence": 0.0}

        if len(faces) > 1:
            return {"success": False, "message": "Mais de um rosto detectado. Apenas o colaborador deve estar na foto.", "quality_score": 0.0, "confidence": 0.0}

        face = faces[0]
        quality = self.assess_quality(img, face.bbox)
        if quality < settings.MIN_QUALITY_SCORE:
            return {
                "success": False,
                "message": f"Qualidade da foto insuficiente ({quality:.2f} < {settings.MIN_QUALITY_SCORE}). Melhore a iluminação e estabilize a câmera.",
                "quality_score": quality,
                "confidence": float(face.confidence)
            }

        embedding = self._extract_embedding(img, face)
        embedding_list = [float(x) for x in embedding.flatten()]

        return {
            "success": True,
            "embedding": embedding_list,
            "dimensions": len(embedding_list),
            "quality_score": quality,
            "confidence": float(face.confidence),
            "message": "Face cadastrada com sucesso com ArcFace 512D."
        }

    def verify(self, image_base64: str, reference_embedding: list[float]) -> dict:
        """Verifica a face capturada no ponto contra o template com validação de Liveness."""
        img = self.decode_image_base64(image_base64)

        if not self.ready:
            if settings.ENVIRONMENT == "test":
                return self._mock_verify(img, reference_embedding)
            self._assert_engine_ready()

        faces = self.detector.detect(img)
        if not faces or len(faces) == 0:
            return {
                "verified": False,
                "similarity": 0.0,
                "threshold_used": settings.MIN_SIMILARITY_THRESHOLD,
                "liveness_passed": False,
                "quality_score": 0.0,
                "reason": "no_face_detected"
            }

        if len(faces) > 1:
            return {
                "verified": False,
                "similarity": 0.0,
                "threshold_used": settings.MIN_SIMILARITY_THRESHOLD,
                "liveness_passed": False,
                "quality_score": 0.0,
                "reason": "multiple_faces_detected"
            }

        face = faces[0]
        quality = self.assess_quality(img, face.bbox)

        # 1. Anti-Spoofing / Liveness Check (MiniFASNet)
        liveness_passed = True
        if self.anti_spoofing:
            face_crop = self._extract_face_crop(img, face.bbox)
            if face_crop.size == 0:
                liveness_passed = False
            else:
                spoof_result = self.anti_spoofing.predict(face_crop)
                is_real = spoof_result[0] if isinstance(spoof_result, (tuple, list)) else spoof_result
                liveness_passed = bool(is_real)
            if not liveness_passed:
                return {
                    "verified": False,
                    "similarity": 0.0,
                    "threshold_used": settings.MIN_SIMILARITY_THRESHOLD,
                    "liveness_passed": False,
                    "quality_score": quality,
                    "reason": "presentation_attack_detected"
                }

        # 2. Extração de Embedding e Similaridade Cosseno
        current_embedding = self._extract_embedding(img, face)
        current_list = [float(x) for x in current_embedding.flatten()]
        similarity = self.cosine_similarity(current_list, reference_embedding)

        is_verified = similarity >= settings.MIN_SIMILARITY_THRESHOLD
        reason = "match_approved" if is_verified else "similarity_below_threshold"

        return {
            "verified": is_verified,
            "similarity": similarity,
            "threshold_used": settings.MIN_SIMILARITY_THRESHOLD,
            "liveness_passed": liveness_passed,
            "quality_score": quality,
            "reason": reason,
            "details": {
                "detection_confidence": float(face.confidence),
                "box": [float(v) for v in face.bbox]
            }
        }

    def _mock_enroll(self, img: np.ndarray) -> dict:
        h, w, _ = img.shape
        quality = 0.85
        # Vetor unitário sintético de 512D para ambientes de CI/Mock sem GPU
        vec = np.ones(512, dtype=np.float32)
        vec /= np.linalg.norm(vec)
        return {
            "success": True,
            "embedding": [float(x) for x in vec],
            "dimensions": 512,
            "quality_score": quality,
            "confidence": 0.95,
            "message": "Mock Face enrolled successfully."
        }

    def _mock_verify(self, img: np.ndarray, reference_embedding: list[float]) -> dict:
        vec = np.ones(512, dtype=np.float32)
        vec /= np.linalg.norm(vec)
        sim = self.cosine_similarity([float(x) for x in vec], reference_embedding)
        return {
            "verified": sim >= settings.MIN_SIMILARITY_THRESHOLD,
            "similarity": sim,
            "threshold_used": settings.MIN_SIMILARITY_THRESHOLD,
            "liveness_passed": True,
            "quality_score": 0.85,
            "reason": "mock_verified"
        }

face_engine = UniFaceEngine()
