<template>
  <div class="admin-dashboard">
    <div class="dashboard-header glass-card">
      <div class="header-left">
        <div class="admin-badge-icon">
          <ShieldAlert :size="28" />
        </div>
        <div>
          <h2>Super Admin Control Panel</h2>
          <p class="subtext">Register and configure multi-tenant IMAP client credentials</p>
        </div>
      </div>
      <div class="header-stats">
        <div class="stat-box">
          <span class="stat-value">IMAP SSL</span>
          <span class="stat-label">Security Protocol</span>
        </div>
      </div>
    </div>

    <!-- Client Creation Form -->
    <div class="content-grid">
      <div class="glass-card form-card">
        <div class="card-title">
          <UserPlus :size="20" class="icon-accent" />
          <h3>Register New Client Account</h3>
        </div>

        <!-- Quick Presets -->
        <div class="provider-presets">
          <span class="preset-title">Preset IMAP Providers:</span>
          <div class="preset-chips">
            <button
              v-for="p in providers"
              :key="p.name"
              type="button"
              class="chip-btn"
              :class="{ active: form.imap_host === p.host }"
              @click="applyProvider(p)"
            >
              {{ p.name }}
            </button>
          </div>
        </div>

        <form @submit.prevent="handleRegister">
          <div class="form-row">
            <div class="form-group half">
              <label class="form-label" for="client-username">Account Username *</label>
              <input
                id="client-username"
                v-model="form.username"
                type="text"
                class="form-control"
                placeholder="e.g. acmecorp_user"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label" for="client-password">Account Password *</label>
              <input
                id="client-password"
                v-model="form.password"
                type="password"
                class="form-control"
                placeholder="Client login password"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label" for="client-name">Client Name / Org *</label>
              <input
                id="client-name"
                v-model="form.name"
                type="text"
                class="form-control"
                placeholder="e.g. Acme Corporation"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label" for="client-email">Email Address *</label>
              <input
                id="client-email"
                v-model="form.email"
                type="email"
                class="form-control"
                placeholder="e.g. billing@acme.com"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label" for="client-imap-host">IMAP Server Host *</label>
              <input
                id="client-imap-host"
                v-model="form.imap_host"
                type="text"
                class="form-control"
                placeholder="imap.gmail.com"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label" for="client-imap-port">IMAP Server Port</label>
              <input
                id="client-imap-port"
                v-model.number="form.imap_port"
                type="number"
                class="form-control"
                placeholder="993"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label" for="client-app-password">
                <span>IMAP App Password *</span>
                <span class="badge badge-warning">Fernet Encrypted</span>
              </label>
              <input
                id="client-app-password"
                v-model="form.app_password"
                type="password"
                class="form-control"
                placeholder="Generated App Password"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label" for="client-mailbox">Default Mailbox</label>
              <input
                id="client-mailbox"
                v-model="form.mailbox"
                type="text"
                class="form-control"
                placeholder="INBOX"
                required
              />
            </div>
          </div>

          <div v-if="successMsg" class="alert-box alert-success">
            <CheckCircle2 :size="18" />
            <span>{{ successMsg }}</span>
          </div>

          <div v-if="errorMsg" class="alert-box alert-error">
            <AlertCircle :size="18" />
            <span>{{ errorMsg }}</span>
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-secondary" @click="resetForm">
              Reset Form
            </button>
            <button type="submit" class="btn btn-primary" :disabled="loading">
              <Loader2 v-if="loading" :size="18" class="spin" />
              <UserCheck v-else :size="18" />
              <span>{{ loading ? 'Registering...' : 'Register Client Account' }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { ShieldAlert, UserPlus, UserCheck, CheckCircle2, AlertCircle, Loader2 } from 'lucide-vue-next';
import api from '../api';

const emit = defineEmits(['notify']);

const providers = [
  { name: 'Gmail', host: 'imap.gmail.com', port: 993, mailbox: 'INBOX' },
  { name: 'Outlook / Office365', host: 'outlook.office365.com', port: 993, mailbox: 'INBOX' },
  { name: 'Yahoo', host: 'imap.mail.yahoo.com', port: 993, mailbox: 'INBOX' },
  { name: 'Custom', host: '', port: 993, mailbox: 'INBOX' }
];

const defaultForm = () => ({
  username: '',
  password: '',
  name: '',
  email: '',
  imap_host: 'imap.gmail.com',
  imap_port: 993,
  app_password: '',
  mailbox: 'INBOX'
});

const form = ref(defaultForm());
const loading = ref(false);
const successMsg = ref('');
const errorMsg = ref('');

const applyProvider = (provider) => {
  if (provider.host) {
    form.value.imap_host = provider.host;
    form.value.imap_port = provider.port;
    form.value.mailbox = provider.mailbox;
  }
};

const resetForm = () => {
  form.value = defaultForm();
  successMsg.value = '';
  errorMsg.value = '';
};

const handleRegister = async () => {
  loading.value = true;
  successMsg.value = '';
  errorMsg.value = '';

  try {
    const res = await api.createClient(form.value);
    successMsg.value = `Client '${res.username}' (ID: ${res.client_id}) registered successfully!`;
    emit('notify', { type: 'success', message: successMsg.value });
    resetForm();
  } catch (err) {
    if (err.response && err.response.data && err.response.data.detail) {
      errorMsg.value = err.response.data.detail;
    } else {
      errorMsg.value = 'Failed to register client account. Please check input parameters.';
    }
    emit('notify', { type: 'error', message: errorMsg.value });
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.admin-dashboard {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 1000px;
  margin: 0 auto;
  width: 100%;
}

.dashboard-header {
  padding: 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.admin-badge-icon {
  width: 52px;
  height: 52px;
  border-radius: var(--radius-md);
  background: rgba(99, 102, 241, 0.15);
  border: 1px solid rgba(99, 102, 241, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
}

.subtext {
  font-size: 0.88rem;
  color: var(--text-muted);
}

.stat-box {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.stat-value {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--emerald);
}

.stat-label {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.form-card {
  padding: 28px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border-color);
}

.icon-accent {
  color: var(--primary);
}

.provider-presets {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.preset-title {
  font-size: 0.82rem;
  color: var(--text-muted);
}

.preset-chips {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.chip-btn {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  color: var(--text-muted);
  padding: 5px 12px;
  border-radius: 9999px;
  font-size: 0.8rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.chip-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: var(--text-main);
}

.chip-btn.active {
  background: rgba(99, 102, 241, 0.2);
  border-color: var(--primary);
  color: #fff;
  font-weight: 600;
}

.form-row {
  display: flex;
  gap: 16px;
}

.half {
  flex: 1;
}

.alert-box {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border-radius: var(--radius-md);
  margin-bottom: 20px;
  font-size: 0.9rem;
}

.alert-success {
  background: rgba(16, 185, 129, 0.12);
  border: 1px solid rgba(16, 185, 129, 0.3);
  color: var(--emerald);
}

.alert-error {
  background: rgba(244, 63, 94, 0.12);
  border: 1px solid rgba(244, 63, 94, 0.3);
  color: var(--rose);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 12px;
}
</style>
