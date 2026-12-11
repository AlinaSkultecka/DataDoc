import type {
  ReactElement,
  ReactNode,
} from "react";

import {
  render,
} from "@testing-library/react";

import {
  QueryClient,
  QueryClientProvider,
} from "@tanstack/react-query";

import {
  MemoryRouter,
} from "react-router-dom";

export function createTestQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        gcTime: 0,
        staleTime: 0,
        refetchOnWindowFocus: false,
      },

      mutations: {
        retry: false,
      },
    },
  });
}

export function renderWithProviders(
  component: ReactElement,
  initialRoute = "/",
) {
  const queryClient = createTestQueryClient();

  function Wrapper({
    children,
  }: {
    children: ReactNode;
  }) {
    return (
      <QueryClientProvider client={queryClient}>
        <MemoryRouter
          initialEntries={[initialRoute]}
        >
          {children}
        </MemoryRouter>
      </QueryClientProvider>
    );
  }

  return {
    ...render(component, {
      wrapper: Wrapper,
    }),

    queryClient,
  };
}