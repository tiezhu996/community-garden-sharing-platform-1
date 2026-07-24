export interface FeatureItem {
  id: number;
  title: string;
  description: string;
  status: string;
  metric: string;
}

export interface KpiItem {
  label: string;
  value: string;
  trend: string;
  tone: string;
}

export interface OperationRecord {
  key: string;
  name: string;
  owner: string;
  status: string;
  metric: string;
  priority: string;
}

export interface OverviewResponse {
  appName: string;
  appCode: string;
  description: string;
  features: FeatureItem[];
  kpis: KpiItem[];
  records: OperationRecord[];
}

// 地块状态，前后端保持一致：available / locked / adopted
export type PlotStatus = "available" | "locked" | "adopted";

export interface Plot {
  id: number;
  code: string;
  name: string;
  areaSqm: number;
  areaUnit: string;
  soilType: string;
  sunlight: string;
  status: PlotStatus;
}

export interface AdoptionRequest {
  residentName: string;
  contact?: string;
  note?: string;
}

export interface AdoptionResult {
  adoptionId: number;
  plot: Plot;
  message: string;
}
