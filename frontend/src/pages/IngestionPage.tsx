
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

const inputClass =
  "w-full rounded-md border bg-background p-3";

export function IngestionPage() {
  const [mode, setMode] = useState<Mode>("article");
  const [text, setText] = useState("");
  const [limit, setLimit] = useState(5);
  const [validation, setValidation] = useState("");

  const cache = useQueryClient();

  const fieldLabel =
    mode === "topic"
      ? "Scientific topic"
      : mode === "batch"
        ? "PMCIDs (comma or newline separated)"
        : "PMCID";

  const mutation = useMutation<
    ArticleIngestionResponse | BatchIngestionResponse,
    Error,
    Job
  >({
    retry: false,

    mutationFn: (job) =>
      job.mode === "article"
        ? ingestArticle({ pmcid: job.text })
        : job.mode === "batch"
          ? ingestBatch({
              pmcids: job.text.split(/[\s,;]+/),
            })
          : ingestTopic({
              query: job.text,
              retmax: job.limit,
            }),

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

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    if (mutation.isPending) return;

    mutation.reset();
    setValidation("");

    const value = text.trim();

    const ids = value
      .toUpperCase()
      .split(/[\s,;]+/)
      .filter(Boolean);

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

  const result = mutation.data;

  const rows = result
    ? "articles" in result
      ? result.articles
      : [result]
    : [];

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-semibold">
          Ingestion dashboard
        </h1>

        <p className="text-muted-foreground">
          Discover, download and index scientific publications.
        </p>
      </header>

      <section className="rounded-xl border bg-card p-5 space-y-4">
        <div className="flex flex-wrap gap-2">
          {(["article", "batch", "topic"] as const).map(
            (m) => (
              <button
                key={m}
                type="button"
                disabled={mutation.isPending}
                aria-pressed={mode === m}
                className={`rounded-md border px-4 py-2 ${
                  mode === m
                    ? "bg-primary text-primary-foreground"
                    : ""
                }`}
                onClick={() => {
                  setMode(m);
                  setText("");
                  setValidation("");
                  mutation.reset();
                }}
              >
                {m === "article"
                  ? "Single publication"
                  : m === "batch"
                    ? "Batch import"
                    : "Research topic"}
              </button>
            ),
          )}
        </div>

        {/* Use custom validation instead of browser popups. */}
        <form
          onSubmit={submit}
          noValidate
          className="space-y-4"
        >
          <div className="space-y-2">
            <label
              htmlFor="ingestion-input"
              className="block"
            >
              {fieldLabel}
            </label>

            <textarea
              id="ingestion-input"
              aria-label={fieldLabel}
              aria-invalid={Boolean(validation)}
              aria-describedby={
                validation ? "ingestion-validation" : undefined
              }
              className={inputClass}
              rows={mode === "batch" ? 5 : 2}
              value={text}
              onChange={(e) => {
                setText(e.target.value);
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

          {mode === "topic" && (
            <div className="space-y-2">
              <label
                htmlFor="publication-limit"
                className="block"
              >
                Maximum publications
              </label>

              <input
                id="publication-limit"
                className={inputClass}
                type="number"
                min={1}
                max={10}
                value={limit}
                disabled={mutation.isPending}
                onChange={(e) => {
                  setLimit(Number(e.target.value));
                  setValidation("");
                }}
              />
            </div>
          )}

          <p className="text-sm text-muted-foreground">
            Ingestion may use paid embedding services and take
            several minutes. Results appear when the request
            completes.
          </p>

          <button
            disabled={mutation.isPending}
            className="rounded-md bg-primary px-4 py-2 text-primary-foreground disabled:opacity-50"
            type="submit"
          >
            {mutation.isPending
              ? "Ingestion running…"
              : "Start ingestion"}
          </button>
        </form>

        {validation && (
          <p
            id="ingestion-validation"
            role="alert"
            className="text-red-500"
          >
            {validation}
          </p>
        )}

        {mutation.isError && (
          <p role="alert" className="text-red-500">
            {getErrorMessage(mutation.error)}.
            Check the article library before retrying.
          </p>
        )}

        {mutation.isPending && (
          <p role="status">
            Waiting for the server. Do not submit another job.
          </p>
        )}
      </section>

      {result && (
        <section
          className="rounded-xl border bg-card p-5 space-y-3"
          aria-live="polite"
        >
          <h2 className="text-xl font-semibold">
            Ingestion results
          </h2>

          <p className="break-all text-sm">
            Namespace: {result.namespace}
          </p>

          {"articles" in result && (
            <p>
              Indexed: {result.indexed}
              {" · "}
              Skipped: {result.skipped}
              {" · "}
              Failed: {result.failed}
              {" · "}
              New chunks: {result.chunks_indexed}
            </p>
          )}

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr>
                  <th>PMCID</th>
                  <th>Status</th>
                  <th>Chunks</th>
                  <th>Details</th>
                </tr>
              </thead>

              <tbody>
                {rows.map((row, i) => (
                  <tr
                    key={`${row.pmcid}-${i}`}
                    className="border-t"
                  >
                    <td className="py-3">
                      {row.pmcid}
                    </td>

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
