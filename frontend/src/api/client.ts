import { API_BASE_URL } from "../constants/app";
import type {
  OverviewResponse,
  Plot,
  PlotListResponse,
  PlotStats,
  ApplicationPayload,
  ApplicationResponse,
} from "../types";

export async function fetchOverview(): Promise<OverviewResponse> {
  const response = await fetch(`${API_BASE_URL}/overview`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new Error(`Overview request failed: ${response.status}`);
  }

  return response.json() as Promise<OverviewResponse>;
}

export async function fetchPlots(status?: string | null): Promise<PlotListResponse> {
  const qs = status ? `?status=${encodeURIComponent(status)}` : "";
  const response = await fetch(`${API_BASE_URL}/plots${qs}`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new Error(`Plots request failed: ${response.status}`);
  }

  return response.json() as Promise<PlotListResponse>;
}

export async function fetchPlotDetail(plotId: number): Promise<Plot> {
  const response = await fetch(`${API_BASE_URL}/plots/${plotId}`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new Error(`Plot detail request failed: ${response.status}`);
  }

  return response.json() as Promise<Plot>;
}

export async function fetchPlotStats(): Promise<PlotStats> {
  const response = await fetch(`${API_BASE_URL}/plots/stats`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new Error(`Plot stats request failed: ${response.status}`);
  }

  return response.json() as Promise<PlotStats>;
}

export async function submitApplication(
  plotId: number,
  payload: ApplicationPayload
): Promise<ApplicationResponse> {
  const response = await fetch(`${API_BASE_URL}/plots/${plotId}/apply`, {
    method: "POST",
    headers: { Accept: "application/json", "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    const error = new Error(errorData.detail || `Application failed: ${response.status}`);
    (error as any).status = response.status;
    throw error;
  }

  return response.json() as Promise<ApplicationResponse>;
}
