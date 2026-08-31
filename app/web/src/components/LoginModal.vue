<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content glass-card login-card">
      <div class="modal-header">
        <div class="header-title">
          <ShieldCheck :size="24" class="header-icon" />
          <div>
            <h3>Sign In to 1stAgent</h3>
            <p class="header-sub">Super Admin or Client authentication portal</p>
          </div>
        </div>
        <button class="icon-btn" @click="$emit('close')">
          <X :size="20" />
        </button>
      </div>

      <div class="modal-body">
        <!-- Quick Demo Presets -->
        <div class="quick-login-section">
          <span class="quick-label">Quick Demo Logins:</span>
          <div class="preset-buttons">
            <button class="btn btn-secondary btn-xs" @click="fillAdmin">
              <Shield :size="14" /> Super Admin
            </button>
          </div>
        </div>

        <form @submit.prevent="handleLogin">
          <div class="form-group">
            <label class="form-label" for="login-username">Username</label>
            <div class="input-wrapper">
              <User :size="18" class="input-icon" />
              <input
                id="login-username"
                v-model="form.username"
                type="text"
                class="form-control padded-input"
                placeholder="Enter username (e.g. admin or client)"
                required
              />
            </div>
          </div>

          <div class="form-group">
            <label class="form-label" for="login-password">Password</label>
            <div class="input-wrapper">
              <Lock :size="18" class="input-icon" />
              <input
                id="login-password"
                v-model="form.password"
                :type="showPassword ? 'text' : 'password'"
                class="form-control padded-input"
                placeholder="Enter password"
                required
              />
              <button
                type="button"
                class="eye-btn"
                @click="showPassword = !showPassword"
              >
                <Eye v-if="!showPassword" :size="18" />
                <EyeOff v-else :size="18" />
              </button>
            </div>
          </div>

          <div v-if="errorMessage" class="error-box">
            <AlertCircle :size="16" />
            <span>{{ errorMessage }}</span>
          </div>

          <button
            type="submit"
            class="btn btn-primary btn-full"
            :disabled="loading"
          >
            <Loader2 v-if="loading" :size="18" class="spin" />
            <LogIn v-else :size="18" />
            <span>{{ loading ? 'Authenticating...' : 'Sign In' }}</span>
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { ShieldCheck, Shield, X, User, Lock, Eye, EyeOff, LogIn, Loader2, AlertCircle } from 'lucide-vue-next';
import api from '../api';

const emit = defineEmits(['close', 'login-success']);

const form = ref({
  username: '',
  password: ''
});

const showPassword = ref(false);
const loading = ref(false);
const errorMessage = ref('');

const fillAdmin = () => {
  form.value.username = 'admin';
  form.value.password = 'admin';
  errorMessage.value = '';
};

const handleLogin = async () => {
  loading.value = true;
  errorMessage.value = '';

  try {
    const res = await api.login(form.value.username, form.value.password);
    emit('login-success', {
      token: res.access_token,
      user: res.user
    });
  } catch (err) {
    if (err.response && err.response.data && err.response.data.detail) {
      errorMessage.value = err.response.data.detail;
    } else {
      errorMessage.value = 'Failed to authenticate. Please check your credentials or API connection.';
    }
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.login-card {
  max-width: 440px;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-icon {
  color: var(--primary);
}

.header-sub {
  font-size: 0.8rem;
  color: var(--text-muted);
}

.icon-btn {
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  border-radius: var(--radius-sm);
}

.icon-btn:hover {
  color: var(--text-main);
  background: rgba(255, 255, 255, 0.1);
}

.quick-login-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  background: rgba(99, 102, 241, 0.08);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: var(--radius-md);
  margin-bottom: 20px;
}

.quick-label {
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--text-muted);
}

.preset-buttons {
  display: flex;
  gap: 8px;
}

.btn-xs {
  padding: 4px 10px;
  font-size: 0.76rem;
  border-radius: var(--radius-sm);
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 12px;
  color: var(--text-muted);
  pointer-events: none;
}

.padded-input {
  padding-left: 40px;
  padding-right: 40px;
}

.eye-btn {
  position: absolute;
  right: 12px;
  background: transparent;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
}

.eye-btn:hover {
  color: var(--text-main);
}

.error-box {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  background: rgba(244, 63, 94, 0.12);
  border: 1px solid rgba(244, 63, 94, 0.3);
  border-radius: var(--radius-md);
  color: var(--rose);
  font-size: 0.85rem;
  margin-bottom: 16px;
}

.btn-full {
  width: 100%;
  padding: 12px;
  margin-top: 8px;
}
</style>
