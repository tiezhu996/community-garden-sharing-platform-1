<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { ElMessage, type FormInstance, type FormRules } from "element-plus";
import { fetchPlots, submitPlotApplication } from "../api/client";
import {
  PLOT_FILTER_OPTIONS,
  PLOT_STATUS_AVAILABLE,
  PLOT_STATUS_LABELS,
  PLOT_STATUS_TONES,
} from "../constants/app";
import { REQUEST_MESSAGES } from "../constants/messages";
import type { ApplicationCreatePayload, PlotItem, PlotStatusValue } from "../types";

const loading = ref(false);
const plots = ref<PlotItem[]>([]);
const activeFilter = ref("");
const applyDialogVisible = ref(false);
const successDialogVisible = ref(false);
const submitting = ref(false);
const selectedPlot = ref<PlotItem | null>(null);
const lastApplicationNo = ref("");
const formRef = ref<FormInstance>();

const form = reactive<ApplicationCreatePayload>({
  applicant_name: "",
  applicant_phone: "",
  intended_crops: "",
  remark: "",
});

const rules: FormRules = {
  applicant_name: [{ required: true, message: REQUEST_MESSAGES.nameRequired, trigger: "blur" }],
  applicant_phone: [{ required: true, message: REQUEST_MESSAGES.phoneRequired, trigger: "blur" }],
};

const filteredPlots = computed(() => {
  if (!activeFilter.value) return plots.value;
  return plots.value.filter((p) => p.status === activeFilter.value);
});

const statusCounts = computed(() => {
  const counts: Record<string, number> = { all: plots.value.length };
  for (const opt of PLOT_FILTER_OPTIONS) {
    if (opt.value) {
      counts[opt.value] = plots.value.filter((p) => p.status === opt.value).length;
    }
  }
  return counts;
});

async function loadPlots() {
  loading.value = true;
  try {
    const res = await fetchPlots(activeFilter.value || undefined);
    plots.value = res.items;
  } catch {
    plots.value = [];
    ElMessage.error(REQUEST_MESSAGES.plotsLoadError);
  } finally {
    loading.value = false;
  }
}

function formatArea(area: number | string): string {
  const num = typeof area === "string" ? parseFloat(area) : area;
  return `${num.toFixed(2)} ㎡`;
}

function statusLabel(status: string): string {
  return PLOT_STATUS_LABELS[status] || status;
}

function statusTone(status: string): string {
  return PLOT_STATUS_TONES[status] || "";
}

function openApply(plot: PlotItem) {
  if (plot.status !== PLOT_STATUS_AVAILABLE) {
    ElMessage.warning(REQUEST_MESSAGES.applyNotAvailable);
    return;
  }
  selectedPlot.value = plot;
  form.applicant_name = "";
  form.applicant_phone = "";
  form.intended_crops = "";
  form.remark = "";
  applyDialogVisible.value = true;
}

function resetForm() {
  formRef.value?.resetFields();
}

async function handleApply() {
  if (!formRef.value || !selectedPlot.value) return;
  try {
    await formRef.value.validate();
  } catch {
    return;
  }
  submitting.value = true;
  try {
    const payload: ApplicationCreatePayload = {
      applicant_name: form.applicant_name.trim(),
      applicant_phone: form.applicant_phone.trim(),
      intended_crops: form.intended_crops?.trim() || undefined,
      remark: form.remark?.trim() || undefined,
    };
    const result = await submitPlotApplication(selectedPlot.value.id, payload);
    lastApplicationNo.value = result.application?.application_no || "";
    applyDialogVisible.value = false;
    successDialogVisible.value = true;
    await loadPlots();
  } catch (err) {
    const msg = err instanceof Error ? err.message : REQUEST_MESSAGES.applyFailed;
    ElMessage.error(msg);
  } finally {
    submitting.value = false;
  }
}

onMounted(loadPlots);
</script>

<template>
  <section class="plot-adoption">
    <div class="plot-header">
      <div>
        <h2>地块认养</h2>
        <p>按状态筛选地块，查看面积、土壤和日照条件，空闲地块可直接提交认养申请。</p>
      </div>
      <el-button :loading="loading" @click="loadPlots">刷新</el-button>
    </div>

    <div class="plot-filters">
      <el-radio-group v-model="activeFilter" @change="loadPlots">
        <el-radio-button
          v-for="opt in PLOT_FILTER_OPTIONS"
          :key="opt.value || 'all'"
          :value="opt.value"
        >
          {{ opt.label }}
          <span class="filter-count">{{ opt.value ? statusCounts[opt.value] : statusCounts.all }}</span>
        </el-radio-button>
      </el-radio-group>
    </div>

    <div v-loading="loading" class="plot-grid">
      <el-empty v-if="!loading && filteredPlots.length === 0" description="暂无符合条件的地块" />
      <article
        v-for="plot in filteredPlots"
        :key="plot.id"
        class="plot-card"
        :class="`plot-status-${plot.status}`"
      >
        <div class="plot-card-head">
          <div>
            <span class="plot-code">{{ plot.code }}</span>
            <strong class="plot-name">{{ plot.name }}</strong>
          </div>
          <el-tag :type="statusTone(plot.status) as any" effect="light" round>
            {{ statusLabel(plot.status) }}
          </el-tag>
        </div>
        <dl class="plot-meta">
          <div>
            <dt>面积</dt>
            <dd>{{ formatArea(plot.area_sqm) }}</dd>
          </div>
          <div>
            <dt>土壤</dt>
            <dd>{{ plot.soil_type }}</dd>
          </div>
          <div>
            <dt>日照</dt>
            <dd>{{ plot.sunlight }}</dd>
          </div>
        </dl>
        <p v-if="plot.location_desc" class="plot-location">{{ plot.location_desc }}</p>
        <div class="plot-card-foot">
          <el-button
            type="primary"
            :disabled="plot.status !== 'available'"
            @click="openApply(plot)"
          >
            {{ plot.status === "available" ? "申请认养" : "不可申请" }}
          </el-button>
        </div>
      </article>
    </div>

    <el-dialog
      v-model="applyDialogVisible"
      title="提交认养申请"
      width="480px"
      :close-on-click-modal="false"
      @closed="resetForm"
    >
      <div v-if="selectedPlot" class="apply-summary">
        <span class="plot-code">{{ selectedPlot.code }}</span>
        <strong>{{ selectedPlot.name }}</strong>
        <span class="apply-area">{{ formatArea(selectedPlot.area_sqm) }}</span>
      </div>
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        class="apply-form"
      >
        <el-form-item label="申请人姓名" prop="applicant_name">
          <el-input v-model="form.applicant_name" placeholder="请输入姓名" maxlength="80" />
        </el-form-item>
        <el-form-item label="联系电话" prop="applicant_phone">
          <el-input v-model="form.applicant_phone" placeholder="请输入联系电话" maxlength="40" />
        </el-form-item>
        <el-form-item label="意向作物（选填）" prop="intended_crops">
          <el-input
            v-model="form.intended_crops"
            placeholder="如：番茄、生菜、香草"
            maxlength="200"
          />
        </el-form-item>
        <el-form-item label="备注（选填）" prop="remark">
          <el-input
            v-model="form.remark"
            type="textarea"
            :rows="3"
            placeholder="补充说明"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="applyDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleApply">提交申请</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="successDialogVisible"
      title="申请提交成功"
      width="420px"
      :close-on-click-modal="false"
    >
      <el-result icon="success" title="申请已提交" sub-title="地块已为您锁定，请保存申请编号以便查询进度">
        <template #extra>
          <div class="apply-no-box">
            <span class="apply-no-label">申请编号</span>
            <strong class="apply-no-value">{{ lastApplicationNo }}</strong>
          </div>
        </template>
      </el-result>
      <template #footer>
        <el-button type="primary" @click="successDialogVisible = false">我知道了</el-button>
      </template>
    </el-dialog>
  </section>
</template>
