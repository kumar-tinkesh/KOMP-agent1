<template>
  <div class="client-dashboard">
    <!-- Header Summary & Inbox Toolbar -->
    <div class="dashboard-header glass-card">
      <div class="header-left">
        <div class="mailbox-icon">
          <Inbox :size="28" />
        </div>
        <div>
          <h2>Client Email Inbox</h2>
          <p class="subtext">
            <template v-if="inboxData">
              Connected to <strong>{{ inboxData.email_address }}</strong> ({{ inboxData.mailbox }})
            </template>
            <template v-else>
              Manage multi-tenant IMAP mail and automated attachment processing
            </template>
          </p>
        </div>
      </div>

      <!-- Controls Toolbar -->
      <div class="toolbar">
        <div class="filter-group">
          <label class="filter-label">Filter:</label>
          <select v-model="statusFilter" class="form-control select-sm" @change="loadEmails">
            <option value="ALL">All Emails</option>
            <option value="UNSEEN">Unread (UNSEEN)</option>
            <option value="SEEN">Read (SEEN)</option>
          </select>
        </div>

        <div class="filter-group">
          <label class="filter-label">Limit:</label>
          <select v-model.number="emailLimit" class="form-control select-sm" @change="loadEmails">
            <option :value="5">5 Latest</option>
            <option :value="10">10 Latest</option>
            <option :value="20">20 Latest</option>
            <option :value="50">50 Latest</option>
          </select>
        </div>

        <button class="btn btn-primary btn-sm" :disabled="loading" @click="loadEmails">
          <RefreshCw :size="16" :class="{ spin: loading }" />
          <span>{{ loading ? 'Syncing...' : 'Fetch Mail' }}</span>
        </button>
      </div>
    </div>

    <!-- Error Banner -->
    <div v-if="errorMsg" class="glass-card error-banner">
      <AlertTriangle :size="20" class="error-icon" />
      <div>
        <h4>IMAP Connection Error</h4>
        <p>{{ errorMsg }}</p>
      </div>
    </div>

    <!-- Main Content Area: Split View (Emails List & Email Detail Reader) -->
    <div class="inbox-layout">
      <!-- Left: Email List Panel -->
      <div class="glass-card email-list-panel">
        <div class="panel-header">
          <div class="panel-title">
            <MailCheck :size="18" />
            <span>Messages ({{ emailsList.length }})</span>
          </div>
          <span v-if="inboxData" class="badge badge-cyan">{{ inboxData.status_filter }}</span>
        </div>

        <div v-if="loading && emailsList.length === 0" class="loading-state">
          <Loader2 :size="32" class="spin icon-primary" />
          <p>Connecting to IMAP Server & Fetching Emails...</p>
        </div>

        <div v-else-if="emailsList.length === 0" class="empty-state">
          <Mail :size="40" class="empty-icon" />
          <p>No messages found matching filter settings.</p>
        </div>

        <div v-else class="emails-scroll">
          <div
            v-for="msg in emailsList"
            :key="msg.msg_id || msg.id"
            class="email-item"
            :class="{ active: selectedEmail && (selectedEmail.msg_id || selectedEmail.id) === (msg.msg_id || msg.id) }"
            @click="selectEmail(msg)"
          >
            <div class="item-top">
              <span class="sender-name">{{ msg.from || msg.sender }}</span>
              <span class="date-stamp">{{ formatDate(msg.date) }}</span>
            </div>
            <div class="subject-line">{{ msg.subject || '(No Subject)' }}</div>
            <div class="snippet-line">{{ getSnippet(msg) }}</div>
            
            <div class="item-bottom">
              <span v-if="hasAttachments(msg)" class="badge badge-warning">
                <Paperclip :size="12" /> Attachment
              </span>
              <span v-else class="badge badge-primary">
                Text Only
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Right: Detailed Email Reader & Action triggers -->
      <div class="glass-card email-detail-panel">
        <template v-if="selectedEmail">
          <div class="detail-header">
            <h3 class="detail-subject">{{ selectedEmail.subject || '(No Subject)' }}</h3>
            <div class="detail-meta">
              <div class="meta-row">
                <span class="meta-label">From:</span>
                <span class="meta-value">{{ selectedEmail.from || selectedEmail.sender }}</span>
              </div>
              <div class="meta-row">
                <span class="meta-label">Date:</span>
                <span class="meta-value">{{ selectedEmail.date }}</span>
              </div>
              <div class="meta-row">
                <span class="meta-label">ID:</span>
                <span class="meta-value code-font">{{ selectedEmail.msg_id || selectedEmail.id }}</span>
              </div>
            </div>
          </div>

          <!-- AI Actions Toolbar -->
          <div class="action-bar">
            <span class="action-title">AI Actions:</span>
            <div class="action-buttons">
              <button
                class="btn btn-accent btn-sm"
                @click="$emit('open-attachments-analyze', selectedEmail.msg_id || selectedEmail.id)"
              >
                <Sparkles :size="16" />
                <span>Summarize AI</span>
              </button>

              <button
                v-if="selectedEmail.has_attachment"
                class="btn btn-secondary btn-sm"
                @click="$emit('open-attachments-view', selectedEmail.msg_id || selectedEmail.id)"
              >
                <FileText :size="16" />
                <span>View Attachments Text</span>
              </button>
            </div>
          </div>

          <!-- Email Body Content -->
          <div class="email-body">
            <pre v-if="selectedEmail.body">{{ selectedEmail.body }}</pre>
            <div v-else class="body-placeholder">
              <FileCode :size="32" />
              <p>Email content loaded.</p>
            </div>
          </div>
        </template>

        <template v-else>
          <div class="no-selection-state">
            <MailOpen :size="48" class="placeholder-icon" />
            <h3>Select an Email to Read</h3>
            <p>Click any email from the left inbox list to view header details, full body, and run attachment text extraction or Gemini LLM analysis.</p>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import {
  Inbox, RefreshCw, AlertTriangle, MailCheck, Mail, Loader2,
  Paperclip, FileText, Sparkles, FileCode, MailOpen
} from 'lucide-vue-next';
import api from '../api';

const emit = defineEmits(['notify', 'open-attachments-view', 'open-attachments-analyze']);

const statusFilter = ref('ALL');
const emailLimit = ref(10);
const loading = ref(false);
const emailsList = ref([]);
const inboxData = ref(null);
const selectedEmail = ref(null);
const errorMsg = ref('');

const loadEmails = async () => {
  loading.value = true;
  errorMsg.value = '';

  try {
    const res = await api.fetchEmails({
      limit: emailLimit.value,
      status_filter: statusFilter.value
    });

    inboxData.value = res;
    emailsList.value = res.emails || [];

    if (emailsList.value.length > 0) {
      selectedEmail.value = emailsList.value[0];
    } else {
      selectedEmail.value = null;
    }
  } catch (err) {
    if (err.response && err.response.data && err.response.data.detail) {
      errorMsg.value = err.response.data.detail;
    } else {
      errorMsg.value = 'Failed to fetch emails from IMAP backend. Verify host credentials.';
    }
    emit('notify', { type: 'error', message: errorMsg.value });
  } finally {
    loading.value = false;
  }
};

const selectEmail = (msg) => {
  selectedEmail.value = msg;
};

const hasAttachments = (msg) => {
  return msg.has_attachments || (msg.attachments && msg.attachments.length > 0);
};

const getSnippet = (msg) => {
  if (msg.snippet) return msg.snippet;
  if (msg.body) return msg.body.substring(0, 100) + '...';
  return 'No preview text available.';
};

const formatDate = (dateStr) => {
  if (!dateStr) return '';
  try {
    const d = new Date(dateStr);
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  } catch (e) {
    return dateStr;
  }
};

onMounted(() => {
  loadEmails();
});
</script>

<style scoped>
.client-dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 1300px;
  margin: 0 auto;
  width: 100%;
}

.dashboard-header {
  padding: 20px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.mailbox-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  background: rgba(6, 182, 212, 0.15);
  border: 1px solid rgba(6, 182, 212, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--cyan);
}

.subtext {
  font-size: 0.85rem;
  color: var(--text-muted);
}

.toolbar {
  display: flex;
  align-items: center;
  gap: 16px;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-label {
  font-size: 0.8rem;
  color: var(--text-muted);
}

.select-sm {
  padding: 6px 12px;
  font-size: 0.85rem;
  width: auto;
}

.error-banner {
  padding: 16px 20px;
  border-left: 4px solid var(--rose);
  display: flex;
  align-items: center;
  gap: 14px;
}

.error-icon {
  color: var(--rose);
}

.inbox-layout {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 20px;
  height: 650px;
  max-height: calc(100vh - 200px);
}

.email-list-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  max-height: 650px;
  overflow: hidden;
}

.panel-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.panel-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.loading-state, .empty-state {
  padding: 40px 20px;
  text-align: center;
  color: var(--text-muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.icon-primary { color: var(--primary); }
.empty-icon { opacity: 0.4; }

.emails-scroll {
  overflow-y: auto;
  flex: 1;
  max-height: 100%;
  scrollbar-width: thin;
  scrollbar-color: rgba(99, 102, 241, 0.5) rgba(15, 23, 42, 0.6);
}

.emails-scroll::-webkit-scrollbar {
  width: 7px;
}

.emails-scroll::-webkit-scrollbar-track {
  background: rgba(15, 23, 42, 0.6);
  border-radius: 4px;
}

.emails-scroll::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, var(--primary), #818cf8);
  border-radius: 4px;
}

.emails-scroll::-webkit-scrollbar-thumb:hover {
  background: var(--primary);
}

.email-item {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
  transition: all 0.2s ease;
}

.email-item:hover {
  background: rgba(255, 255, 255, 0.03);
}

.email-item.active {
  background: rgba(99, 102, 241, 0.12);
  border-left: 4px solid var(--primary);
}

.item-top {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}

.sender-name {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--text-main);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.date-stamp {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.subject-line {
  font-size: 0.86rem;
  font-weight: 500;
  color: #e2e8f0;
  margin-bottom: 6px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.snippet-line {
  font-size: 0.78rem;
  color: var(--text-muted);
  line-height: 1.3;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 8px;
}

.item-bottom {
  display: flex;
  gap: 6px;
}

/* Right Detail Reader */
.email-detail-panel {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow-y: auto;
}

.detail-subject {
  font-size: 1.3rem;
  font-weight: 700;
  margin-bottom: 12px;
}

.detail-meta {
  background: rgba(15, 23, 42, 0.6);
  padding: 14px 18px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.meta-row {
  display: flex;
  gap: 12px;
  font-size: 0.88rem;
}

.meta-label {
  color: var(--text-muted);
  width: 50px;
  font-weight: 500;
}

.meta-value {
  color: var(--text-main);
}

.code-font {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--cyan);
}

.action-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 18px;
  background: rgba(99, 102, 241, 0.08);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: var(--radius-md);
}

.action-title {
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--text-muted);
}

.action-buttons {
  display: flex;
  gap: 10px;
}

.email-body {
  flex: 1;
  background: rgba(15, 23, 42, 0.5);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 20px;
  overflow-y: auto;
}

.email-body pre {
  font-family: var(--font-main);
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.6;
  font-size: 0.94rem;
  color: #cbd5e1;
}

.no-selection-state {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: var(--text-muted);
  gap: 14px;
  padding: 60px 20px;
}

.placeholder-icon {
  opacity: 0.3;
}
</style>
