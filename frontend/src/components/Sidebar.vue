<template>
  <div class="sidebar-wrapper">
    <ul class="nav">
      <li
        v-if="
          user &&
          (user.role === 'HCM' ||
            user.role === 'AM' ||
            user.role === 'Director')
        "
      >
        <router-link to="/dashboard" active-class="active">
          <i class="nc-icon nc-chart-bar-32"></i>
          <p>Dashboard</p>
        </router-link>
      </li>
      <li
        v-if="
          user &&
          (user.role === 'HCM' ||
            user.role === 'AM' ||
            user.role === 'Director')
        "
      >
        <router-link to="/requests" active-class="active">
          <i class="nc-icon nc-bullet-list-67"></i>
          <p>Requests</p>
        </router-link>
      </li>
      <li
        v-if="
          user &&
          (user.role === 'HCM' ||
            user.role === 'AM' ||
            user.role === 'Director')
        "
      >
        <router-link to="/candidates" active-class="active">
          <i class="nc-icon nc-single-copy-04"></i>
          <p>Candidates</p>
        </router-link>
      </li>
      <li v-if="user && user.role === 'HCM'">
        <router-link to="/aptitude-tests" active-class="active">
          <i class="nc-icon nc-paper"></i>
          <p>Aptitude Tests</p>
        </router-link>
      </li>
      <li v-if="user && user.role === 'AM'">
        <router-link to="/technical-tests" active-class="active">
          <i class="nc-icon nc-badge"></i>
          <p>Technical Tests</p>
        </router-link>
      </li>
      <li v-if="user && user.role === 'Director'">
        <router-link to="/professional-tests" active-class="active">
          <i class="nc-icon nc-trophy"></i>
          <p>Professional Tests</p>
        </router-link>
      </li>
      <li v-if="user && user.role === 'Director'">
        <router-link to="/feedbacks" active-class="active">
          <i class="nc-icon nc-check-2"></i>
          <p>Feedbacks</p>
        </router-link>
      </li>
      <li v-if="user && user.role === 'HCM'">
        <router-link to="/users" active-class="active">
          <i class="nc-icon nc-circle-10"></i>
          <p>Manage Users</p>
        </router-link>
      </li>
      <li v-if="user && user.role === 'HCM'">
        <router-link to="/audit-logs" active-class="active">
          <i class="nc-icon nc-tile-56"></i>
          <p>Audit Logs</p>
        </router-link>
      </li>
      <li v-if="user">
        <router-link to="/profile" active-class="active">
          <i class="nc-icon nc-single-02"></i>
          <p>Profil</p>
        </router-link>
      </li>
    </ul>

    <!-- Popup login -->
    <div v-if="showLoginPopup" class="popup-overlay">
      <div class="popup-box">
        <p style="font-size: 1.3rem">Login untuk mengakses {{ targetPage }}</p>
        <div class="popup-actions">
          <button class="btn btn-success" @click="goToLogin">Login</button>
          <button class="btn btn-secondary" @click="showLoginPopup = false">
            Batal
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "SidebarPage",
  data() {
    return {
      showLoginPopup: false,
      targetPage: "",
      user: null,
    };
  },
  created() {
    const storedUser = localStorage.getItem("user");
    this.user = storedUser ? JSON.parse(storedUser) : null;
  },
  methods: {
    isLoggedIn() {
      return !!localStorage.getItem("user");
    },
    handleProtectedNav(page) {
      if (this.isLoggedIn()) {
        this.$router.push("/" + page);
      } else {
        this.targetPage = page;
        this.showLoginPopup = true;
      }
    },
    goToLogin() {
      this.showLoginPopup = false;
      this.$router.push("/login");
    },
  },
};
</script>

<style scoped>
.sidebar-wrapper {
  padding: 20px;
  background: #b8d6f4;
  min-height: 100vh;
  border-right: 1px solid #e9ecef;
}

:deep(.sidebar[data-color="white"] .sidebar-wrapper .nav li a),
:deep(.sidebar[data-color="white"] .sidebar-wrapper .nav li a i),
:deep(.sidebar[data-color="white"] .sidebar-wrapper .nav li a p) {
  color: #000000 !important;
  opacity: 1 !important;
}

:deep(.sidebar[data-color="white"] .sidebar-wrapper .nav li a.active),
:deep(.sidebar[data-color="white"] .sidebar-wrapper .nav li a.active i),
:deep(.sidebar[data-color="white"] .sidebar-wrapper .nav li a.active p) {
  color: #ffffff !important;
}

.nav {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav li {
  margin-bottom: 8px;
}

.nav li a {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 18px;
  color: #1e1212;
  text-decoration: none;
  border-radius: 12px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 500;
  font-size: 15px;
  border-left: 4px solid transparent;
  position: relative;
}

.nav li a i {
  font-size: 18px;
  transition: all 0.3s ease;
  color: #000000;
}

.nav li a p {
  margin: 0;
  transition: all 0.3s ease;
}

.nav li a:hover {
  background-color: rgba(0, 0, 0, 0.08);
  color: #000000;
  border-left-color: rgba(0, 0, 0, 0.3);
  transform: translateX(4px);
}

.nav li a:hover i {
  color: #000000;
}

.nav li a.active {
  background: rgba(0, 0, 0, 0.12);
  color: #ffffff;
  font-weight: 600;
  border-left-color: #ffffff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.18);
}

.nav li a.active i,
.nav li a.active p {
  color: #ffffff;
}

.popup-box {
  background: white;
  padding: 30px 40px;
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  max-width: 400px;
  animation: slideUp 0.3s ease;
  border-top: 4px solid #4fa3dc;
}

.popup-box p {
  color: #333;
  margin-bottom: 25px;
}

.popup-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.popup-actions button {
  padding: 10px 25px;
  border: none;
  border-radius: 10px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.popup-actions .btn-success {
  background: linear-gradient(45deg, #4fa3dc, #2a5298);
  color: white;
}

.popup-actions .btn-success:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(79, 163, 220, 0.4);
}

.popup-actions .btn-secondary {
  background: #e9ecef;
  color: #0a0b0c;
}

.popup-actions .btn-secondary:hover {
  background: #dee2e6;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
