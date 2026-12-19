import { useState, type FormEvent } from "react";

import {
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";

import {
  ingestArticle,
  ingestBatch,
  ingestTopic,
  type ArticleIngestionResponse,
  type BatchIngestionResponse,
} from "@/api/ingestion";

import { getErrorMessage } from "@/api/errors";

type Mode = "article" | "batch" | "topic";

type Job = {
  mode: Mode;
  text: string;
  limit: number;
};

export function IngestionPage() {
  const [mode, setMode] = useState<Mode>("article");
  const [text, setText] = useState("");
  const [limit, setLimit] = useState(5);
  const [validation, setValidation] = useState("");

  const cache = useQueryClient();

  // Display the appropriate input label.
  const fieldLabel =
    mode === "topic"
      ? "Scientific topic"
      : mode === "batch"
        ? "PMCIDs (comma or newline separated)"
        : "PMCID";

  // Submit ingestion requests to the backend.
  const mutation = useMutation<
    ArticleIngestionResponse | BatchIngestionResponse,
    Error,
    Job
  >({
    retry: false,

    mutationFn: (job) =>
      job.mode === "article"
        ? ingestArticle({
            pmcid: job.text,
          })
        : job.mode === "batch"
          ? ingestBatch({
              pmcids: job.text.split(/[\s,;]+/),
            })
          : ingestTopic({
              query: job.text,
              retmax: job.limit,
            }),

    // Refresh article and statistics queries.
    onSettled: async () => {
      await Promise.all(
        ["articles", "article", "statistics"].map(
          (key) =>
            cache.invalidateQueries({
              queryKey: [key],
            }),
        ),
      );
    },
  });

  // Validate and submit the ingestion form.
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (mutation.isPending) return;

    mutation.reset();
    setValidation("");

    const value = text.trim();

    const ids = value
      .toUpperCase()
      .split(/[\s,;]+/)
      .filter(Boolean);

    // Validate single and batch ingestion.
    if (
      mode !== "topic" &&
      (
        !ids.length ||
        ids.some((id) => !/^PMC[0-9]{1,27}$/.test(id)) ||
        ids.length > (mode === "article" ? 1 : 20)
      )
    ) {
      setValidation(
        "Enter valid PMCIDs: one for single ingestion or up to 20 for batch ingestion.",
      );

      return;
    }

    // Validate topic ingestion.
    if (
      mode === "topic" &&
      (
        !value ||
        value.length > 500 ||
        !Number.isInteger(limit) ||
        limit < 1 ||
        limit > 10
      )
    ) {
      setValidation(
        "Enter a topic of 1–500 characters and a limit of 1–10.",
      );

      return;
    }

    mutation.mutate({
      mode,
      text:
        mode === "topic"
          ? value
          : [...new Set(ids)].join(","),
      limit,
    });
  }

  // Change ingestion mode and reset the form.
  function handleModeChange(newMode: Mode) {
    setMode(newMode);
    setText("");
    setValidation("");
    mutation.reset();
  }

  // Prepare ingestion results for the table.
  const result = mutation.data;

  const rows = result
    ? "articles" in result
      ? result.articles
      : [result]
    : [];

  return (
    <div className="page-container">

      {/* Page header */}
      <header>
        <h1 className="page-title">
          Ingestion dashboard
        </h1>

        <p className="page-description">
          Discover, download and index scientific publications.
        </p>
      </header>

      {/* Ingestion form */}
      <section className="panel space-y-4">

        {/* Ingestion mode selector */}
        <div className="mode-selector">
          {(["article", "batch", "topic"] as const).map(
            (item) => (
              <button
                key={item}
                type="button"
                disabled={mutation.isPending}
                aria-pressed={mode === item}
                className="mode-button"
                onClick={() => handleModeChange(item)}
              >
                {item === "article"
                  ? "Single publication"
                  : item === "batch"
                    ? "Batch import"
                    : "Research topic"}
              </button>
            ),
          )}
        </div>

        <div className="section-divider" />

        {/* Ingestion input */}
        <form
          onSubmit={submit}
          noValidate
          className="form-layout"
        >
          <div className="form-field">
            <label
              htmlFor="ingestion-input"
              className="form-label"
            >
              {fieldLabel}
            </label>

            <textarea
              id="ingestion-input"
              aria-label={fieldLabel}
              aria-invalid={Boolean(validation)}
              aria-describedby={
                validation
                  ? "ingestion-validation"
                  : undefined
              }
              className="form-textarea"
              rows={mode === "batch" ? 5 : 2}
              value={text}
              onChange={(event) => {
                setText(event.target.value);
                setValidation("");
              }}
              disabled={mutation.isPending}
              required
              maxLength={mode === "topic" ? 500 : 1000}
              placeholder={
                mode === "topic"
                  ? "MASLD liver fibrosis"
                  : "PMC11730808"
              }
            />
          </div>

          {/* Maximum number of publications */}
          {mode === "topic" && (
            <div className="form-field">
              <label
                htmlFor="publication-limit"
                className="form-label"
              >
                Maximum publications
              </label>

              <input
                id="publication-limit"
                className="form-input"
                type="number"
                min={1}
                max={10}
                value={limit}
                disabled={mutation.isPending}
                onChange={(event) => {
                  setLimit(Number(event.target.value));
                  setValidation("");
                }}
              />
            </div>
          )}

          {/* Ingestion information */}
          <p className="helper-text">
            Ingestion may use paid embedding services and take
            several minutes. Results appear when the request
            completes.
          </p>

          {/* Submit button */}
          <button
            type="submit"
            disabled={mutation.isPending}
            className="btn-primary"
          >
            {mutation.isPending
              ? "Ingestion running…"
              : "Start ingestion"}
          </button>
        </form>

        {/* Validation feedback */}
        {validation && (
          <p
            id="ingestion-validation"
            role="alert"
            className="alert-error"
          >
            {validation}
          </p>
        )}

        {/* API error */}
        {mutation.isError && (
          <p
            role="alert"
            className="alert-error"
          >
            {getErrorMessage(mutation.error)}.
            Check the article library before retrying.
          </p>
        )}

        {/* Loading state */}
        {mutation.isPending && (
          <p
            role="status"
            className="loading-state"
          >
            Waiting for the server. Do not submit another job.
          </p>
        )}
      </section>

      {/* Ingestion results */}
      {result && (
        <section
          className="panel space-y-3"
          aria-live="polite"
        >
          <h2 className="section-title">
            Ingestion results
          </h2>

          <p className="muted-text break-all">
            Namespace: {result.namespace}
          </p>

          {/* Batch ingestion summary */}
          {"articles" in result && (
            <div className="ingestion-summary">
              <span>Indexed: {result.indexed}</span>

              <span>Skipped: {result.skipped}</span>

              <span>Failed: {result.failed}</span>

              <span>
                New chunks: {result.chunks_indexed}
              </span>
            </div>
          )}

          {/* Publication results table */}
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th scope="col">PMCID</th>
                  <th scope="col">Status</th>
                  <th scope="col">Chunks</th>
                  <th scope="col">Details</th>
                </tr>
              </thead>

              <tbody>
                {rows.map((row, index) => (
                  <tr key={`${row.pmcid}-${index}`}>
                    <td>{row.pmcid}</td>

                    <td>{row.status}</td>

                    <td>{row.chunk_count}</td>

                    <td className="break-words">
                      {row.error ?? "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}