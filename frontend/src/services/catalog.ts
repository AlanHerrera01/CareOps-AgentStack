import { HttpError, getJson } from "@/services/http";
import {
  camelizeKeys,
  isInteger,
  isNonEmptyString,
  isOneOf,
  isRecord,
  isStringArray,
} from "@/services/parsing";
import type { Criticality, Service, ServiceListResponse } from "@/types/catalog";

const CRITICALITIES: readonly Criticality[] = ["critical", "high", "medium", "low"];

export function parseService(payload: unknown): Service | null {
  if (!isRecord(payload)) {
    return null;
  }

  const { id, name, tier, criticality, description, dependsOn } = payload;

  if (
    !isNonEmptyString(id) ||
    !isNonEmptyString(name) ||
    !isNonEmptyString(description) ||
    !isInteger(tier, 1) ||
    tier > 3 ||
    !isOneOf(criticality, CRITICALITIES) ||
    !isStringArray(dependsOn)
  ) {
    return null;
  }

  return { id, name, tier, criticality, description, dependsOn };
}

export function parseServiceList(payload: unknown): ServiceListResponse | null {
  if (!isRecord(payload) || !Array.isArray(payload.items) || !isInteger(payload.total, 0)) {
    return null;
  }

  const items: Service[] = [];
  for (const item of payload.items) {
    const service = parseService(item);
    if (!service) {
      return null;
    }
    items.push(service);
  }

  if (items.length !== payload.total) {
    return null;
  }

  return { items, total: payload.total };
}

export async function listServices(signal?: AbortSignal): Promise<ServiceListResponse> {
  const parsed = parseServiceList(camelizeKeys(await getJson("/api/v1/services", signal)));
  if (!parsed) {
    throw new HttpError("invalid_response");
  }
  return parsed;
}

export async function getService(serviceId: string, signal?: AbortSignal): Promise<Service> {
  const path = `/api/v1/services/${encodeURIComponent(serviceId)}`;
  const parsed = parseService(camelizeKeys(await getJson(path, signal)));
  if (!parsed) {
    throw new HttpError("invalid_response");
  }
  return parsed;
}
