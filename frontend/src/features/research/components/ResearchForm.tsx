import { useState, type FormEvent } from "react";

import {
  Brain,
  Search,
  ArrowUpRight,
  LoaderCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";


const MAX_QUESTION_LENGTH = 2000;

const EXAMPLE_QUESTIONS = [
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
  const [validation, setValidation] = useState("");


  // Validate and submit the research question.
  function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (isPending) {
      return;
    }

    const value = question.trim();

    setValidation("");

    if (!value) {
      setValidation(
        "Please enter a scientific question.",
      );
      return;
    }

    if (value.length > MAX_QUESTION_LENGTH) {
      setValidation(
        "The question must not exceed 2,000 characters.",
      );
      return;
    }

    onSubmit(value);
  }


  // Populate the input with an example question.
  function handleExample(example: string) {
    setQuestion(example);
    setValidation("");
  }


  return (
    <section className="research-form">

      {/* Research form header */}
      <div className="research-form-header">

        <div className="icon-box-large">
          <Brain className="section-icon-large" />
        </div>

        <div>
          <h2 className="research-form-title">
            What would you like to research?
          </h2>

          <p className="research-form-description">
            Ask a scientific question. DataDoc will
            retrieve and assess relevant evidence.
          </p>
        </div>

      </div>


      {/* Scientific question form */}
      <form
        onSubmit={handleSubmit}
        className="form-layout"
        noValidate
      >

        {/* Question input */}
        <textarea
          id="research-question"
          aria-label="Scientific research question"
          aria-invalid={Boolean(validation)}
          aria-describedby={
            validation
              ? "research-validation"
              : undefined
          }
          className="form-textarea research-textarea"
          placeholder="Enter your scientific research question..."
          rows={3}
          maxLength={MAX_QUESTION_LENGTH}
          value={question}
          disabled={isPending}
          onChange={(event) => {
            setQuestion(event.target.value);
            setValidation("");
          }}
        />


        {/* Character counter and submit button */}
        <div className="form-actions">

          <span className="character-counter">
            {question.length.toLocaleString()} /{" "}
            {MAX_QUESTION_LENGTH.toLocaleString()}
          </span>

          <Button
            type="submit"
            className="research-submit"
            disabled={
              isPending || !question.trim()
            }
          >
            {isPending ? (
              <>
                <LoaderCircle className="size-4 animate-spin" />

                Researching...
              </>
            ) : (
              <>
                <Search className="size-4" />

                Start research
              </>
            )}
          </Button>

        </div>


        {/* Validation message */}
        {validation && (
          <p
            id="research-validation"
            role="alert"
            className="alert-error"
          >
            {validation}
          </p>
        )}

      </form>


      <div className="section-divider" />


      {/* Example scientific questions */}
      <div className="example-questions">

        <h3 className="form-label">
          Example questions
        </h3>

        {EXAMPLE_QUESTIONS.map((example) => (
          <button
            key={example}
            type="button"
            className="example-question"
            disabled={isPending}
            onClick={() => handleExample(example)}
          >
            <span className="example-question-content">

              <span>
                {example}
              </span>

              <ArrowUpRight className="section-icon" />

            </span>
          </button>
        ))}

      </div>

    </section>
  );
}