<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from "element-plus";
import { fetchApplications, reviewApplication } from "../api/client";
import {
  APPLICATION_FILTER_OPTIONS,
  APPLICATION_STATUS_LABELS,
  APPLICATION_STATUS_TONES,
  PLOT_STATUS_LABELS,
} from "../constants/app";
import { REQUEST_MESSAGES } from "../constants/messages";
import type { ApplicationItem } from "../types";

const loading = ref(false);
const applications = ref<ApplicationItem[]>([]);
const total = ref(0);
const page = ref(1);
const pageSize = ref(10);
const activeFilter = ref("");
const reviewDialogVisible = ref(false);
const reviewing = ref(false);
const currentApp = ref<ApplicationItem | null>(null);
const reviewAction = ref<"approve" | "reject">("approve");
const formRef = ref<FormInstance>();

const form = reactive({
  reviewer_name: "",
  review_comment: "",
});

const rules: FormRules = {
  reviewer_name: [{ required: true, message: REQUEST_MESSAGES.reviewerRequired, trigger: "blur" }],
};

async function loadApplications() {
  loading.value = true;
  try {
    const res = await fetchApplications({
      status: activeFilter.value || undefined,
      page: page.value,
      page_size: pageSize.value,
    });
    applications.value = res.items;
    total.value = res.total;
  } catch {
    applications.value = [];
    total.value = 0;
    ElMessage.error("申请列表加载失败");
  } finally {
    loading.value = false;
  }
}

function handleFilterChange() {
  page.value = 1;
  loadApplications();
}

function handlePageChange(p: number) {
  page.value = p;
  loadApplications();
}

function handleSizeChange(s: number) {
  pageSize.value = s;
  page.value = 1;
  loadApplications();
}

function appStatusLabel(status: string): string {
  return APPLICATION_STATUS_LABELS[status] || status;
}

function appStatusTone(status: string): string {
  return APPLICATION_STATUS_TONES[status] || "info";
}

function plotStatusLabel(status: string): string {
  return PLOT_STATUS_LABELS[status] || status;
}

function formatArea(area: number | string | undefined): string {
  if (area == null) return "-";
  const num = typeof area === "string" ? parseFloat(area) : area;
  return `${num.toFixed(2)} ㎡`;
}

function formatDateTime(dt?: string | null): string {
  if (!dt) return "-";
  return new Date(dt).toLocaleString("zh-CN", { hour12: false });
}

function openReview(app: ApplicationItem, action: "approve" | "reject") {
  currentApp.value = app;
  reviewAction.value = action;
  form.reviewer_name = "";
  form.review_comment = "";
  reviewDialogVisible.value = true;
}

function resetForm() {
  formRef.value?.resetFields();
}

async function handleReviewSubmit() {
  if (!formRef.value || !currentApp.value) return;
  try {
    await formRef.value.validate();
  } catch {
    return;
  }
  reviewing.value = true;
  try {
    await reviewApplication(currentApp.value.id, {
      action: reviewAction.value,
      reviewer_name: form.reviewer_name.trim(),
      review_comment: form.review_comment.trim() || undefined,
    });
    ElMessage.success(
      reviewAction.value === "approve" ? "审核通过，地块已认养" : "审核已驳回，地块已恢复空闲",
    );
    reviewDialogVisible.value = false;
    await loadApplications();
  } catch (err) {
    const msg = err instanceof Error ? err.message : REQUEST_MESSAGES.reviewFailed;
    ElMessage.error(msg);
  } finally {
    reviewing.value = false;
  }
}

onMounted(loadApplications);
</script>

<template>
  <section class="admin-review">
    <div class="review-header">
      <div>
        <h3>认养申请审核</h3>
        <p class="review-desc">管理端：分页查看所有认养申请，通过或驳回收尾申请。</p>
      </div>
      <el-button :loading="loading" @click="loadApplications">刷新</el-button>
    </div>

    <div class="review-filters">
      <el-radio-group v-model="activeFilter" @change="handleFilterChange">
        <el-radio-button
          v-for="opt in APPLICATION_FILTER_OPTIONS"
          :key="opt.value || 'all'"
          :value="opt.value"
        >
          {{ opt.label }}
        </el-radio-button>
      </el-radio-group>
    </div>

    <el-table
      v-loading="loading"
      :data="applications"
      style="width: 100%"
      size="default"
    >
      <el-table-column prop="application_no" label="申请编号" width="180" />
      <el-table-column label="申请人" width="100">
        <template #default="{ row }">{{ row.applicant_name }}</template>
      </el-table-column>
      <el-table-column label="地块" min-width="180">
        <template #default="{ row }">
          <div v-if="row.plot">
            <span class="plot-code">{{ row.plot.code }}</span>
            {{ row.plot.name }}
          </div>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column label="面积" width="100">
        <template #default="{ row }">{{ formatArea(row.plot?.area_sqm) }}</template>
      </el-table-column>
      <el-table-column label="地块状态" width="100">
        <template #default="{ row }">
          <span v-if="row.plot">{{ plotStatusLabel(row.plot.status) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="申请状态" width="100">
        <template #default="{ row }">
          <el-tag :type="appStatusTone(row.status) as any" size="small" effect="light" round>
            {{ appStatusLabel(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="申请时间" width="160">
        <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <template v-if="row.status === 'pending'">
            <el-button
              type="success"
              size="small"
              @click="openReview(row, 'approve')"
            >通过</el-button>
            <el-button
              type="danger"
              size="small"
              @click="openReview(row, 'reject')"
            >驳回</el-button>
          </template>
          <template v-else>
            <span class="reviewed-by">{{ row.reviewer_name || "-" }}</span>
          </template>
        </template>
      </el-table-column>
    </el-table>

    <div class="review-pagination">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @current-change="handlePageChange"
        @size-change="handleSizeChange"
      />
    </div>

    <el-dialog
      v-model="reviewDialogVisible"
      :title="reviewAction === 'approve' ? '审核通过' : '审核驳回'"
      width="460px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <div v-if="currentApp" class="review-summary">
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="申请编号">{{ currentApp.application_no }}</el-descriptions-item>
          <el-descriptions-item label="申请人">{{ currentApp.applicant_name }}</el-descriptions-item>
          <el-descriptions-item label="地块" v-if="currentApp.plot">
            {{ currentApp.plot.code }} {{ currentApp.plot.name }}（{{ formatArea(currentApp.plot.area_sqm) }}）
          </el-descriptions-item>
          <el-descriptions-item label="意向作物" v-if="currentApp.intended_crops">
            {{ currentApp.intended_crops }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        class="review-form"
      >
        <el-form-item label="审核人" prop="reviewer_name">
          <el-input v-model="form.reviewer_name" placeholder="请输入审核人姓名" maxlength="80" />
        </el-form-item>
        <el-form-item label="审核意见（选填）" prop="review_comment">
          <el-input
            v-model="form.review_comment"
            type="textarea"
            :rows="3"
            :placeholder="reviewAction === 'approve' ? '通过意见' : '驳回原因'"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button
          :type="reviewAction === 'approve' ? 'success' : 'danger'"
          :loading="reviewing"
          @click="handleReviewSubmit"
        >
          确认{{ reviewAction === "approve" ? "通过" : "驳回" }}
        </el-button>
      </template>
    </el-dialog>
  </section>
</template>
