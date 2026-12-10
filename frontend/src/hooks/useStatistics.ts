import { useQuery } from "@tanstack/react-query";

import { getStatistics } from "@/api/statistics";

export function useStatistics() {
  return useQuery({
    queryKey: ["statistics"],
    queryFn: getStatistics,
    staleTime: 30_000,
  });
}