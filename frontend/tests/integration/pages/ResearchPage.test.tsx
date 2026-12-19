import {
  describe,
  expect,
  it,
} from "vitest";

import {
  screen,
  waitFor,
} from "@testing-library/react";

import userEvent from "@testing-library/user-event";

import {
  http,
  HttpResponse,
  delay,
} from "msw";

import { ResearchPage } from "@/pages/ResearchPage";

import { renderWithProviders } from "@tests/test-utils";
import { server } from "@tests/mocks/server";
import { API_URL } from "@tests/mocks/handlers";

import {
  exampleResearch,
  exampleSource,
  examplePassage,
} from "@tests/fixtures/research";


const RESEARCH_URL = `${API_URL}/api/v1/research`;

const QUESTION =
  "What is the relationship between sarcopenia and liver fibrosis?";


// Submit a question using the actual research form.
async function submitQuestion(
  question: string = QUESTION,
) {
  const user = userEvent.setup();

  const input = screen.getByRole("textbox", {
    name: "Scientific research question",
  });

  await user.clear(input);
  await user.type(input, question);

  const submitButton = screen.getByRole("button", {
    name: /start research/i,
  });

  await user.click(submitButton);

  return user;
}


describe("ResearchPage integration", () => {

  it("displays the research form", () => {
    renderWithProviders(<ResearchPage />);

    expect(
      screen.getByRole("textbox", {
        name: "Scientific research question",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", {
        name: /start research/i,
      }),
    ).toBeInTheDocument();
  });


  it("submits the correct research question", async () => {
    let receivedQuestion: string | undefined;

    server.use(
      http.post(RESEARCH_URL, async ({ request }) => {
        const body = (await request.json()) as {
          question: string;
        };

        receivedQuestion = body.question;

        return HttpResponse.json({
          ...exampleResearch,
          question: body.question,
        });
      }),
    );

    renderWithProviders(<ResearchPage />);

    await submitQuestion();

    await waitFor(() => {
      expect(receivedQuestion).toBe(QUESTION);
    });
  });


  it("displays a loading indicator during research", async () => {
    server.use(
      http.post(RESEARCH_URL, async () => {
        await delay(500);

        return HttpResponse.json(exampleResearch);
      }),
    );

    renderWithProviders(<ResearchPage />);

    await submitQuestion();

    expect(
      await screen.findByRole("status"),
    ).toBeInTheDocument();

    await screen.findByText(
      exampleSource.title!,
    );
  });


  it("displays the generated research answer", async () => {
    renderWithProviders(<ResearchPage />);

    await submitQuestion();

    expect(
      await screen.findByText(
        /Example research finding/,
      ),
    ).toBeInTheDocument();
  });


  it("displays supporting scientific publications", async () => {
    renderWithProviders(<ResearchPage />);

    await submitQuestion();

    expect(
      await screen.findByText(
        exampleSource.title!,
      ),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("link", {
        name: /original publication/i,
      }),
    ).toHaveAttribute(
      "href",
      exampleSource.url,
    );
  });


  it("expands a supporting passage when a citation is clicked", async () => {
    renderWithProviders(<ResearchPage />);

    const user = await submitQuestion();

    const citation = await screen.findByRole(
      "button",
      {
        name: "View supporting passage S1",
      },
    );

    await user.click(citation);

    expect(
      await screen.findByText(examplePassage.text),
    ).toBeInTheDocument();
  });


  it("handles insufficient scientific evidence", async () => {
    server.use(
      http.post(RESEARCH_URL, () => {
        return HttpResponse.json({
          ...exampleResearch,
          answer:
            "Insufficient evidence to answer this question.",
          evidence_sufficient: false,
          literature_sources: [],
        });
      }),
    );

    renderWithProviders(<ResearchPage />);

    await submitQuestion();

    expect(
      await screen.findByText(
        "Insufficient evidence to answer this question.",
      ),
    ).toBeInTheDocument();
  });


  it("displays a backend error", async () => {
    server.use(
      http.post(RESEARCH_URL, () => {
        return HttpResponse.json(
          {
            detail: "Research request failed.",
          },
          {
            status: 500,
          },
        );
      }),
    );

    renderWithProviders(<ResearchPage />);

    await submitQuestion();

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent(
      "Research request failed.",
    );
  });


  it("handles a network failure", async () => {
    server.use(
      http.post(RESEARCH_URL, () => {
        return HttpResponse.error();
      }),
    );

    renderWithProviders(<ResearchPage />);

    await submitQuestion();

    expect(
      await screen.findByRole("alert"),
    ).toBeInTheDocument();
  });


  it("clears previous research results", async () => {
    renderWithProviders(<ResearchPage />);

    const user = await submitQuestion();

    // Wait until the research answer is displayed.
    await screen.findByText(
      /Example research finding/,
    );

    // Start a new research question.
    const newQuestionButton = screen.getByRole(
      "button",
      {
        name: /ask new question/i,
      },
    );

    await user.click(newQuestionButton);

    // Verify that the previous answer is removed.
    await waitFor(() => {
      expect(
        screen.queryByText(
          /Example research finding/,
        ),
      ).not.toBeInTheDocument();
    });

    // Verify that the research form is displayed again.
    expect(
      screen.getByRole("textbox", {
        name: "Scientific research question",
      }),
    ).toBeInTheDocument();

    // Verify that the previous question is cleared.
    expect(
      screen.getByRole("textbox", {
        name: "Scientific research question",
      }),
    ).toHaveValue("");

    // Verify that an empty question cannot be submitted.
    expect(
      screen.getByRole("button", {
        name: /start research/i,
      }),
    ).toBeDisabled();
  });

});