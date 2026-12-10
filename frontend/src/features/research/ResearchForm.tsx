import { useState } from "react";
import type { FormEvent } from "react";

import {
  Brain,
  ArrowUp,
  LoaderCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

const MAX_QUESTION_LENGTH = 2000;

const exampleQuestions = [
  "What is the relationship between sarcopenia and liver fibrosis in patients with MASLD?",

  "What is the role of GDF15 as a biomarker of liver fibrosis?",

  "What is the relationship between skeletal muscle mass and metabolic liver disease?",
];

interface ResearchFormProps {
  onSubmit: (question: string) => void;
  isPending: boolean;
}

export function ResearchForm({
  onSubmit,
  isPending,
}: ResearchFormProps) {
  const [question, setQuestion] = useState("");

  const normalizedQuestion = question.trim();

  const canSubmit =
    normalizedQuestion.length > 0 &&
    normalizedQuestion.length <= MAX_QUESTION_LENGTH &&
    !isPending;

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!canSubmit) {
      return;
    }

    onSubmit(normalizedQuestion);
  }

  return (
    <section className="space-y-5 rounded-xl border bg-card p-6 md:p-8">
      <div className="flex size-12 items-center justify-center rounded-xl bg-accent">
        <Brain className="size-7 text-citation" />
      </div>

      <div>
        <h2 className="text-xl font-semibold">
          What would you like to research?
        </h2>

        <p className="mt-2 text-sm text-muted-foreground">
          Ask a scientific question. DataDoc will
          retrieve and assess relevant evidence.
        </p>
      </div>

      <form onSubmit={handleSubmit}>
        <div className="rounded-xl border bg-background p-3">
          <Textarea
            value={question}
            onChange={(event) =>
              setQuestion(event.target.value)
            }
            placeholder="Enter your scientific research question..."
            aria-label="Scientific research question"
            maxLength={MAX_QUESTION_LENGTH}
            disabled={isPending}
            className="min-h-28 resize-y border-0 shadow-none"
          />

          <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-muted-foreground">
              {question.length.toLocaleString()} /{" "}
              {MAX_QUESTION_LENGTH.toLocaleString()}
            </span>

            <Button
              type="submit"
              disabled={!canSubmit}
            >
              {isPending ? (
                <>
                  <LoaderCircle className="size-4 animate-spin" />
                  Researching...
                </>
              ) : (
                <>
                  Research
                  <ArrowUp className="size-4" />
                </>
              )}
            </Button>
          </div>
        </div>
      </form>

      <div className="space-y-3">
        <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
          Example questions
        </p>

        <div className="grid gap-2">
          {exampleQuestions.map((example) => (
            <button
              key={example}
              type="button"
              disabled={isPending}
              onClick={() => setQuestion(example)}
              className="rounded-lg border bg-background px-4 py-3 text-left text-sm text-muted-foreground transition-colors hover:border-primary hover:text-foreground disabled:opacity-50"
            >
              {example}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}