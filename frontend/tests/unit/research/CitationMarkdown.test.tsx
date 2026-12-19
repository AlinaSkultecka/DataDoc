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

import {
  CitationMarkdown,
} from "@/features/research/components/CitationMarkdown";

describe("CitationMarkdown", () => {
  it("renders ordinary answer text", () => {
    render(
      <CitationMarkdown
        answer="Scientific research answer."
        citationIds={[]}
        onCitationClick={vi.fn()}
      />,
    );

    expect(
      screen.getByText("Scientific research answer."),
    ).toBeInTheDocument();
  });

  it("renders a valid citation as a button", () => {
    render(
      <CitationMarkdown
        answer="Research evidence [S1]"
        citationIds={["S1"]}
        onCitationClick={vi.fn()}
      />,
    );

    expect(
      screen.getByRole("button", {
        name: "View supporting passage S1",
      }),
    ).toBeInTheDocument();
  });

  it("calls the citation handler with the correct ID", async () => {
    const user = userEvent.setup();

    const onCitationClick = vi.fn();

    render(
      <CitationMarkdown
        answer="Research evidence [S2]"
        citationIds={["S2"]}
        onCitationClick={onCitationClick}
      />,
    );

    await user.click(
      screen.getByRole("button", {
        name: "View supporting passage S2",
      }),
    );

    expect(onCitationClick)
      .toHaveBeenCalledTimes(1);

    expect(onCitationClick)
      .toHaveBeenCalledWith("S2");
  });

  it("does not make unknown citations interactive", () => {
    render(
      <CitationMarkdown
        answer="Unknown evidence [S99]"
        citationIds={["S1"]}
        onCitationClick={vi.fn()}
      />,
    );

    expect(
      screen.queryByRole("button"),
    ).not.toBeInTheDocument();

    expect(
      screen.getByText(/S99/),
    ).toBeInTheDocument();
  });

  it("supports multiple citations", () => {
    render(
      <CitationMarkdown
        answer="Evidence [S1] and [S4]"
        citationIds={["S1", "S4"]}
        onCitationClick={vi.fn()}
      />,
    );

    expect(
      screen.getAllByRole("button"),
    ).toHaveLength(2);
  });

  it("supports repeated citation IDs", () => {
    render(
      <CitationMarkdown
        answer="Evidence [S1]. More evidence [S1]."
        citationIds={["S1"]}
        onCitationClick={vi.fn()}
      />,
    );

    expect(
      screen.getAllByRole("button", {
        name: "View supporting passage S1",
      }),
    ).toHaveLength(2);
  });

  it("preserves Markdown formatting", () => {
    render(
      <CitationMarkdown
        answer={"## Findings\n\n**Important evidence** [S1]"}
        citationIds={["S1"]}
        onCitationClick={vi.fn()}
      />,
    );

    expect(
      screen.getByRole("heading", {
        name: "Findings",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Important evidence").tagName,
    ).toBe("STRONG");
  });

  it("does not transform citations inside inline code", () => {
    render(
      <CitationMarkdown
        answer={"Example: `[S1]`"}
        citationIds={["S1"]}
        onCitationClick={vi.fn()}
      />,
    );

    expect(
      screen.queryByRole("button"),
    ).not.toBeInTheDocument();

    expect(
      screen.getByText("[S1]").tagName,
    ).toBe("CODE");
  });
});