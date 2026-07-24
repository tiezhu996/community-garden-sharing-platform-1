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

export type PlotStatus = "available" | "locked" | "adopted";

export interface Plot {
  id: number;
  code: string;
  name: string;
  area_sqm: number;
  soil_type: string;
  sunlight: string;
  status: PlotStatus;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface PlotListResponse {
  items: Plot[];
  total: number;
  filter_status: PlotStatus | null;
}

export interface PlotStats {
  total: number;
  available: number;
  locked: number;
  adopted: number;
}

export interface ApplicationPayload {
  applicant_name: string;
  applicant_phone: string;
  intended_crops?: string;
  remark?: string;
}

export interface ApplicationResponse {
  id: number;
  plot_id: number;
  applicant_name: string;
  applicant_phone: string;
  intended_crops: string | null;
  remark: string | null;
  status: string;
  created_at: string;
  updated_at: string;
}
