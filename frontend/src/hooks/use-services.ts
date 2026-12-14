import { useQuery } from "@tanstack/react-query";

import { listServices } from "@/services/catalog";

export const servicesQueryKey = ["services"] as const;

export function useServices() {
  return useQuery({
    queryKey: servicesQueryKey,
    queryFn: ({ signal }) => listServices(signal),
    staleTime: 60_000,
  });
}
