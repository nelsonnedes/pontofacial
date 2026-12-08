/**
 * Serviço de Conexão com o Microsserviço Biométrico UniFace (Cloud Run)
 * Responsável por despachar a imagem do ponto para validação de vivacidade (MiniFASNet)
 * e similaridade angular de alta precisão (ArcFace 512D) no servidor.
 */

import { HttpsError } from "firebase-functions/v2/https";

export interface VerifyBiometricResult {
  verified: boolean;
  similarity: number;
  thresholdUsed: number;
  livenessPassed: boolean;
  qualityScore: number;
  reason: string;
  details?: Record<string, unknown>;
}

export interface EnrollBiometricResult {
  success: boolean;
  employeeId: string;
  embedding: number[];
  dimensions: number;
  qualityScore: number;
  confidence: number;
  message: string;
}

const BIOMETRIC_SERVICE_URL = (process.env.BIOMETRIC_SERVICE_URL || "").trim();
const BIOMETRIC_API_KEY = (process.env.BIOMETRIC_API_KEY || "").trim();
const BIOMETRIC_TIMEOUT_MS = Number(process.env.BIOMETRIC_TIMEOUT_MS || 10000);

export function isBiometricServiceConfigured(): boolean {
  return Boolean(BIOMETRIC_SERVICE_URL);
}

/**
 * Valida a imagem capturada no ponto contra o template biométrico cadastrado.
 */
export async function verifyFaceBiometrics(params: {
  employeeId: string;
  imageBase64: string;
  referenceEmbedding: number[];
}): Promise<VerifyBiometricResult> {
  if (!BIOMETRIC_SERVICE_URL) {
    throw new HttpsError(
      "failed-precondition",
      "BIOMETRIC_SERVICE_URL não configurado para processamento UniFace no servidor."
    );
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), BIOMETRIC_TIMEOUT_MS);

  try {
    const response = await fetch(`${BIOMETRIC_SERVICE_URL.replace(/\/+$/, "")}/v1/biometrics/verify`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(BIOMETRIC_API_KEY ? { "X-Biometric-Api-Key": BIOMETRIC_API_KEY } : {})
      },
      body: JSON.stringify({
        employee_id: params.employeeId,
        image_base64: params.imageBase64,
        reference_embedding: params.referenceEmbedding
      }),
      signal: controller.signal
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      const errorText = await response.text();
      throw new HttpsError(
        "internal",
        `Falha na validação biométrica do servidor (${response.status}): ${errorText}`
      );
    }

    const data = await response.json() as {
      verified: boolean;
      similarity: number;
      threshold_used: number;
      liveness_passed: boolean;
      quality_score: number;
      reason: string;
      details?: Record<string, unknown>;
    };

    return {
      verified: data.verified,
      similarity: data.similarity,
      thresholdUsed: data.threshold_used,
      livenessPassed: data.liveness_passed,
      qualityScore: data.quality_score,
      reason: data.reason,
      details: data.details
    };
  } catch (error: unknown) {
    clearTimeout(timeoutId);
    if (error instanceof Error && error.name === "AbortError") {
      throw new HttpsError("deadline-exceeded", "Timeout na validação biométrica com o servidor UniFace.");
    }
    if (error instanceof HttpsError) {
      throw error;
    }
    const message = error instanceof Error ? error.message : String(error);
    throw new HttpsError("unavailable", `Erro de comunicação com o serviço biométrico: ${message}`);
  }
}

/**
 * Cadastra uma nova foto facial e retorna o vetor ArcFace 512D.
 */
export async function enrollFaceBiometrics(params: {
  employeeId: string;
  imageBase64: string;
}): Promise<EnrollBiometricResult> {
  if (!BIOMETRIC_SERVICE_URL) {
    throw new HttpsError(
      "failed-precondition",
      "BIOMETRIC_SERVICE_URL não configurado para cadastro UniFace."
    );
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), BIOMETRIC_TIMEOUT_MS);

  try {
    const response = await fetch(`${BIOMETRIC_SERVICE_URL.replace(/\/+$/, "")}/v1/biometrics/enroll`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(BIOMETRIC_API_KEY ? { "X-Biometric-Api-Key": BIOMETRIC_API_KEY } : {})
      },
      body: JSON.stringify({
        employee_id: params.employeeId,
        image_base64: params.imageBase64
      }),
      signal: controller.signal
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      const errorText = await response.text();
      throw new HttpsError(
        "invalid-argument",
        `Erro ao cadastrar biometria facial (${response.status}): ${errorText}`
      );
    }

    const data = await response.json() as {
      success: boolean;
      employee_id: string;
      embedding: number[];
      dimensions: number;
      quality_score: number;
      confidence: number;
      message: string;
    };

    return {
      success: data.success,
      employeeId: data.employee_id,
      embedding: data.embedding,
      dimensions: data.dimensions,
      qualityScore: data.quality_score,
      confidence: data.confidence,
      message: data.message
    };
  } catch (error: unknown) {
    clearTimeout(timeoutId);
    if (error instanceof Error && error.name === "AbortError") {
      throw new HttpsError("deadline-exceeded", "Timeout ao cadastrar biometria no servidor UniFace.");
    }
    if (error instanceof HttpsError) {
      throw error;
    }
    const message = error instanceof Error ? error.message : String(error);
    throw new HttpsError("unavailable", `Erro ao contatar serviço biométrico: ${message}`);
  }
}
