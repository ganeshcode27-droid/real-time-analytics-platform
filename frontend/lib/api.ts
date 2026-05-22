export type MetricPoint = {
  bucket: string;
  value: number;
};

export type MetricSeries = {
  metric_name: string;
  points: MetricPoint[];
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

export async function fetchMetric(metricName: string, token: string): Promise<MetricSeries> {
  const response = await fetch(`${API_BASE}/dashboards/metrics/${metricName}?hours=24`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store"
  });
  if (!response.ok) {
    throw new Error("Unable to load metric data");
  }
  return response.json();
}
