<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content glass-card analyzer-modal">
      <div class="modal-header">
        <div class="header-title">
          <div class="sparkles-icon">
            <Sparkles :size="24" />
          </div>
          <div>
            <h3>Gemini AI LLM Attachment Extraction</h3>
            <p class="header-sub">Structured invoice & timesheet parsing for Email ID: <span class="code-text">{{ msgId }}</span></p>
          </div>
        </div>
        <button class="icon-btn" @click="$emit('close')">
          <X :size="20" />
        </button>
      </div>

      <div class="modal-body">
        <div v-if="loading" class="loading-box">
          <Loader2 :size="36" class="spin icon-accent" />
          <p>Running Gemini AI LLM extraction on attachments in RAM...</p>
          <span class="loading-sub">Parsing invoice metadata, contractor hours, hourly rates, and dynamic key-values</span>
        </div>

        <div v-else-if="errorMsg" class="error-box">
          <AlertTriangle :size="20" />
          <span>{{ errorMsg }}</span>
        </div>

        <div v-else-if="!analysisData || analysisData.results.length === 0" class="empty-box">
          <FileQuestion :size="36" />
          <p>No attachments available to analyze.</p>
        </div>

        <div v-else class="results-container">
          <div class="results-meta-bar">
            <span>Analyzed Files: <strong>{{ analysisData.analyzed_count }}</strong></span>
            <button class="btn btn-secondary btn-xs" @click="showRawJson = !showRawJson">
              <Code :size="14" />
              <span>{{ showRawJson ? 'View Structured Cards' : 'View Raw JSON' }}</span>
            </button>
          </div>

          <!-- Raw JSON View -->
          <div v-if="showRawJson" class="raw-json-card">
            <div class="json-actions">
              <button class="btn btn-secondary btn-xs" @click="copyJson">
                <Copy :size="14" /> Copy JSON
              </button>
            </div>
            <pre>{{ JSON.stringify(analysisData, null, 2) }}</pre>
          </div>

          <!-- Structured Card View -->
          <div v-else class="files-list">
            <div
              v-for="(res, idx) in analysisData.results"
              :key="idx"
              class="analysis-file-card"
            >
              <div class="file-card-header">
                <div class="file-title">
                  <FileText :size="18" class="icon-accent" />
                  <span>{{ res.filename }}</span>
                </div>
                <span :class="['badge', res.status === 'Success' ? 'badge-success' : 'badge-danger']">
                  {{ res.status }}
                </span>
              </div>

              <div v-if="res.extracted_data" class="extracted-content">
                <!-- Summary Metrics Bar -->
                <div class="metrics-grid">
                  <div class="metric-box">
                    <span class="m-label">Invoice #</span>
                    <span class="m-val">{{ res.extracted_data.invoice_number || 'N/A' }}</span>
                  </div>
                  <div class="metric-box">
                    <span class="m-label">Invoice Date</span>
                    <span class="m-val">{{ res.extracted_data.invoice_date || 'N/A' }}</span>
                  </div>
                  <div class="metric-box">
                    <span class="m-label">Billing Period</span>
                    <span class="m-val">{{ res.extracted_data.billing_period || 'N/A' }}</span>
                  </div>
                  <div class="metric-box highlight">
                    <span class="m-label">Total Amount Due</span>
                    <span class="m-val text-emerald">{{ res.extracted_data.total_amount_due || 'N/A' }}</span>
                  </div>
                </div>

                <!-- Contractors Section -->
                <div v-if="res.extracted_data.contractors && res.extracted_data.contractors.length > 0" class="section-box">
                  <h4 class="section-title">
                    <Users :size="16" /> Contractors / Timesheets ({{ res.extracted_data.contractors.length }})
                  </h4>
                  
                  <div
                    v-for="(c, cIdx) in res.extracted_data.contractors"
                    :key="cIdx"
                    class="contractor-card"
                  >
                    <div class="c-header">
                      <span class="c-name">{{ c.name || 'Unnamed Contractor' }}</span>
                      <span v-if="c.position" class="badge badge-cyan">{{ c.position }}</span>
                    </div>

                    <div class="c-details">
                      <div><strong>Rate:</strong> {{ c.hourly_rate || 'N/A' }}</div>
                      <div><strong>Hours:</strong> {{ c.total_hours || 'N/A' }}</div>
                      <div><strong>Amount:</strong> {{ c.amount_due || 'N/A' }}</div>
                      <div><strong>Payable To:</strong> {{ c.payable_to || 'N/A' }}</div>
                    </div>

                    <!-- Contractor Tasks -->
                    <div v-if="c.tasks && c.tasks.length > 0" class="tasks-table-wrapper">
                      <table class="tasks-table">
                        <thead>
                          <tr>
                            <th>Task</th>
                            <th>Date</th>
                            <th>Duration</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="(t, tIdx) in c.tasks" :key="tIdx">
                            <td>{{ t.task_name }}</td>
                            <td>{{ t.date }}</td>
                            <td>{{ t.duration }}</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>

                <!-- Dynamic Additional Metadata -->
                <div
                  v-if="res.extracted_data.additional_metadata && Object.keys(res.extracted_data.additional_metadata).length > 0"
                  class="section-box"
                >
                  <h4 class="section-title">
                    <Info :size="16" /> Dynamic Document Metadata
                  </h4>
                  <div class="meta-tags">
                    <div
                      v-for="(val, key) in res.extracted_data.additional_metadata"
                      :key="key"
                      class="meta-chip"
                    >
                      <span class="k-label">{{ key }}:</span>
                      <span class="k-val">{{ val }}</span>
                    </div>
                  </div>
                </div>

                <!-- Additional Notes -->
                <div v-if="res.extracted_data.additional_notes" class="section-box">
                  <h4 class="section-title"><FileText :size="16" /> Notes</h4>
                  <p class="notes-text">{{ res.extracted_data.additional_notes }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="modal-footer">
        <button class="btn btn-secondary" @click="$emit('close')">Close Analysis</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import {
  Sparkles, X, Loader2, AlertTriangle, FileQuestion, Code, Copy,
  FileText, Users, Info
} from 'lucide-vue-next';
import api from '../api';

const props = defineProps({
  msgId: {
    type: String,
    required: true
  }
});

const emit = defineEmits(['close', 'notify']);

const loading = ref(true);
const analysisData = ref(null);
const errorMsg = ref('');
const showRawJson = ref(false);

const runAnalysis = async () => {
  loading.value = true;
  errorMsg.value = '';

  try {
    const res = await api.analyzeAttachments(props.msgId);
    analysisData.value = res;
  } catch (err) {
    if (err.response && err.response.data && err.response.data.detail) {
      errorMsg.value = err.response.data.detail;
    } else {
      errorMsg.value = 'Failed to execute Gemini AI LLM analysis.';
    }
  } finally {
    loading.value = false;
  }
};

const copyJson = () => {
  if (analysisData.value) {
    navigator.clipboard.writeText(JSON.stringify(analysisData.value, null, 2));
    emit('notify', { type: 'success', message: 'JSON copied to clipboard!' });
  }
};

onMounted(() => {
  runAnalysis();
});
</script>

<style scoped>
.analyzer-modal {
  max-width: 950px;
}

.sparkles-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--cyan), var(--primary));
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: 0 0 15px rgba(6, 182, 212, 0.4);
}

.header-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.code-text {
  font-family: var(--font-mono);
  color: var(--cyan);
}

.icon-btn {
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
}

.loading-box, .empty-box {
  padding: 50px 20px;
  text-align: center;
  color: var(--text-muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.loading-sub {
  font-size: 0.8rem;
  color: var(--text-dim);
}

.error-box {
  padding: 16px;
  background: rgba(244, 63, 94, 0.12);
  border: 1px solid rgba(244, 63, 94, 0.3);
  border-radius: var(--radius-md);
  color: var(--rose);
  display: flex;
  align-items: center;
  gap: 10px;
}

.results-meta-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  font-size: 0.88rem;
  color: var(--text-muted);
}

.btn-xs {
  padding: 4px 10px;
  font-size: 0.78rem;
}

.raw-json-card {
  background: rgba(0, 0, 0, 0.4);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 16px;
  position: relative;
  max-height: 450px;
  overflow-y: auto;
}

.json-actions {
  position: absolute;
  top: 12px;
  right: 12px;
}

.raw-json-card pre {
  font-family: var(--font-mono);
  font-size: 0.82rem;
  color: #a5f3fc;
  line-height: 1.4;
}

.files-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.analysis-file-card {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 20px;
}

.file-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border-color);
}

.file-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.icon-accent { color: var(--cyan); }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}

.metric-box {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 12px;
  display: flex;
  flex-direction: column;
}

.metric-box.highlight {
  background: rgba(16, 185, 129, 0.08);
  border-color: rgba(16, 185, 129, 0.3);
}

.m-label {
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-bottom: 4px;
}

.m-val {
  font-size: 1.05rem;
  font-weight: 700;
}

.text-emerald { color: var(--emerald); }

.section-box {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px dashed var(--border-color);
}

.section-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.9rem;
  color: var(--text-muted);
  margin-bottom: 12px;
}

.contractor-card {
  background: rgba(0, 0, 0, 0.25);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 14px;
  margin-bottom: 12px;
}

.c-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.c-name {
  font-weight: 600;
  font-size: 0.95rem;
}

.c-details {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  font-size: 0.84rem;
  color: var(--text-muted);
  margin-bottom: 10px;
}

.tasks-table-wrapper {
  overflow-x: auto;
  margin-top: 8px;
}

.tasks-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8rem;
}

.tasks-table th, .tasks-table td {
  padding: 6px 10px;
  border: 1px solid var(--border-color);
  text-align: left;
}

.tasks-table th {
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-muted);
}

.meta-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.meta-chip {
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.25);
  padding: 6px 12px;
  border-radius: 9999px;
  font-size: 0.8rem;
  display: flex;
  gap: 6px;
}

.k-label { color: var(--text-muted); }
.k-val { font-weight: 600; color: #fff; }

.notes-text {
  font-size: 0.86rem;
  color: var(--text-muted);
  line-height: 1.5;
}
</style>
