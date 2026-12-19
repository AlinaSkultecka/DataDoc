import {
  Target,
  ListOrdered,
  Library,
  Timer,
  BarChart3,
  Info,
} from "lucide-react";


// Historical baseline retrieval metrics.
const metrics = [
  {
    name: "Hit rate @ 5",
    value: "100.00%",
    icon: Target,
    definition:
      "Questions with at least one expected article in the top five results.",
    interpretation:
      "13 of 13 answerable questions.",
  },
  {
    name: "MRR @ 5",
    value: "1.000",
    icon: ListOrdered,
    definition:
      "Measures the ranking of the first expected article.",
    interpretation:
      "First position for every answerable question.",
  },
  {
    name: "Article coverage",
    value: "92.31%",
    icon: Library,
    definition:
      "Average percentage of expected articles retrieved per answerable question.",
    interpretation:
      "Most expected articles retrieved.",
  },
  {
    name: "Mean latency",
    value: "1.029 s",
    icon: Timer,
    definition:
      "Average time required to retrieve scientific passages.",
    interpretation:
      "Excludes answer generation.",
  },
];


// Historical chunk relevance results.
const relevanceResults = [
  {
    name: "Baseline",
    percentage: 63.08,
    relevantChunks: 41,
    totalChunks: 65,
    color: "progress-baseline",
    definition:
      "Retrieves passages based on semantic similarity to the research question.",
    interpretation:
      "Approximately 6 out of 10 passages were relevant.",
  },
  {
    name: "Diversified",
    percentage: 52.31,
    relevantChunks: 34,
    totalChunks: 65,
    color: "progress-diversified",
    definition:
      "Encourages evidence from different publications while maintaining relevance.",
    interpretation:
      "Approximately 5 out of 10 passages were relevant.",
  },
];


export function EvaluationPage() {
  return (
    <div className="page-container">

      {/* Page header */}
      <header>
        <h1 className="page-title">
          Baseline retrieval performance
        </h1>

        <p className="page-description">
          Historical benchmark results · Top 5 retrieved chunks
        </p>
      </header>


      {/* Main retrieval metrics */}
      <section className="grid-four">
        {metrics.map((metric) => {
          const Icon = metric.icon;

          return (
            <article
              key={metric.name}
              className="metric-card"
            >
              {/* Metric icon and title */}
              <div className="metric-header">
                <div className="icon-box">
                  <Icon className="section-icon" />
                </div>

                <h2 className="metric-title">
                  {metric.name}
                </h2>
              </div>

              {/* Metric value */}
              <p className="metric-value">
                {metric.value}
              </p>

              <div className="section-divider" />

              {/* Metric definition */}
              <p className="metric-definition">
                {metric.definition}
              </p>

              {/* Result interpretation */}
              <p className="metric-interpretation">
                {metric.interpretation}
              </p>
            </article>
          );
        })}
      </section>


      {/* Chunk relevance comparison */}
      <section className="panel space-y-3">

        {/* Section header */}
        <div className="metric-header">
          <div className="icon-box">
            <BarChart3 className="section-icon" />
          </div>

          <h2 className="section-title">
            Chunk relevance comparison
          </h2>
        </div>

        <p className="muted-text">
          Percentage of retrieved passages labeled relevant to
          answerable research questions. Higher is better.
        </p>


        {/* Retrieval strategy comparison */}
        <div className="grid-two">
          {relevanceResults.map((result) => (
            <article
              key={result.name}
              className="strategy-card"
            >
              {/* Strategy name and percentage */}
              <div className="form-actions">
                <h3 className="form-label">
                  {result.name}
                </h3>

                <span className="strategy-value">
                  {result.percentage.toFixed(2)}%
                </span>
              </div>

              {/* Relevance progress bar */}
              <div
                role="progressbar"
                aria-label={`${result.name} chunk relevance`}
                aria-valuenow={result.percentage}
                aria-valuemin={0}
                aria-valuemax={100}
                className="metric-progress"
              >
                <div
                  className={`metric-progress-fill ${result.color}`}
                  style={{
                    width: `${result.percentage}%`,
                  }}
                />
              </div>

              {/* Relevant chunk count */}
              <p className="helper-text">
                {result.relevantChunks} of{" "}
                {result.totalChunks} relevant chunks
              </p>

              <div className="section-divider" />

              {/* Retrieval strategy definition */}
              <p className="metric-definition">
                {result.definition}
              </p>

              {/* Result interpretation */}
              <p className="metric-interpretation">
                {result.interpretation}
              </p>
            </article>
          ))}
        </div>

        {/* Evaluation sample size */}
        <p className="helper-text">
          13 answerable questions × 5 retrieved chunks per strategy.
        </p>
      </section>


      {/* Evaluation limitations */}
      <section className="evaluation-limitations">
        <div className="metric-header">
          <Info className="size-4 text-muted-foreground" />

          <h2 className="metric-title">
            Evaluation limitations
          </h2>
        </div>

        <p className="muted-text">
          Historical results. Relevance labels require human
          verification. Retrieval performance does not measure
          answer accuracy.
        </p>
      </section>

    </div>
  );
}