import { describe, expect, it } from "vitest";

import {
  render,
  screen,
} from "@testing-library/react";

import {
  ResearchWarnings,
} from "@/features/research/components/ResearchWarnings";

describe("ResearchWarnings", () => {
  it("renders nothing when warnings are empty", () => {
    const { container } = render(
      <ResearchWarnings warnings={[]} />,
    );

    expect(container).toBeEmptyDOMElement();
  });

  it("renders a single warning", () => {
    render(
      <ResearchWarnings
        warnings={["External search unavailable."]}
      />,
    );

    expect(
      screen.getByText("External search unavailable."),
    ).toBeInTheDocument();
  });

  it("renders multiple warnings", () => {
    render(
      <ResearchWarnings
        warnings={[
          "External search unavailable.",
          "Publication metadata incomplete.",
        ]}
      />,
    );

    expect(
      screen.getByText("External search unavailable."),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Publication metadata incomplete."),
    ).toBeInTheDocument();
  });

  it("preserves the original warning text", () => {
    const warning = "PMC123456: metadata unavailable.";

    render(
      <ResearchWarnings warnings={[warning]} />,
    );

    expect(
      screen.getByText(warning, { exact: true }),
    ).toBeInTheDocument();
  });
});