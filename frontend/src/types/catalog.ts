export type Criticality = "critical" | "high" | "medium" | "low";

export interface Service {
  id: string;
  name: string;
  tier: number;
  criticality: Criticality;
  description: string;
  dependsOn: string[];
}

export interface ServiceListResponse {
  items: Service[];
  total: number;
}
