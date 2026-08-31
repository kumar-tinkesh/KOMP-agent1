<template>
  <nav class="navbar glass-card">
    <div class="nav-container">
      <div class="brand">
        <div class="logo-icon">
          <Mail :size="22" class="brand-icon" />
        </div>
        <div class="brand-text">
          <span class="brand-name">1stAgent</span>
          <span class="brand-sub">Multi-Tenant Email Manager</span>
        </div>
      </div>

      <div class="nav-center">
        <!-- API Connection Status Badge -->
        <div class="status-indicator" :class="apiOnline ? 'online' : 'offline'">
          <span class="pulse-dot"></span>
          <span class="status-text">
            API: {{ apiOnline ? 'Connected' : 'Offline' }}
          </span>
        </div>
      </div>

      <div class="nav-right">
        <template v-if="user">
          <div class="user-pill">
            <User :size="16" />
            <span class="user-name">{{ user.username }}</span>
            <span :class="['badge', user.role === 'admin' ? 'badge-primary' : 'badge-cyan']">
              {{ user.role === 'admin' ? 'Super Admin' : 'Client' }}
            </span>
          </div>

          <button class="btn btn-secondary btn-sm" @click="$emit('logout')">
            <LogOut :size="16" />
            <span>Logout</span>
          </button>
        </template>

        <template v-else>
          <button class="btn btn-primary" @click="$emit('open-login')">
            <LogIn :size="16" />
            <span>Sign In</span>
          </button>
        </template>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Mail, User, LogIn, LogOut } from 'lucide-vue-next';
import api from '../api';

defineProps({
  user: {
    type: Object,
    default: null
  }
});

defineEmits(['open-login', 'logout']);

const apiOnline = ref(false);

const checkHealth = async () => {
  try {
    const data = await api.getHealth();
    apiOnline.value = (data && data.status === 'online');
  } catch (err) {
    apiOnline.value = false;
  }
};

onMounted(() => {
  checkHealth();
  setInterval(checkHealth, 15000);
});
</script>

<style scoped>
.navbar {
  margin: 16px 24px 0 24px;
  padding: 12px 24px;
  border-radius: var(--radius-lg);
  position: sticky;
  top: 16px;
  z-index: 100;
}

.nav-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: var(--shadow-glow);
}

.brand-text {
  display: flex;
  flex-direction: column;
}

.brand-name {
  font-size: 1.15rem;
  font-weight: 700;
  letter-spacing: -0.5px;
  background: linear-gradient(135deg, #fff 40%, var(--text-muted));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.brand-sub {
  font-size: 0.72rem;
  color: var(--text-muted);
  letter-spacing: 0.2px;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  background: rgba(15, 23, 42, 0.7);
  border-radius: 9999px;
  border: 1px solid var(--border-color);
  font-size: 0.8rem;
  font-weight: 500;
}

.pulse-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.online .pulse-dot {
  background-color: var(--emerald);
  box-shadow: 0 0 10px var(--emerald);
}

.offline .pulse-dot {
  background-color: var(--rose);
  box-shadow: 0 0 10px var(--rose);
}

.status-text {
  color: var(--text-muted);
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 14px;
}

.user-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  font-size: 0.88rem;
}

.user-name {
  font-weight: 600;
  color: var(--text-main);
}

.btn-sm {
  padding: 8px 12px;
  font-size: 0.84rem;
}
</style>
