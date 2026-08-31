<template>
  <div id="app">
    <!-- Navbar Header -->
    <Navbar
      :user="currentUser"
      @open-login="showLoginModal = true"
      @logout="handleLogout"
    />

    <!-- Main Container Body -->
    <main class="main-content">
      <!-- Super Admin View -->
      <template v-if="currentUser && currentUser.role === 'admin'">
        <AdminDashboard @notify="addToast" />
      </template>

      <!-- Client View -->
      <template v-else-if="currentUser && currentUser.role === 'client'">
        <ClientDashboard
          @notify="addToast"
          @open-attachments-view="openAttachmentsView"
          @open-attachments-analyze="openAttachmentsAnalyze"
        />
      </template>

      <!-- Unauthenticated Landing Hero View -->
      <template v-else>
        <div class="landing-hero glass-card">
          <div class="hero-badge">
            <Sparkles :size="16" />
            <span>FastAPI + Vue 3 Multi-Tenant Workspace</span>
          </div>

          <h1 class="hero-title">
            Streamlined Multi-Tenant IMAP Email & AI Document Automation
          </h1>

          <p class="hero-subtitle">
            Manage multi-tenant email configurations, inspect in-memory attachment text content without writing to disk, and extract structured invoice & timesheet data using Gemini AI.
          </p>

          <div class="hero-actions">
            <button class="btn btn-primary btn-lg" @click="showLoginModal = true">
              <LogIn :size="20" />
              <span>Sign In to Portal</span>
            </button>
          </div>

          <!-- Feature Cards Showcase -->
          <div class="features-grid">
            <div class="feature-card">
              <div class="f-icon f-primary">
                <ShieldCheck :size="22" />
              </div>
              <h4>Super Admin Provisioning</h4>
              <p>Configure client accounts with encrypted IMAP app passwords and multi-tenant isolation.</p>
            </div>

            <div class="feature-card">
              <div class="f-icon f-cyan">
                <FileSearch :size="22" />
              </div>
              <h4>In-Memory Extraction</h4>
              <p>Extract text from TXT, DOCX, XLSX, and ZIP attachments completely in RAM without disk footprint.</p>
            </div>

            <div class="feature-card">
              <div class="f-icon f-secondary">
                <Bot :size="22" />
              </div>
              <h4>Gemini AI Structuring</h4>
              <p>Automate parsing of invoices, contractors, timesheet hours, rates, and total amounts due.</p>
            </div>
          </div>
        </div>
      </template>
    </main>

    <!-- Footer -->
    <footer class="app-footer">
      <span>1stAgent Multi-Tenant IMAP Email Manager &copy; 2026. Built with FastAPI & Vue 3.</span>
    </footer>

    <!-- Modals -->
    <LoginModal
      v-if="showLoginModal"
      @close="showLoginModal = false"
      @login-success="handleLoginSuccess"
    />

    <AttachmentViewerModal
      v-if="activeMsgIdForView"
      :msg-id="activeMsgIdForView"
      @close="activeMsgIdForView = null"
      @notify="addToast"
    />

    <AttachmentAnalyzerModal
      v-if="activeMsgIdForAnalyze"
      :msg-id="activeMsgIdForAnalyze"
      @close="activeMsgIdForAnalyze = null"
      @notify="addToast"
    />

    <!-- Toast Notifications -->
    <div class="toast-container">
      <div
        v-for="t in toasts"
        :key="t.id"
        :class="['toast', `toast-${t.type}`]"
      >
        <CheckCircle2 v-if="t.type === 'success'" :size="18" />
        <AlertCircle v-else :size="18" />
        <span>{{ t.message }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import {
  Sparkles, LogIn, ShieldCheck, FileSearch, Bot,
  CheckCircle2, AlertCircle
} from 'lucide-vue-next';

import Navbar from './components/Navbar.vue';
import LoginModal from './components/LoginModal.vue';
import AdminDashboard from './components/AdminDashboard.vue';
import ClientDashboard from './components/ClientDashboard.vue';
import AttachmentViewerModal from './components/AttachmentViewerModal.vue';
import AttachmentAnalyzerModal from './components/AttachmentAnalyzerModal.vue';

const currentUser = ref(null);
const showLoginModal = ref(false);
const activeMsgIdForView = ref(null);
const activeMsgIdForAnalyze = ref(null);
const toasts = ref([]);

let toastIdCounter = 0;
const addToast = ({ type = 'info', message }) => {
  const id = ++toastIdCounter;
  toasts.value.push({ id, type, message });
  setTimeout(() => {
    toasts.value = toasts.value.filter(t => t.id !== id);
  }, 4000);
};

const handleLoginSuccess = ({ token, user }) => {
  localStorage.setItem('token', token);
  localStorage.setItem('user', JSON.stringify(user));
  currentUser.value = user;
  showLoginModal.value = false;
  addToast({
    type: 'success',
    message: `Welcome back, ${user.username}! Signed in as ${user.role === 'admin' ? 'Super Admin' : 'Client'}.`
  });
};

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  currentUser.value = null;
  addToast({
    type: 'info',
    message: 'You have been signed out.'
  });
};

const openAttachmentsView = (msgId) => {
  activeMsgIdForView.value = msgId;
};

const openAttachmentsAnalyze = (msgId) => {
  activeMsgIdForAnalyze.value = msgId;
};

const handleUnauthorized = () => {
  currentUser.value = null;
  showLoginModal.value = true;
  addToast({ type: 'warning', message: 'Session expired or invalid. Please sign in again.' });
};

onMounted(() => {
  window.addEventListener('auth-unauthorized', handleUnauthorized);
  const storedUser = localStorage.getItem('user');
  const storedToken = localStorage.getItem('token');
  if (storedUser && storedToken) {
    try {
      currentUser.value = JSON.parse(storedUser);
    } catch (e) {
      localStorage.removeItem('user');
      localStorage.removeItem('token');
    }
  }
});

onUnmounted(() => {
  window.removeEventListener('auth-unauthorized', handleUnauthorized);
});
</script>

<style scoped>
.main-content {
  flex: 1;
  padding: 28px 24px;
}

.landing-hero {
  max-width: 1000px;
  margin: 40px auto;
  padding: 48px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 16px;
  background: rgba(99, 102, 241, 0.12);
  border: 1px solid rgba(99, 102, 241, 0.3);
  border-radius: 9999px;
  font-size: 0.82rem;
  font-weight: 600;
  color: #a5b4fc;
  margin-bottom: 24px;
}

.hero-title {
  font-size: 2.5rem;
  font-weight: 800;
  line-height: 1.25;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #fff 30%, var(--text-muted));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  max-width: 800px;
}

.hero-subtitle {
  font-size: 1.05rem;
  color: var(--text-muted);
  max-width: 700px;
  line-height: 1.6;
  margin-bottom: 32px;
}

.hero-actions {
  margin-bottom: 48px;
}

.btn-lg {
  padding: 14px 28px;
  font-size: 1.05rem;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  width: 100%;
  text-align: left;
}

.feature-card {
  background: rgba(15, 23, 42, 0.5);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 24px;
}

.f-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
}

.f-primary {
  background: rgba(99, 102, 241, 0.15);
  color: var(--primary);
}

.f-cyan {
  background: rgba(6, 182, 212, 0.15);
  color: var(--cyan);
}

.f-secondary {
  background: rgba(236, 72, 153, 0.15);
  color: var(--secondary);
}

.feature-card h4 {
  font-size: 1.05rem;
  font-weight: 700;
  margin-bottom: 8px;
}

.feature-card p {
  font-size: 0.86rem;
  color: var(--text-muted);
  line-height: 1.5;
}

.app-footer {
  padding: 20px;
  text-align: center;
  font-size: 0.8rem;
  color: var(--text-dim);
  border-top: 1px solid var(--border-color);
}
</style>
