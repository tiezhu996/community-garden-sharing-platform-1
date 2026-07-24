import { API_BASE_URL } from "../constants/app";
import type {
  AdoptionRequest,
  AdoptionResult,
  OverviewResponse,
  Plot,
  PlotStatus,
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

async function parseError(response: Response, fallback: string): Promise<never> {
  let message = fallback;
  try {
    const body = await response.json();
    if (body && typeof body.message === "string") {
      message = body.message;
    }
  } catch {
    // 忽略非 JSON 响应，沿用兜底文案
  }
  throw new Error(message);
}

export async function fetchPlots(status?: PlotStatus): Promise<Plot[]> {
  const query = status ? `?status=${encodeURIComponent(status)}` : "";
  const response = await fetch(`${API_BASE_URL}/plots${query}`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    return parseError(response, `地块列表加载失败: ${response.status}`);
  }

  return response.json() as Promise<Plot[]>;
}

export async function adoptPlot(
  plotId: number,
  payload: AdoptionRequest,
): Promise<AdoptionResult> {
  const response = await fetch(`${API_BASE_URL}/plots/${plotId}/adopt`, {
    method: "POST",
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    return parseError(response, `认养申请失败: ${response.status}`);
  }

  return response.json() as Promise<AdoptionResult>;
}
