export type HealthStatus = "ok";

export interface HealthResponse {
  status: HealthStatus;
  service: string;
  version: string;
  environment: string;
}

export type HealthCheckFailureReason = "network" | "unexpected_status" | "invalid_response";
