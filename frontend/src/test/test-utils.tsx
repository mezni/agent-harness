
import type { ReactNode } from "react";
import { MemoryRouter } from "react-router";

interface TestWrapperProps {
  children: ReactNode;
}

export function TestWrapper({ children }: TestWrapperProps) {
  return (
    <MemoryRouter>
      {children}
    </MemoryRouter>
  );
}

