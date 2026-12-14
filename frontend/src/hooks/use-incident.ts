import { useQuery } from "@tanstack/react-query";

import { getIncident } from "@/services/incidents";

export function incidentQueryKey(incidentId: string) {
  return ["incident", incidentId] as const;
}

export function useIncident(incidentId: string) {
  return useQuery({
    queryKey: incidentQueryKey(incidentId),
    queryFn: ({ signal }) => getIncident(incidentId, signal),
    enabled: incidentId !== "",
    staleTime: 30_000,
  });
}
