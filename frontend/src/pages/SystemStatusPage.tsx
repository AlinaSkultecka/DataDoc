import {
  Activity,
  Server,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Database,
  Settings,
  Layers,
  Clock,
} from "lucide-react";

import { useQuery } from "@tanstack/react-query";

import { getLiveness, getReadiness } from "@/api/health";
import { getErrorMessage } from "@/api/errors";
import { Button } from "@/components/ui/button";


// Refresh health checks every 30 seconds.
const REFRESH_INTERVAL = 30000;


// Display information for monitored services.
const serviceDetails = {
  configuration: {
    name: "Application configuration",
    description: "Environment and application settings",
    icon: Settings,
  },

  database: {
    name: "SQL Server",
    description: "Application database",
    icon: Database,
  },

  pinecone: {
    name: "Pinecone",
    description: "Vector database and knowledge retrieval",
    icon: Layers,
  },
};


export function SystemStatusPage() {

  // Health check requests.
  const live = useQuery({
    queryKey: ["health", "live"],
    queryFn: getLiveness,
    retry: false,
    refetchInterval: REFRESH_INTERVAL,
  });

  const ready = useQuery({
    queryKey: ["health", "ready"],
    queryFn: getReadiness,
    retry: false,
    refetchInterval: REFRESH_INTERVAL,
  });


  // Calculate system status.
  const busy = live.isFetching || ready.isFetching;

  const isLoading = live.isPending || ready.isPending;

  const hasError = live.isError || ready.isError;

  const serviceChecks = Object.entries(
    ready.data?.checks ?? {},
  );

  const isAlive =
    !live.isError && live.data?.status === "alive";

  const isReady =
    !ready.isError && ready.data?.status === "ready";

  const isOperational =
    isAlive &&
    isReady &&
    serviceChecks.every(
      ([, status]) => status === "ready",
    );


  // Overall system status message.
  const systemStatus = hasError
    ? "System requires attention"
    : isLoading
      ? "Checking system health..."
      : isOperational
        ? "All monitored systems operational"
        : "System requires attention";


  // Select the appropriate status icon.
  const StatusIcon =
    isLoading && !hasError
      ? RefreshCw
      : isOperational
        ? CheckCircle2
        : AlertCircle;


  // Use shared CSS status colors.
  const statusColor =
    isLoading && !hasError
      ? "status-pending"
      : isOperational
        ? "status-success"
        : "status-warning";


  // Refresh both health checks manually.
  function handleRefresh() {
    void live.refetch();
    void ready.refetch();
  }


  return (
    <div className="page-container">

      {/* Page header */}
      <header className="page-header">
        <div>
          <h1 className="page-title">
            System status
          </h1>

          <p className="page-description">
            Monitor backend health and connected services.
          </p>
        </div>

        <Button
          type="button"
          variant="outline"
          disabled={busy}
          onClick={handleRefresh}
          className="btn-compact"
        >
          <RefreshCw
            className={`size-3.5 ${
              busy ? "animate-spin" : ""
            }`}
          />

          {busy ? "Refreshing..." : "Refresh"}
        </Button>
      </header>


      {/* Overall system status */}
      <section
        role="status"
        className="status-banner"
      >
        <div
          className={`status-icon-box ${statusColor}`}
        >
          <StatusIcon
            className={`size-5 ${
              isLoading && !hasError
                ? "animate-spin"
                : ""
            }`}
          />
        </div>

        <div>
          <h2
            className={`text-sm font-semibold ${statusColor}`}
          >
            {systemStatus}
          </h2>

          <p className="section-description">
            {hasError
              ? "One or more health checks could not be completed."
              : isLoading
                ? "Checking the backend and required services."
                : isOperational
                  ? "The API and required services are available."
                  : "Review the service checks below."}
          </p>
        </div>
      </section>


      {/* API and readiness summary cards */}
      <div className="grid-two">

        {/* API liveness */}
        <section className="panel space-y-2">

          <div className="metric-header">
            <div className="icon-box">
              <Activity className="section-icon" />
            </div>

            <h2 className="form-label">
              API liveness
            </h2>
          </div>

          <p
            className={`status-value ${
              live.isError
                ? "status-error"
                : isAlive
                  ? "status-success"
                  : "status-pending"
            }`}
          >
            {live.isError
              ? "Check failed"
              : live.data?.status ?? "Checking..."}
          </p>

          <p className="muted-text">
            Checks whether the backend is responding.
          </p>

          {live.isError && (
            <p
              role="alert"
              className="helper-text status-error"
            >
              {getErrorMessage(live.error)}
            </p>
          )}
        </section>


        {/* Service readiness */}
        <section className="panel space-y-2">

          <div className="metric-header">
            <div className="icon-box">
              <Server className="section-icon" />
            </div>

            <h2 className="form-label">
              Service readiness
            </h2>
          </div>

          <p
            className={`status-value ${
              ready.isError
                ? "status-error"
                : isReady
                  ? "status-success"
                  : "status-pending"
            }`}
          >
            {ready.isError
              ? "Check failed"
              : ready.data?.status ?? "Checking..."}
          </p>

          <p className="muted-text">
            Checks whether required services are available.
          </p>

          {ready.isError && (
            <p
              role="alert"
              className="helper-text status-error"
            >
              {getErrorMessage(ready.error)}
            </p>
          )}
        </section>

      </div>


      {/* Individual connected services */}
      <section className="panel space-y-2">

        <div>
          <h2 className="section-title">
            Connected services
          </h2>

          <p className="section-description">
            Individual service health checks.
          </p>
        </div>


        {/* Service check states */}
        {ready.isError ? (
          <p
            role="alert"
            className="muted-text"
          >
            Service details are currently unavailable.
          </p>

        ) : ready.isPending ? (
          <p
            role="status"
            className="muted-text"
          >
            Checking connected services...
          </p>

        ) : serviceChecks.length === 0 ? (
          <p className="muted-text">
            No individual service checks reported.
          </p>

        ) : (
          <div className="divide-y divide-border">

            {serviceChecks.map(([name, status]) => {
              const details =
                serviceDetails[
                  name as keyof typeof serviceDetails
                ];

              const Icon = details?.icon ?? Server;

              const serviceReady = status === "ready";

              return (
                <div
                  key={name}
                  className="service-row"
                >

                  {/* Service name and description */}
                  <div className="service-info">

                    <div className="icon-box">
                      <Icon className="section-icon" />
                    </div>

                    <div className="min-w-0">
                      <h3 className="form-label break-words">
                        {details?.name ?? name}
                      </h3>

                      {details && (
                        <p className="helper-text">
                          {details.description}
                        </p>
                      )}
                    </div>

                  </div>


                  {/* Individual service status */}
                  <div
                    className={`service-status ${
                      serviceReady
                        ? "status-success"
                        : "status-warning"
                    }`}
                  >
                    {serviceReady ? (
                      <CheckCircle2 className="size-3.5" />
                    ) : (
                      <AlertCircle className="size-3.5" />
                    )}

                    {status}
                  </div>

                </div>
              );
            })}

          </div>
        )}
      </section>


      {/* Monitoring information */}
      <footer className="monitoring-footer">

        <div className="flex items-center gap-1.5">
          <Clock className="size-3.5" />

          Automatic refresh every 30 seconds while visible
        </div>

        <span>
          {busy ? "Refreshing checks..." : "Live monitoring"}
        </span>

      </footer>

    </div>
  );
}