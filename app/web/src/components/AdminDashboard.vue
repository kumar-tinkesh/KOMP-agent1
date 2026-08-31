<template>
  <div class="admin-dashboard">
    <!-- Header -->
    <div class="dashboard-header glass-card">
      <div class="header-left">
        <div class="admin-badge-icon">
          <ShieldAlert :size="28" />
        </div>
        <div>
          <h2>Super Admin Control Panel</h2>
          <p class="subtext">Manage multi-tenant IMAP clients, credentials, and settings</p>
        </div>
      </div>
      <div class="header-stats">
        <div class="stat-box">
          <span class="stat-value">{{ clients.length }}</span>
          <span class="stat-label">Total Clients</span>
        </div>
        <div class="stat-box">
          <span class="stat-value text-emerald">{{ activeClientsCount }}</span>
          <span class="stat-label">Active Clients</span>
        </div>
        <button class="btn btn-primary btn-sm" @click="openCreateModal">
          <UserPlus :size="16" />
          <span>Add New Client</span>
        </button>
      </div>
    </div>

    <!-- Main Content: Clients Directory -->
    <div class="glass-card directory-card">
      <div class="directory-toolbar">
        <div class="card-title">
          <Users :size="20" class="icon-accent" />
          <h3>Client Directory</h3>
          <span class="badge badge-info">{{ filteredClients.length }} clients</span>
        </div>

        <div class="toolbar-actions">
          <div class="search-box">
            <Search :size="16" class="search-icon" />
            <input
              v-model="searchQuery"
              type="text"
              class="search-input"
              placeholder="Search by name, email, username..."
            />
            <button v-if="searchQuery" class="clear-search" @click="searchQuery = ''">
              <X :size="14" />
            </button>
          </div>

          <button class="btn btn-icon" title="Refresh list" :disabled="loading" @click="fetchClients">
            <RefreshCw :size="16" :class="{ spin: loading }" />
          </button>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading && clients.length === 0" class="loading-state">
        <Loader2 :size="32" class="spin icon-accent" />
        <p>Loading registered clients...</p>
      </div>

      <!-- Empty State -->
      <div v-else-if="filteredClients.length === 0" class="empty-state">
        <Users :size="48" class="empty-icon" />
        <h4>No clients found</h4>
        <p v-if="searchQuery">No clients matching "{{ searchQuery }}". Try a different search.</p>
        <p v-else>No clients registered yet. Click "Add New Client" to get started.</p>
        <button v-if="!searchQuery" class="btn btn-primary btn-sm mt-12" @click="openCreateModal">
          <UserPlus :size="16" />
          <span>Register First Client</span>
        </button>
      </div>

      <!-- Clients Table -->
      <div v-else class="table-responsive">
        <table class="client-table">
          <thead>
            <tr>
              <th>Client / Org</th>
              <th>Username</th>
              <th>Email</th>
              <th>IMAP Server</th>
              <th>Mailbox</th>
              <th>Status</th>
              <th class="text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="client in filteredClients" :key="client.client_id" class="table-row">
              <td class="cell-name">
                <div class="client-avatar">{{ client.name.charAt(0).toUpperCase() }}</div>
                <div>
                  <div class="font-weight-600">{{ client.name }}</div>
                  <div class="text-muted text-xs">ID: #{{ client.client_id }}</div>
                </div>
              </td>
              <td>
                <span class="code-badge">{{ client.username }}</span>
              </td>
              <td class="text-muted">{{ client.email }}</td>
              <td>
                <div class="imap-info">
                  <Server :size="14" class="text-muted" />
                  <span>{{ client.imap_host }}:{{ client.imap_port }}</span>
                </div>
              </td>
              <td>
                <span class="code-badge secondary">{{ client.mailbox || 'INBOX' }}</span>
              </td>
              <td>
                <span class="badge" :class="client.is_active !== 0 ? 'badge-success' : 'badge-danger'">
                  <span class="status-dot"></span>
                  {{ client.is_active !== 0 ? 'Active' : 'Inactive' }}
                </span>
              </td>
              <td class="text-right">
                <div class="action-buttons">
                  <button
                    class="btn-action edit"
                    title="Edit Client"
                    @click="openEditModal(client)"
                  >
                    <Edit3 :size="15" />
                  </button>
                  <button
                    class="btn-action delete"
                    title="Delete Client"
                    @click="openDeleteModal(client)"
                  >
                    <Trash2 :size="15" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Create Client Modal -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeCreateModal">
      <div class="modal-card glass-card">
        <div class="modal-header">
          <div class="modal-title">
            <UserPlus :size="20" class="icon-accent" />
            <h3>Register New Client Account</h3>
          </div>
          <button class="btn-close" @click="closeCreateModal"><X :size="18" /></button>
        </div>

        <!-- Quick Presets -->
        <div class="provider-presets">
          <span class="preset-title">Presets:</span>
          <div class="preset-chips">
            <button
              v-for="p in providers"
              :key="p.name"
              type="button"
              class="chip-btn"
              :class="{ active: createForm.imap_host === p.host }"
              @click="applyProvider(p)"
            >
              {{ p.name }}
            </button>
          </div>
        </div>

        <form @submit.prevent="handleCreate">
          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">Account Username *</label>
              <input
                v-model="createForm.username"
                type="text"
                class="form-control"
                placeholder="e.g. acmecorp_user"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label">Account Password *</label>
              <input
                v-model="createForm.password"
                type="password"
                class="form-control"
                placeholder="Client login password"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">Client Name / Org *</label>
              <input
                v-model="createForm.name"
                type="text"
                class="form-control"
                placeholder="e.g. Acme Corporation"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label">Email Address *</label>
              <input
                v-model="createForm.email"
                type="email"
                class="form-control"
                placeholder="e.g. billing@acme.com"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">IMAP Server Host *</label>
              <input
                v-model="createForm.imap_host"
                type="text"
                class="form-control"
                placeholder="imap.gmail.com"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label">IMAP Server Port</label>
              <input
                v-model.number="createForm.imap_port"
                type="number"
                class="form-control"
                placeholder="993"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">
                <span>IMAP App Password *</span>
                <span class="badge badge-warning text-xs">Fernet Encrypted</span>
              </label>
              <input
                v-model="createForm.app_password"
                type="password"
                class="form-control"
                placeholder="Generated App Password"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label">Default Mailbox</label>
              <input
                v-model="createForm.mailbox"
                type="text"
                class="form-control"
                placeholder="INBOX"
                required
              />
            </div>
          </div>

          <div v-if="createError" class="alert-box alert-error">
            <AlertCircle :size="18" />
            <span>{{ createError }}</span>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeCreateModal">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="submitting">
              <Loader2 v-if="submitting" :size="18" class="spin" />
              <UserCheck v-else :size="18" />
              <span>{{ submitting ? 'Registering...' : 'Register Client Account' }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Edit Client Modal -->
    <div v-if="showEditModal" class="modal-overlay" @click.self="closeEditModal">
      <div class="modal-card glass-card">
        <div class="modal-header">
          <div class="modal-title">
            <Edit3 :size="20" class="icon-accent" />
            <h3>Edit Client Profile</h3>
          </div>
          <button class="btn-close" @click="closeEditModal"><X :size="18" /></button>
        </div>

        <form @submit.prevent="handleUpdate">
          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">Client Name / Org *</label>
              <input
                v-model="editForm.name"
                type="text"
                class="form-control"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label">Email Address *</label>
              <input
                v-model="editForm.email"
                type="email"
                class="form-control"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">Username *</label>
              <input
                v-model="editForm.username"
                type="text"
                class="form-control"
                required
              />
            </div>
            <div class="form-group half">
              <label class="form-label">Status</label>
              <select v-model.number="editForm.is_active" class="form-control">
                <option :value="1">Active</option>
                <option :value="0">Inactive</option>
              </select>
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">IMAP Server Host</label>
              <input
                v-model="editForm.imap_host"
                type="text"
                class="form-control"
                placeholder="imap.gmail.com"
              />
            </div>
            <div class="form-group half">
              <label class="form-label">IMAP Server Port</label>
              <input
                v-model.number="editForm.imap_port"
                type="number"
                class="form-control"
                placeholder="993"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group half">
              <label class="form-label">Default Mailbox</label>
              <input
                v-model="editForm.mailbox"
                type="text"
                class="form-control"
                placeholder="INBOX"
              />
            </div>
            <div class="form-group half">
              <label class="form-label">New Password <span class="text-muted">(Optional)</span></label>
              <input
                v-model="editForm.password"
                type="password"
                class="form-control"
                placeholder="Leave blank to keep current"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group full">
              <label class="form-label">
                <span>New IMAP App Password</span>
                <span class="text-muted">(Optional - leave blank to keep current)</span>
              </label>
              <input
                v-model="editForm.app_password"
                type="password"
                class="form-control"
                placeholder="Enter new app password to overwrite"
              />
            </div>
          </div>

          <div v-if="editError" class="alert-box alert-error">
            <AlertCircle :size="18" />
            <span>{{ editError }}</span>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeEditModal">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="submitting">
              <Loader2 v-if="submitting" :size="18" class="spin" />
              <Check v-else :size="18" />
              <span>{{ submitting ? 'Saving...' : 'Save Changes' }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Delete Client Modal -->
    <div v-if="showDeleteModal" class="modal-overlay" @click.self="closeDeleteModal">
      <div class="modal-card glass-card danger-modal">
        <div class="modal-header">
          <div class="modal-title text-rose">
            <Trash2 :size="22" />
            <h3>Delete Client Account</h3>
          </div>
          <button class="btn-close" @click="closeDeleteModal"><X :size="18" /></button>
        </div>

        <div class="modal-body">
          <p>Are you sure you want to delete the client <strong>"{{ targetClient?.name }}"</strong> (Username: <code>{{ targetClient?.username }}</code>)?</p>
          <div class="warning-box">
            <AlertCircle :size="18" class="text-rose" />
            <span>This action will permanently remove the client profile and associated user account.</span>
          </div>
        </div>

        <div v-if="deleteError" class="alert-box alert-error">
          <AlertCircle :size="18" />
          <span>{{ deleteError }}</span>
        </div>

        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" @click="closeDeleteModal">Cancel</button>
          <button type="button" class="btn btn-danger" :disabled="submitting" @click="handleDelete">
            <Loader2 v-if="submitting" :size="18" class="spin" />
            <Trash2 v-else :size="18" />
            <span>{{ submitting ? 'Deleting...' : 'Delete Client' }}</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import {
  ShieldAlert,
  UserPlus,
  UserCheck,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Users,
  Search,
  X,
  RefreshCw,
  Edit3,
  Trash2,
  Check,
  Server
} from 'lucide-vue-next';
import api from '../api';

const emit = defineEmits(['notify']);

// --- Presets ---
const providers = [
  { name: 'Gmail', host: 'imap.gmail.com', port: 993, mailbox: 'INBOX' },
  { name: 'Outlook / Office365', host: 'outlook.office365.com', port: 993, mailbox: 'INBOX' },
  { name: 'Yahoo', host: 'imap.mail.yahoo.com', port: 993, mailbox: 'INBOX' },
  { name: 'Custom', host: '', port: 993, mailbox: 'INBOX' }
];

// --- State ---
const clients = ref([]);
const loading = ref(false);
const searchQuery = ref('');
const submitting = ref(false);

// Modals
const showCreateModal = ref(false);
const showEditModal = ref(false);
const showDeleteModal = ref(false);

// Errors
const createError = ref('');
const editError = ref('');
const deleteError = ref('');

// Forms
const defaultCreateForm = () => ({
  username: '',
  password: '',
  name: '',
  email: '',
  imap_host: 'imap.gmail.com',
  imap_port: 993,
  app_password: '',
  mailbox: 'INBOX'
});

const createForm = ref(defaultCreateForm());

const editForm = ref({
  client_id: null,
  name: '',
  email: '',
  username: '',
  imap_host: '',
  imap_port: 993,
  mailbox: 'INBOX',
  is_active: 1,
  password: '',
  app_password: ''
});

const targetClient = ref(null);

// --- Computed ---
const activeClientsCount = computed(() => {
  return clients.value.filter(c => c.is_active !== 0).length;
});

const filteredClients = computed(() => {
  if (!searchQuery.value.trim()) return clients.value;
  const q = searchQuery.value.toLowerCase().trim();
  return clients.value.filter(c =>
    (c.name && c.name.toLowerCase().includes(q)) ||
    (c.username && c.username.toLowerCase().includes(q)) ||
    (c.email && c.email.toLowerCase().includes(q)) ||
    (c.imap_host && c.imap_host.toLowerCase().includes(q))
  );
});

// --- Methods ---
const fetchClients = async () => {
  loading.value = true;
  try {
    const data = await api.getClients();
    clients.value = data;
  } catch (err) {
    const msg = err.response?.data?.detail || 'Failed to fetch clients list.';
    emit('notify', { type: 'error', message: msg });
  } finally {
    loading.value = false;
  }
};

const applyProvider = (provider) => {
  if (provider.host) {
    createForm.value.imap_host = provider.host;
    createForm.value.imap_port = provider.port;
    createForm.value.mailbox = provider.mailbox;
  }
};

// Create Client
const openCreateModal = () => {
  createForm.value = defaultCreateForm();
  createError.value = '';
  showCreateModal.value = true;
};

const closeCreateModal = () => {
  showCreateModal.value = false;
};

const handleCreate = async () => {
  submitting.value = true;
  createError.value = '';
  try {
    const res = await api.createClient(createForm.value);
    emit('notify', {
      type: 'success',
      message: `Client '${res.username}' registered successfully!`
    });
    closeCreateModal();
    fetchClients();
  } catch (err) {
    createError.value = err.response?.data?.detail || 'Failed to register client.';
  } finally {
    submitting.value = false;
  }
};

// Edit Client
const openEditModal = (client) => {
  editForm.value = {
    client_id: client.client_id,
    name: client.name || '',
    email: client.email || '',
    username: client.username || '',
    imap_host: client.imap_host || '',
    imap_port: client.imap_port || 993,
    mailbox: client.mailbox || 'INBOX',
    is_active: client.is_active !== undefined ? client.is_active : 1,
    password: '',
    app_password: ''
  };
  editError.value = '';
  showEditModal.value = true;
};

const closeEditModal = () => {
  showEditModal.value = false;
};

const handleUpdate = async () => {
  submitting.value = true;
  editError.value = '';

  const payload = {
    name: editForm.value.name,
    email: editForm.value.email,
    username: editForm.value.username,
    imap_host: editForm.value.imap_host,
    imap_port: editForm.value.imap_port,
    mailbox: editForm.value.mailbox,
    is_active: editForm.value.is_active
  };

  if (editForm.value.password && editForm.value.password.trim()) {
    payload.password = editForm.value.password;
  }
  if (editForm.value.app_password && editForm.value.app_password.trim()) {
    payload.app_password = editForm.value.app_password;
  }

  try {
    await api.updateClient(editForm.value.client_id, payload);
    emit('notify', {
      type: 'success',
      message: `Client '${editForm.value.name}' updated successfully!`
    });
    closeEditModal();
    fetchClients();
  } catch (err) {
    editError.value = err.response?.data?.detail || 'Failed to update client.';
  } finally {
    submitting.value = false;
  }
};

// Delete Client
const openDeleteModal = (client) => {
  targetClient.value = client;
  deleteError.value = '';
  showDeleteModal.value = true;
};

const closeDeleteModal = () => {
  showDeleteModal.value = false;
  targetClient.value = null;
};

const handleDelete = async () => {
  if (!targetClient.value) return;
  submitting.value = true;
  deleteError.value = '';

  try {
    await api.deleteClient(targetClient.value.client_id);
    emit('notify', {
      type: 'success',
      message: `Client '${targetClient.value.name}' deleted successfully.`
    });
    closeDeleteModal();
    fetchClients();
  } catch (err) {
    deleteError.value = err.response?.data?.detail || 'Failed to delete client.';
  } finally {
    submitting.value = false;
  }
};

onMounted(() => {
  fetchClients();
});
</script>

<style scoped>
.admin-dashboard {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 1100px;
  margin: 0 auto;
  width: 100%;
}

.dashboard-header {
  padding: 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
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

.header-stats {
  display: flex;
  align-items: center;
  gap: 20px;
}

.stat-box {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.stat-value {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--text-main);
}

.text-emerald {
  color: var(--emerald);
}

.stat-label {
  font-size: 0.75rem;
  color: var(--text-muted);
}

/* Directory Card & Toolbar */
.directory-card {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.directory-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.icon-accent {
  color: var(--primary);
}

.toolbar-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.search-box {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 12px;
  color: var(--text-muted);
}

.search-input {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  color: var(--text-main);
  padding: 8px 36px 8px 36px;
  border-radius: var(--radius-md);
  font-size: 0.88rem;
  width: 260px;
  transition: all 0.2s ease;
}

.search-input:focus {
  outline: none;
  border-color: var(--primary);
  background: rgba(255, 255, 255, 0.08);
}

.clear-search {
  position: absolute;
  right: 10px;
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
}

.btn-icon {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  color: var(--text-main);
  padding: 8px;
  border-radius: var(--radius-md);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-icon:hover {
  background: rgba(255, 255, 255, 0.1);
}

/* Loading & Empty States */
.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  text-align: center;
  gap: 12px;
  color: var(--text-muted);
}

.empty-icon {
  opacity: 0.4;
}

/* Table Styling */
.table-responsive {
  overflow-x: auto;
}

.client-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  font-size: 0.88rem;
}

.client-table th {
  padding: 12px 16px;
  color: var(--text-muted);
  font-weight: 600;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid var(--border-color);
}

.client-table td {
  padding: 14px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  vertical-align: middle;
}

.table-row:hover {
  background: rgba(255, 255, 255, 0.03);
}

.cell-name {
  display: flex;
  align-items: center;
  gap: 12px;
}

.client-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--primary), #818cf8);
  color: #fff;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
  flex-shrink: 0;
}

.code-badge {
  background: rgba(255, 255, 255, 0.08);
  padding: 3px 8px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 0.8rem;
  color: #e2e8f0;
}

.code-badge.secondary {
  background: rgba(99, 102, 241, 0.15);
  color: #a5b4fc;
}

.imap-info {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
  display: inline-block;
  margin-right: 4px;
}

.badge-success {
  background: rgba(16, 185, 129, 0.15);
  color: var(--emerald);
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.badge-danger {
  background: rgba(244, 63, 94, 0.15);
  color: var(--rose);
  border: 1px solid rgba(244, 63, 94, 0.3);
}

.badge-info {
  background: rgba(99, 102, 241, 0.15);
  color: var(--primary);
  border: 1px solid rgba(99, 102, 241, 0.3);
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 9999px;
}

.badge-warning {
  background: rgba(245, 158, 11, 0.15);
  color: #fbbf24;
  border: 1px solid rgba(245, 158, 11, 0.3);
}

.action-buttons {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}

.btn-action {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
  color: var(--text-muted);
  width: 32px;
  height: 32px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-action.edit:hover {
  background: rgba(99, 102, 241, 0.2);
  border-color: var(--primary);
  color: #fff;
}

.btn-action.delete:hover {
  background: rgba(244, 63, 94, 0.2);
  border-color: var(--rose);
  color: var(--rose);
}

/* Modals */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.65);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 16px;
}

.modal-card {
  width: 100%;
  max-width: 650px;
  padding: 28px;
  border-radius: var(--radius-lg);
  max-height: 90vh;
  overflow-y: auto;
}

.danger-modal {
  max-width: 500px;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border-color);
}

.modal-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-close {
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  display: flex;
  align-items: center;
}

.btn-close:hover {
  color: var(--text-main);
}

/* Presets & Form Rows */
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
  margin-bottom: 14px;
}

.half {
  flex: 1;
}

.full {
  width: 100%;
}

.modal-body {
  margin-bottom: 20px;
  font-size: 0.95rem;
  color: var(--text-main);
}

.warning-box {
  margin-top: 14px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  background: rgba(244, 63, 94, 0.12);
  border: 1px solid rgba(244, 63, 94, 0.3);
  border-radius: var(--radius-md);
  font-size: 0.85rem;
  color: #fecdd3;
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

.alert-error {
  background: rgba(244, 63, 94, 0.12);
  border: 1px solid rgba(244, 63, 94, 0.3);
  color: var(--rose);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 20px;
  padding-top: 14px;
  border-top: 1px solid var(--border-color);
}

.btn-danger {
  background: var(--rose);
  color: #fff;
  border: none;
  padding: 8px 16px;
  border-radius: var(--radius-md);
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-danger:hover {
  background: #e11d48;
}

.text-rose {
  color: var(--rose);
}
</style>
