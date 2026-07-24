<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import { adoptPlot, fetchPlots } from "../api/client";
import {
  PLOT_STATUS_FILTERS,
  PLOT_STATUS_LABELS,
  PLOT_STATUS_TAG_TYPE,
} from "../constants/app";
import type { Plot, PlotStatus } from "../types";

const plots = ref<Plot[]>([]);
const loading = ref(false);
const errorText = ref("");
const activeFilter = ref<string>("");

const dialogVisible = ref(false);
const submitting = ref(false);
const currentPlot = ref<Plot | null>(null);
const form = reactive({ residentName: "", contact: "", note: "" });

function statusLabel(status: PlotStatus): string {
  return PLOT_STATUS_LABELS[status] ?? status;
}

function statusTagType(status: PlotStatus): string {
  return PLOT_STATUS_TAG_TYPE[status] ?? "info";
}

async function loadPlots() {
  loading.value = true;
  errorText.value = "";
  try {
    const status = activeFilter.value ? (activeFilter.value as PlotStatus) : undefined;
    plots.value = await fetchPlots(status);
  } catch (err) {
    errorText.value = err instanceof Error ? err.message : "地块加载失败";
  } finally {
    loading.value = false;
  }
}

function changeFilter(value: string) {
  activeFilter.value = value;
  loadPlots();
}

function openAdopt(plot: Plot) {
  currentPlot.value = plot;
  form.residentName = "";
  form.contact = "";
  form.note = "";
  dialogVisible.value = true;
}

async function submitAdopt() {
  if (!currentPlot.value) return;
  if (!form.residentName.trim()) {
    ElMessage.warning("请填写认养人姓名");
    return;
  }
  submitting.value = true;
  try {
    const result = await adoptPlot(currentPlot.value.id, {
      residentName: form.residentName.trim(),
      contact: form.contact.trim() || undefined,
      note: form.note.trim() || undefined,
    });
    ElMessage.success(result.message);
    dialogVisible.value = false;
    await loadPlots();
  } catch (err) {
    ElMessage.error(err instanceof Error ? err.message : "认养申请失败");
  } finally {
    submitting.value = false;
  }
}

onMounted(loadPlots);
</script>

<template>
  <section class="plot-panel">
    <div class="plot-header">
      <h2>地块认养</h2>
      <div class="plot-filters">
        <el-radio-group
          :model-value="activeFilter"
          @change="(v: string) => changeFilter(v)"
        >
          <el-radio-button
            v-for="option in PLOT_STATUS_FILTERS"
            :key="option.value"
            :value="option.value"
          >
            {{ option.label }}
          </el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <el-alert
      v-if="errorText"
      :title="errorText"
      type="error"
      show-icon
      :closable="false"
      class="plot-alert"
    />

    <div v-loading="loading" class="plot-grid">
      <el-empty
        v-if="!loading && plots.length === 0"
        description="当前筛选条件下暂无地块"
      />
      <article v-for="plot in plots" :key="plot.id" class="plot-card">
        <div class="plot-card-top">
          <strong>{{ plot.name }}</strong>
          <el-tag :type="statusTagType(plot.status)" size="small">
            {{ statusLabel(plot.status) }}
          </el-tag>
        </div>
        <span class="plot-code">编号 {{ plot.code }}</span>
        <ul class="plot-meta">
          <li>面积：{{ plot.areaSqm }} 平方米</li>
          <li>土壤：{{ plot.soilType }}</li>
          <li>日照：{{ plot.sunlight }}</li>
        </ul>
        <el-button
          type="primary"
          :disabled="plot.status !== 'available'"
          @click="openAdopt(plot)"
        >
          {{ plot.status === "available" ? "申请认养" : "不可认养" }}
        </el-button>
      </article>
    </div>

    <el-dialog v-model="dialogVisible" title="提交认养申请" width="420px">
      <p v-if="currentPlot" class="dialog-plot">
        地块：{{ currentPlot.name }}（{{ currentPlot.code }}） ·
        {{ currentPlot.areaSqm }} 平方米
      </p>
      <el-form label-width="88px">
        <el-form-item label="认养人" required>
          <el-input v-model="form.residentName" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="联系方式">
          <el-input v-model="form.contact" placeholder="手机号 / 邮箱（选填）" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="form.note"
            type="textarea"
            :rows="2"
            placeholder="想种什么、种植计划等（选填）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitAdopt">
          提交申请
        </el-button>
      </template>
    </el-dialog>
  </section>
</template>

<style scoped>
.plot-panel {
  margin-top: 26px;
  border: 1px solid color-mix(in srgb, #162423 13%, transparent);
  background: color-mix(in srgb, #f1f8f6 86%, white 14%);
  box-shadow: 0 18px 50px color-mix(in srgb, #162423 10%, transparent);
  border-radius: 8px;
  padding: clamp(22px, 4vw, 42px);
}

.plot-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}

.plot-header h2 {
  margin: 0;
}

.plot-alert {
  margin-bottom: 16px;
}

.plot-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
  min-height: 120px;
}

.plot-card {
  border: 1px solid color-mix(in srgb, #162423 12%, transparent);
  border-radius: 8px;
  padding: 16px;
  background: #fff;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.plot-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.plot-code {
  font-size: 12px;
  color: color-mix(in srgb, #162423 55%, #1b7f82 45%);
}

.plot-meta {
  list-style: none;
  padding: 0;
  margin: 4px 0 10px;
  line-height: 1.9;
  color: color-mix(in srgb, #162423 78%, #1b7f82 22%);
}

.dialog-plot {
  margin: 0 0 12px;
  color: color-mix(in srgb, #162423 78%, #1b7f82 22%);
}
</style>
