import { useMutation } from "@tanstack/react-query";

import { runResearch } from "@/api/research";

export function useResearch() {
  return useMutation({
    mutationKey: ["research"],
    mutationFn: runResearch,
    retry: false,
    gcTime: 0,
  });
}