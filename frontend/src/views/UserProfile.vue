<template>
  <div class="profile-wrapper">
    <div class="profile-container">
      <!-- Header -->
      <div class="profile-header">
        <h1 class="profile-title">Profil Saya</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Profile Card -->
      <div class="profile-card">
        <div class="profile-main">
          <div class="profile-avatar">
            {{ user?.username?.charAt(0).toUpperCase() }}
          </div>
          <div class="profile-info">
            <h2 class="profile-name">{{ user?.username }}</h2>
            <p class="profile-role">{{ user?.role }}</p>
          </div>
        </div>

        <div class="profile-details">
          <div class="detail-item">
            <p class="label">Email</p>
            <p class="value">{{ user?.email }}</p>
          </div>
          <div class="divider"></div>

          <div class="detail-item">
            <p class="label">Telepon</p>
            <p class="value">{{ user?.telp || "-" }}</p>
          </div>
          <div class="divider"></div>

          <div class="detail-item">
            <p class="label">Dibuat pada</p>
            <p class="value">{{ formatDate(user?.created_at) }}</p>
          </div>
        </div>

        <div class="profile-actions">
          <router-link to="/profile/edit" class="btn-action btn-edit">
            Edit Profil
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "UserProfile",
  data() {
    return { user: null };
  },
  mounted() {
    this.getProfile();
  },
  methods: {
    async getProfile() {
      try {
        const token = JSON.parse(localStorage.getItem("user"))?.token;
        const res = await fetch("http://localhost:5000/profile", {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok) throw new Error("Gagal mengambil profil");
        this.user = await res.json();
      } catch (err) {
        console.error("Gagal memuat profil:", err);
      }
    },
    formatDate(dateString) {
      if (!dateString) return "-";
      const date = new Date(dateString);
      return date.toLocaleDateString("id-ID", {
        day: "2-digit",
        month: "long",
        year: "numeric",
      });
    },
  },
};
</script>

<style scoped>
.profile-wrapper {
  background: linear-gradient(180deg, #e9f4fb, #fdfcff);
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 90px 0;
  font-family: "Poppins", sans-serif;
}

.profile-container {
  width: 92%;
  max-width: 820px;
}

.profile-header {
  text-align: left;
  margin-bottom: 30px;
}

.profile-title {
  font-size: 32px;
  font-weight: 700;
  color: #14375f;
  margin-bottom: 8px;
}

.title-underline {
  width: 90px;
  height: 5px;
  background: linear-gradient(120deg, #1f7fca, #18b3c7);
  border-radius: 999px;
}

.profile-card {
  background: rgba(255, 255, 255, 0.9);
  border-radius: 24px;
  padding: 36px 32px;
  box-shadow: 0 28px 60px rgba(20, 46, 83, 0.12);
  border: 1px solid rgba(31, 127, 202, 0.14);
  text-align: center;
}

.profile-main {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 24px;
}

.profile-avatar {
  width: 110px;
  height: 110px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1f7fca, #18b3c7);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 42px;
  font-weight: 700;
  box-shadow: 0 18px 40px rgba(31, 127, 202, 0.23);
  margin-bottom: 14px;
}

.profile-info h2 {
  font-size: 24px;
  font-weight: 700;
  color: #162f52;
  margin-bottom: 6px;
}

.profile-role {
  color: #4e6a8b;
  font-size: 14px;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.profile-details {
  margin-top: 10px;
  text-align: left;
  display: grid;
  gap: 16px;
}

.detail-item {
  display: flex;
  flex-direction: column;
}

.label {
  font-size: 13px;
  color: #5c6b88;
  line-height: 1.4;
  margin-bottom: 6px;
}

.value {
  font-weight: 600;
  color: #1f3248;
  font-size: 15px;
}

.divider {
  height: 1px;
  background: rgba(31, 127, 202, 0.14);
  margin: 4px 0 6px;
}

.profile-actions {
  display: flex;
  justify-content: center;
  margin-top: 26px;
}

.btn-action {
  padding: 13px 38px;
  border-radius: 16px;
  font-weight: 700;
  color: #ffffff;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  text-decoration: none;
}

.btn-edit {
  background: linear-gradient(135deg, #1f7fca, #16c3d4);
  box-shadow: 0 14px 28px rgba(27, 197, 194, 0.24);
}

.btn-edit:hover {
  transform: translateY(-1px);
  box-shadow: 0 18px 32px rgba(27, 197, 194, 0.28);
}
</style>
