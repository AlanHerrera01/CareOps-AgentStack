import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { listIncidents } from "@/services/incidents";
import type { IncidentFilters } from "@/types/incidents";

export function incidentsQueryKey(filters: IncidentFilters) {
  return ["incidents", filters] as const;
}

export function useIncidents(filters: IncidentFilters) {
  return useQuery({
    queryKey: incidentsQueryKey(filters),
    queryFn: ({ signal }) => listIncidents(filters, signal),
    placeholderData: keepPreviousData,
    staleTime: 30_000,
  });
}
