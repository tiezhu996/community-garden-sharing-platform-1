import { API_BASE_URL } from "../constants/app";
import type {
  OverviewResponse,
  PlotListResponse,
  PlotItem,
  ApplicationCreatePayload,
  ApplicationSubmitResponse,
  ApplicationListResponse,
  ApplicationItem,
  ApplicationReviewPayload,
  ApplicationReviewResponse,
} from "../types";

export async function fetchOverview(): Promise<OverviewResponse> {
  const response = await fetch(`${API_BASE_URL}/overview`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) throw new Error(`Overview request failed: ${response.status}`);
  return response.json() as Promise<OverviewResponse>;
}

export async function fetchPlots(status?: string): Promise<PlotListResponse> {
  const qs = status ? `?status=${encodeURIComponent(status)}` : "";
  const response = await fetch(`${API_BASE_URL}/plots${qs}`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) throw new Error(`Plots request failed: ${response.status}`);
  return response.json() as Promise<PlotListResponse>;
}

export async function fetchPlot(id: number): Promise<PlotItem> {
  const response = await fetch(`${API_BASE_URL}/plots/${id}`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) throw new Error(`Plot request failed: ${response.status}`);
  return response.json() as Promise<PlotItem>;
}

export async function submitPlotApplication(
  plotId: number,
  payload: ApplicationCreatePayload,
): Promise<ApplicationSubmitResponse> {
  const response = await fetch(`${API_BASE_URL}/plots/${plotId}/apply`, {
    method: "POST",
    headers: { Accept: "application/json", "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = (await response.json().catch(() => ({}))) as ApplicationSubmitResponse;
  if (!response.ok) {
    const message = (data as { detail?: string }).detail || data.message || `申请失败: ${response.status}`;
    throw new Error(message);
  }
  return data;
}

export async function fetchApplications(
  params: { status?: string; page?: number; page_size?: number } = {},
): Promise<ApplicationListResponse> {
  const sp = new URLSearchParams();
  if (params.status) sp.set("status", params.status);
  if (params.page) sp.set("page", String(params.page));
  if (params.page_size) sp.set("page_size", String(params.page_size));
  const qs = sp.toString() ? `?${sp.toString()}` : "";
  const response = await fetch(`${API_BASE_URL}/applications${qs}`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) throw new Error(`Applications request failed: ${response.status}`);
  return response.json() as Promise<ApplicationListResponse>;
}

export async function fetchApplicationProgress(
  applicationNo: string,
  phone: string,
): Promise<ApplicationItem> {
  const qs = `?application_no=${encodeURIComponent(applicationNo)}&phone=${encodeURIComponent(phone)}`;
  const response = await fetch(`${API_BASE_URL}/applications/progress${qs}`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    const data = await response.json().catch(() => ({})) as { detail?: string };
    throw new Error(data.detail || `查询失败: ${response.status}`);
  }
  return response.json() as Promise<ApplicationItem>;
}

export async function reviewApplication(
  applicationId: number,
  payload: ApplicationReviewPayload,
): Promise<ApplicationReviewResponse> {
  const response = await fetch(`${API_BASE_URL}/applications/${applicationId}/review`, {
    method: "POST",
    headers: { Accept: "application/json", "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = (await response.json().catch(() => ({}))) as ApplicationReviewResponse;
  if (!response.ok) {
    const message = (data as { detail?: string }).detail || data.message || `审核失败: ${response.status}`;
    throw new Error(message);
  }
  return data;
}
