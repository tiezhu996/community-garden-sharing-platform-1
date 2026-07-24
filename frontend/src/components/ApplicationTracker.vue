<script setup lang="ts">
import { reactive, ref } from "vue";
import { ElMessage, type FormInstance, type FormRules } from "element-plus";
import { fetchApplicationProgress } from "../api/client";
import {
  APPLICATION_STATUS_LABELS,
  APPLICATION_STATUS_TONES,
  PLOT_STATUS_LABELS,
} from "../constants/app";
import { REQUEST_MESSAGES } from "../constants/messages";
import type { ApplicationItem } from "../types";

const formRef = ref<FormInstance>();
const loading = ref(false);
const result = ref<ApplicationItem | null>(null);
const searched = ref(false);

const form = reactive({
  application_no: "",
  phone: "",
});

const rules: FormRules = {
  application_no: [{ required: true, message: "请输入申请编号", trigger: "blur" }],
  phone: [{ required: true, message: "请输入申请时使用的联系电话", trigger: "blur" }],
};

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

async function handleQuery() {
  if (!formRef.value) return;
  try {
    await formRef.value.validate();
  } catch {
    return;
  }
  loading.value = true;
  searched.value = false;
  result.value = null;
  try {
    result.value = await fetchApplicationProgress(
      form.application_no.trim(),
      form.phone.trim(),
    );
    searched.value = true;
  } catch (err) {
    const msg = err instanceof Error ? err.message : REQUEST_MESSAGES.progressLoadError;
    ElMessage.error(msg);
  } finally {
    loading.value = false;
  }
}

function resetQuery() {
  formRef.value?.resetFields();
  result.value = null;
  searched.value = false;
}
</script>

<template>
  <section class="tracker-panel">
    <h3>申请进度查询</h3>
    <p class="tracker-desc">输入申请编号和联系电话，查看认养申请的审核进度。</p>

    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      inline
      class="tracker-form"
    >
      <el-form-item label="申请编号" prop="application_no">
        <el-input
          v-model="form.application_no"
          placeholder="如 APP-20260724-001"
          clearable
          style="width: 220px"
        />
      </el-form-item>
      <el-form-item label="联系电话" prop="phone">
        <el-input
          v-model="form.phone"
          placeholder="申请时填写的电话"
          clearable
          style="width: 180px"
        />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="handleQuery">查询</el-button>
        <el-button @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <div v-if="loading" v-loading="true" class="tracker-loading"></div>

    <div v-else-if="searched && result" class="tracker-result">
      <el-descriptions :column="2" border size="default">
        <el-descriptions-item label="申请编号">{{ result.application_no }}</el-descriptions-item>
        <el-descriptions-item label="申请状态">
          <el-tag :type="appStatusTone(result.status) as any" effect="light" round>
            {{ appStatusLabel(result.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="申请人">{{ result.applicant_name }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ result.applicant_phone }}</el-descriptions-item>
        <el-descriptions-item label="地块编号">{{ result.plot?.code || "-" }}</el-descriptions-item>
        <el-descriptions-item label="地块名称">{{ result.plot?.name || "-" }}</el-descriptions-item>
        <el-descriptions-item label="地块面积">{{ formatArea(result.plot?.area_sqm) }}</el-descriptions-item>
        <el-descriptions-item label="地块状态">
          <span v-if="result.plot">{{ plotStatusLabel(result.plot.status) }}</span>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="意向作物">{{ result.intended_crops || "-" }}</el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ formatDateTime(result.created_at) }}</el-descriptions-item>
        <el-descriptions-item v-if="result.reviewer_name" label="审核人">{{ result.reviewer_name }}</el-descriptions-item>
        <el-descriptions-item v-if="result.reviewed_at" label="审核时间">{{ formatDateTime(result.reviewed_at) }}</el-descriptions-item>
        <el-descriptions-item
          v-if="result.review_comment"
          label="审核意见"
          :span="2"
        >{{ result.review_comment }}</el-descriptions-item>
      </el-descriptions>

      <div v-if="result.review_logs && result.review_logs.length > 0" class="review-history">
        <h4>审核历史</h4>
        <el-timeline>
          <el-timeline-item
            v-for="log in result.review_logs"
            :key="log.id"
            :timestamp="formatDateTime(log.created_at)"
            :type="log.action === 'approve' ? 'success' : 'danger'"
          >
            <strong>{{ log.action === "approve" ? "审核通过" : "审核驳回" }}</strong>
            <span v-if="log.reviewer_name"> — {{ log.reviewer_name }}</span>
            <p v-if="log.review_comment" class="review-comment">{{ log.review_comment }}</p>
          </el-timeline-item>
        </el-timeline>
      </div>
    </div>

    <el-empty
      v-else-if="searched && !result"
      description="未找到申请记录"
      :image-size="80"
    />
  </section>
</template>
