<script setup lang="ts">
import { ref, onMounted } from "vue";
import { ElMessage } from "element-plus";
import { fetchPlots, fetchPlotStats, submitApplication } from "../api/client";
import { PLOT_STATUS_LABELS } from "../constants/app";
import { REQUEST_MESSAGES } from "../constants/messages";
import type { Plot, PlotStatus, PlotStats, ApplicationPayload } from "../types";

const FILTER_OPTIONS: { key: string; label: string }[] = [
  { key: "", label: "全部" },
  { key: "available", label: "空闲" },
  { key: "locked", label: "已锁定" },
  { key: "adopted", label: "已认养" },
];

type TagType = "" | "success" | "warning" | "info" | "danger";

const TAG_TYPES: Record<string, TagType> = {
  available: "success",
  locked: "warning",
  adopted: "info",
};

const plots = ref<Plot[]>([]);
const activeFilter = ref<string>("");
const stats = ref<PlotStats>({ total: 0, available: 0, locked: 0, adopted: 0 });
const loading = ref(false);

const detailVisible = ref(false);
const selectedPlot = ref<Plot | null>(null);

const applyFormVisible = ref(false);
const applying = ref(false);
const applyForm = ref<ApplicationPayload>({
  applicant_name: "",
  applicant_phone: "",
  intended_crops: "",
  remark: "",
});

async function loadPlots() {
  loading.value = true;
  try {
    const data = await fetchPlots(activeFilter.value || null);
    plots.value = data.items;
  } catch {
    ElMessage.error("地块数据加载失败");
  } finally {
    loading.value = false;
  }
}

async function loadStats() {
  try {
    stats.value = await fetchPlotStats();
  } catch {
    // stats are supplementary
  }
}

function setFilter(key: string) {
  activeFilter.value = key;
  loadPlots();
}

function viewDetail(plot: Plot) {
  selectedPlot.value = plot;
  detailVisible.value = true;
}

function openApplyForm(plot: Plot) {
  selectedPlot.value = plot;
  applyForm.value = {
    applicant_name: "",
    applicant_phone: "",
    intended_crops: "",
    remark: "",
  };
  applyFormVisible.value = true;
}

async function handleApply() {
  if (!selectedPlot.value) return;
  if (!applyForm.value.applicant_name.trim()) {
    ElMessage.warning("请输入申请人姓名");
    return;
  }
  if (!applyForm.value.applicant_phone.trim()) {
    ElMessage.warning("请输入联系电话");
    return;
  }

  applying.value = true;
  try {
    await submitApplication(selectedPlot.value.id, applyForm.value);
    ElMessage.success(REQUEST_MESSAGES.applySuccess);
    applyFormVisible.value = false;
    detailVisible.value = false;
    await loadPlots();
    await loadStats();
  } catch (err: any) {
    const msg = err?.message || "";
    if (err?.status === 409) {
      if (msg.includes("already applied")) {
        ElMessage.error(REQUEST_MESSAGES.applyDuplicate);
      } else {
        ElMessage.error(REQUEST_MESSAGES.applyUnavailable);
      }
    } else {
      ElMessage.error(REQUEST_MESSAGES.applyError);
    }
  } finally {
    applying.value = false;
  }
}

function statusLabel(status: PlotStatus): string {
  return PLOT_STATUS_LABELS[status] || status;
}

function tagType(status: PlotStatus): TagType {
  return TAG_TYPES[status] || "";
}

function isAvailableStatus(status: PlotStatus): boolean {
  return status === "available";
}

onMounted(() => {
  loadPlots();
  loadStats();
});
</script>

<template>
  <section class="plot-section">
    <div class="section-header">
      <h2>地块认养</h2>
      <div class="stats-row">
        <span class="stat-chip">总计 {{ stats.total }}</span>
        <span class="stat-chip stat-available">空闲 {{ stats.available }}</span>
        <span class="stat-chip stat-locked">锁定 {{ stats.locked }}</span>
        <span class="stat-chip stat-adopted">已认养 {{ stats.adopted }}</span>
      </div>
    </div>

    <div class="filter-bar">
      <button
        v-for="opt in FILTER_OPTIONS"
        :key="opt.key"
        type="button"
        class="filter-btn"
        :class="{ active: activeFilter === opt.key }"
        @click="setFilter(opt.key)"
      >
        {{ opt.label }}
      </button>
    </div>

    <div v-loading="loading" class="plot-grid">
      <article
        v-for="plot in plots"
        :key="plot.id"
        class="plot-card"
        @click="viewDetail(plot)"
      >
        <div class="plot-card-top">
          <span class="plot-code">{{ plot.code }}</span>
          <el-tag :type="tagType(plot.status)" size="small">{{ statusLabel(plot.status) }}</el-tag>
        </div>
        <h3 class="plot-name">{{ plot.name }}</h3>
        <div class="plot-meta">
          <div class="meta-item">
            <span class="meta-label">面积</span>
            <span class="meta-value">{{ plot.area_sqm }} m²</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">土壤</span>
            <span class="meta-value">{{ plot.soil_type }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">日照</span>
            <span class="meta-value">{{ plot.sunlight }}</span>
          </div>
        </div>
        <div class="plot-actions">
          <el-button
            v-if="isAvailableStatus(plot.status)"
            type="primary"
            size="small"
            @click.stop="openApplyForm(plot)"
          >
            申请认养
          </el-button>
          <el-button v-else size="small" disabled>不可申请</el-button>
        </div>
      </article>
      <div v-if="!loading && plots.length === 0" class="empty-state">
        暂无符合条件的地块
      </div>
    </div>

    <el-dialog v-model="detailVisible" title="地块详情" width="500px">
      <div v-if="selectedPlot">
        <div class="detail-header">
          <div>
            <span class="plot-code-large">{{ selectedPlot.code }}</span>
            <h3 class="detail-name">{{ selectedPlot.name }}</h3>
          </div>
          <el-tag :type="tagType(selectedPlot.status)">{{ statusLabel(selectedPlot.status) }}</el-tag>
        </div>
        <div class="detail-grid">
          <div class="detail-item">
            <label>面积</label>
            <strong>{{ selectedPlot.area_sqm }} 平方米</strong>
          </div>
          <div class="detail-item">
            <label>土壤类型</label>
            <strong>{{ selectedPlot.soil_type }}</strong>
          </div>
          <div class="detail-item">
            <label>日照条件</label>
            <strong>{{ selectedPlot.sunlight }}</strong>
          </div>
          <div class="detail-item">
            <label>地块状态</label>
            <strong>{{ statusLabel(selectedPlot.status) }}</strong>
          </div>
        </div>
        <p v-if="selectedPlot.description" class="detail-desc">{{ selectedPlot.description }}</p>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button
          v-if="selectedPlot && isAvailableStatus(selectedPlot.status)"
          type="primary"
          @click="openApplyForm(selectedPlot)"
        >
          申请认养
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="applyFormVisible" title="提交认养申请" width="480px">
      <el-form :model="applyForm" label-position="top">
        <el-form-item label="申请人姓名" required>
          <el-input v-model="applyForm.applicant_name" placeholder="请输入您的姓名" maxlength="50" />
        </el-form-item>
        <el-form-item label="联系电话" required>
          <el-input v-model="applyForm.applicant_phone" placeholder="请输入手机号码" maxlength="20" />
        </el-form-item>
        <el-form-item label="意向作物">
          <el-input
            v-model="applyForm.intended_crops"
            type="textarea"
            :rows="2"
            placeholder="例如：番茄、黄瓜、生菜"
            maxlength="500"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="applyForm.remark"
            type="textarea"
            :rows="2"
            placeholder="其他需要说明的信息"
            maxlength="500"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="applyFormVisible = false">取消</el-button>
        <el-button type="primary" :loading="applying" @click="handleApply">提交申请</el-button>
      </template>
    </el-dialog>
  </section>
</template>
