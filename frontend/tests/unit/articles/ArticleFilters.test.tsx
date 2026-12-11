import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import {
  ArticleFilters,
} from "@/features/articles/components/ArticleFilters";

function setup(search = "", status: "" | "indexed" = "") {
  const props = {
    search,
    status,
    onSearchChange: vi.fn(),
    onStatusChange: vi.fn(),
    onReset: vi.fn(),
  };

  render(<ArticleFilters {...props} />);

  return props;
}

describe("ArticleFilters", () => {
  it("renders the search input", () => {
    setup();

    expect(
      screen.getByRole("textbox", {
        name: "Search publications",
      }),
    ).toBeInTheDocument();
  });

  it("displays the current search value", () => {
    setup("PMC123456");

    expect(
      screen.getByRole("textbox"),
    ).toHaveValue("PMC123456");
  });

  it("calls the search handler when typing", async () => {
    const user = userEvent.setup();
    const props = setup();

    await user.type(
      screen.getByRole("textbox"),
      "P",
    );

    expect(props.onSearchChange)
      .toHaveBeenCalledWith("P");
  });

  it("calls the status handler when selecting a status", async () => {
    const user = userEvent.setup();
    const props = setup();

    await user.selectOptions(
      screen.getByRole("combobox"),
      "indexed",
    );

    expect(props.onStatusChange)
      .toHaveBeenCalledWith("indexed");
  });

  it("disables reset when no filters are active", () => {
    setup();

    expect(
      screen.getByRole("button", { name: "Reset" }),
    ).toBeDisabled();
  });

  it("calls reset when filters are active", async () => {
    const user = userEvent.setup();
    const props = setup("PMC123456", "indexed");

    await user.click(
      screen.getByRole("button", { name: "Reset" }),
    );

    expect(props.onReset)
      .toHaveBeenCalledTimes(1);
  });
});