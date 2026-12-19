import type { ComponentProps } from "react";

import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import {
  LiteratureReferences,
} from "@/features/research/components/LiteratureReferences";

import {
  exampleSource,
  examplePassage,
} from "@tests/fixtures/research";

type Props = ComponentProps<typeof LiteratureReferences>;

function setup(overrides: Partial<Props> = {}) {
  const props: Props = {
    sources: [exampleSource],

    expandedIds: [],

    activeCitation: null,

    onTogglePassage: vi.fn(),

    ...overrides,
  };

  render(<LiteratureReferences {...props} />);

  return props;
}

describe("LiteratureReferences", () => {
  it("renders the publication title", () => {
    setup();

    expect(
      screen.getByRole("heading", {
        name: "Example scientific publication",
      }),
    ).toBeInTheDocument();
  });

  it("renders publication authors", () => {
    setup();

    expect(
      screen.getByText("Example A, Example B"),
    ).toBeInTheDocument();
  });

  it("renders the original publication link", () => {
    setup();

    expect(
      screen.getByRole("link", {
        name: "Original publication",
      }),
    ).toHaveAttribute("href", exampleSource.url);
  });

  it("renders the DOI link", () => {
    setup();

    expect(
      screen.getByRole("link", {
        name: "Open DOI",
      }),
    ).toHaveAttribute(
      "href",
      "https://doi.org/10.0000/example",
    );
  });

  it("handles missing publications", () => {
    setup({ sources: [] });

    expect(
      screen.getByText(
        /No supporting publications were returned/,
      ),
    ).toBeInTheDocument();
  });

  it("connects passage expansion to the correct citation", async () => {
    const user = userEvent.setup();

    const props = setup({
      expandedIds: ["S1"],
      activeCitation: "S1",
    });

    expect(
      screen.getByText(examplePassage.text),
    ).toBeInTheDocument();

    await user.click(
      screen.getByRole("button", {
        name: /S1.*Supporting evidence/,
      }),
    );

    expect(props.onTogglePassage)
      .toHaveBeenCalledWith("S1");
  });
});