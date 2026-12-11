import type { ComponentProps } from "react";

import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import {
  ArticlePagination,
} from "@/features/articles/components/ArticlePagination";

type Props = ComponentProps<typeof ArticlePagination>;

function setup(overrides: Partial<Props> = {}) {
  const props: Props = {
    page: 1,
    pageSize: 5,
    total: 7,
    totalPages: 2,
    isFetching: false,
    onPageChange: vi.fn(),
    onPageSizeChange: vi.fn(),
    ...overrides,
  };

  render(<ArticlePagination {...props} />);

  return props;
}

describe("ArticlePagination", () => {
  it("displays the correct publication range", () => {
    setup();

    expect(
      screen.getByText("Showing 1–5 of 7 publications"),
    ).toBeInTheDocument();
  });

  it("disables backward navigation on the first page", () => {
    setup();

    expect(
      screen.getByRole("button", { name: "First page" }),
    ).toBeDisabled();

    expect(
      screen.getByRole("button", { name: "Previous page" }),
    ).toBeDisabled();
  });

  it("disables forward navigation on the last page", () => {
    setup({ page: 2 });

    expect(
      screen.getByRole("button", { name: "Next page" }),
    ).toBeDisabled();

    expect(
      screen.getByRole("button", { name: "Last page" }),
    ).toBeDisabled();
  });

  it("navigates to the next page", async () => {
    const user = userEvent.setup();
    const props = setup();

    await user.click(
      screen.getByRole("button", { name: "Next page" }),
    );

    expect(props.onPageChange).toHaveBeenCalledWith(2);
  });

  it("navigates to the previous page", async () => {
    const user = userEvent.setup();
    const props = setup({ page: 2 });

    await user.click(
      screen.getByRole("button", { name: "Previous page" }),
    );

    expect(props.onPageChange).toHaveBeenCalledWith(1);
  });

  it("changes the page size", async () => {
    const user = userEvent.setup();
    const props = setup();

    await user.selectOptions(
      screen.getByRole("combobox"),
      "20",
    );

    expect(props.onPageSizeChange)
      .toHaveBeenCalledWith(20);
  });

  it("handles an empty publication list", () => {
    setup({
      total: 0,
      totalPages: 0,
    });

    expect(
      screen.getByText("Showing 0–0 of 0 publications"),
    ).toBeInTheDocument();
  });

  it("disables navigation while fetching", () => {
    setup({ isFetching: true });

    for (const button of screen.getAllByRole("button")) {
      expect(button).toBeDisabled();
    }

    expect(
      screen.getByRole("combobox"),
    ).toBeDisabled();
  });
});