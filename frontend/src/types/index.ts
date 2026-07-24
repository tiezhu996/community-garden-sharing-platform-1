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

export type PlotStatusValue = "available" | "locked" | "adopted";
export type ApplicationStatusValue = "pending" | "approved" | "rejected";

export interface PlotItem {
  id: number;
  code: string;
  name: string;
  area_sqm: number | string;
  soil_type: string;
  sunlight: string;
  status: PlotStatusValue;
  location_desc?: string | null;
  status_label?: string;
  created_at?: string;
  updated_at?: string;
}

export interface PlotListResponse {
  items: PlotItem[];
  total: number;
  filters: { status?: string };
}

export interface ReviewLogItem {
  id: number;
  application_id: number;
  plot_id: number;
  action: string;
  reviewer_name: string;
  review_comment?: string | null;
  from_status?: string | null;
  to_status?: string | null;
  created_at?: string;
}

export interface ApplicationCreatePayload {
  applicant_name: string;
  applicant_phone: string;
  intended_crops?: string;
  remark?: string;
}

export interface ApplicationItem {
  id: number;
  application_no: string;
  plot_id: number;
  applicant_name: string;
  applicant_phone: string;
  intended_crops?: string | null;
  remark?: string | null;
  status: ApplicationStatusValue;
  reviewer_name?: string | null;
  review_comment?: string | null;
  reviewed_at?: string | null;
  created_at?: string;
  updated_at?: string;
  status_label?: string;
  plot?: PlotItem | null;
  review_logs?: ReviewLogItem[] | null;
}

export interface ApplicationSubmitResponse {
  success: boolean;
  message: string;
  application?: ApplicationItem | null;
  plot?: PlotItem | null;
}

export interface ApplicationListResponse {
  items: ApplicationItem[];
  total: number;
  page: number;
  page_size: number;
  filters: { status?: string };
}

export interface ApplicationReviewPayload {
  action: "approve" | "reject";
  reviewer_name: string;
  review_comment?: string;
}

export interface ApplicationReviewResponse {
  success: boolean;
  message: string;
  application?: ApplicationItem | null;
  plot?: PlotItem | null;
}
