import {
  describe,
  expect,
  it,
  vi,
} from "vitest";

import {
  render,
  screen,
} from "@testing-library/react";

import userEvent from "@testing-library/user-event";

import type {
  SupportingPassage as PassageData,
} from "@/api/research";

import {
  SupportingPassage,
} from "@/features/research/components/SupportingPassage";

const passage: PassageData = {
  source_id: "S1",

  chunk_id: "PMC123456_1",

  text: "Example scientific supporting evidence.",

  source_type: "local_full_text",

  discovery_method: "local_retrieval",

  page: 4,

  page_label: "5",
};

describe("SupportingPassage", () => {
  it("renders the citation identifier", () => {
    render(
      <SupportingPassage
        passage={passage}
        isExpanded={false}
        isHighlighted={false}
        onToggle={vi.fn()}
      />,
    );

    expect(
      screen.getByText("[S1]"),
    ).toBeInTheDocument();
  });

  it("hides evidence when collapsed", () => {
    render(
      <SupportingPassage
        passage={passage}
        isExpanded={false}
        isHighlighted={false}
        onToggle={vi.fn()}
      />,
    );

    expect(
      screen.queryByText(passage.text),
    ).not.toBeInTheDocument();
  });

  it("displays exact evidence when expanded", () => {
    render(
      <SupportingPassage
        passage={passage}
        isExpanded={true}
        isHighlighted={false}
        onToggle={vi.fn()}
      />,
    );

    expect(
      screen.getByText(passage.text),
    ).toBeInTheDocument();
  });

  it("calls the toggle handler when clicked", async () => {
    const user = userEvent.setup();

    const onToggle = vi.fn();

    render(
      <SupportingPassage
        passage={passage}
        isExpanded={false}
        isHighlighted={false}
        onToggle={onToggle}
      />,
    );

    await user.click(
      screen.getByRole("button"),
    );

    expect(onToggle)
      .toHaveBeenCalledTimes(1);
  });

  it("displays the provided page label", () => {
    render(
      <SupportingPassage
        passage={passage}
        isExpanded={false}
        isHighlighted={false}
        onToggle={vi.fn()}
      />,
    );

    expect(
      screen.getByText(/Page 5/),
    ).toBeInTheDocument();
  });

  it("converts zero-based page numbers when no label exists", () => {
    render(
      <SupportingPassage
        passage={{
          ...passage,
          page: 0,
          page_label: null,
        }}
        isExpanded={false}
        isHighlighted={false}
        onToggle={vi.fn()}
      />,
    );

    expect(
      screen.getByText(/Page 1/),
    ).toBeInTheDocument();
  });
});