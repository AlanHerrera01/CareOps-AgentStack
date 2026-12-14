export type HealthStatus = "healthy";

export interface HealthResponse {
  status: HealthStatus;
  service: string;
  version: string;
}
