<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content glass-card attachment-viewer-modal">
      <div class="modal-header">
        <div class="header-title">
          <FileText :size="24" class="header-icon" />
          <div>
            <h3>In-Memory Attachment Text Inspector</h3>
            <p class="header-sub">Extracted text content from RAM for Email ID: <span class="code-text">{{ msgId }}</span></p>
          </div>
        </div>
        <button class="icon-btn" @click="$emit('close')">
          <X :size="20" />
        </button>
      </div>

      <div class="modal-body">
        <div v-if="loading" class="loading-box">
          <Loader2 :size="32" class="spin icon-primary" />
          <p>Connecting to IMAP & extracting attachment texts in RAM...</p>
        </div>

        <div v-else-if="errorMsg" class="error-box">
          <AlertCircle :size="20" />
          <span>{{ errorMsg }}</span>
        </div>

        <div v-else-if="!attachmentsData || attachmentsData.length === 0" class="empty-box">
          <FileQuestion :size="36" />
          <p>No readable text attachments found for this email.</p>
        </div>

        <div v-else class="attachments-list">
          <div
            v-for="(att, idx) in attachmentsData"
            :key="idx"
            class="attachment-card"
          >
            <div class="att-header">
              <div class="att-filename">
                <Paperclip :size="16" />
                <span>{{ att.filename }}</span>
              </div>
              <div class="att-actions">
                <button class="btn btn-secondary btn-xs" @click="copyText(att.text_content)">
                  <Copy :size="14" /> Copy Text
                </button>
                <button class="btn btn-primary btn-xs" @click="download(att.filename)">
                  <Download :size="14" /> Download Binary
                </button>
              </div>
            </div>

            <div class="att-body">
              <pre>{{ att.text_content }}</pre>
            </div>
          </div>
        </div>
      </div>

      <div class="modal-footer">
        <button class="btn btn-secondary" @click="$emit('close')">Close Inspector</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { FileText, X, Loader2, AlertCircle, FileQuestion, Paperclip, Copy, Download } from 'lucide-vue-next';
import api from '../api';

const props = defineProps({
  msgId: {
    type: String,
    required: true
  }
});

const emit = defineEmits(['close', 'notify']);

const loading = ref(true);
const attachmentsData = ref([]);
const errorMsg = ref('');

const fetchText = async () => {
  loading.value = true;
  errorMsg.value = '';

  try {
    const res = await api.viewAttachments(props.msgId);
    attachmentsData.value = res.attachments || [];
  } catch (err) {
    if (err.response && err.response.data && err.response.data.detail) {
      errorMsg.value = err.response.data.detail;
    } else {
      errorMsg.value = 'Failed to extract attachment text from backend.';
    }
  } finally {
    loading.value = false;
  }
};

const copyText = (text) => {
  if (text) {
    navigator.clipboard.writeText(text);
    emit('notify', { type: 'success', message: 'Text copied to clipboard!' });
  }
};

const download = async (filename) => {
  try {
    const blob = await api.downloadAttachment(props.msgId, filename);
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
    emit('notify', { type: 'success', message: `Downloading ${filename}...` });
  } catch (err) {
    emit('notify', { type: 'error', message: `Failed to download ${filename}` });
  }
};

onMounted(() => {
  fetchText();
});
</script>

<style scoped>
.attachment-viewer-modal {
  max-width: 850px;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-icon {
  color: var(--cyan);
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
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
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

.attachments-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.attachment-card {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow: hidden;
}

.att-header {
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.att-filename {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 0.9rem;
}

.att-actions {
  display: flex;
  gap: 8px;
}

.btn-xs {
  padding: 4px 10px;
  font-size: 0.78rem;
}

.att-body {
  padding: 16px;
  max-height: 250px;
  overflow-y: auto;
  background: rgba(0, 0, 0, 0.2);
}

.att-body pre {
  font-family: var(--font-mono);
  font-size: 0.85rem;
  white-space: pre-wrap;
  word-break: break-word;
  color: #cbd5e1;
  line-height: 1.5;
}
</style>
