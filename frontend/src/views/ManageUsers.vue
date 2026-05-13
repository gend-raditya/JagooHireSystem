<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="dashboard-title">Manajemen User</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Search Bar -->
      <div class="search-bar">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Cari user..."
          class="search-input"
        />
        <button v-if="userRole === 'HCM'" class="btn-add" @click="goToAddUser">
          Tambah User
        </button>
      </div>

      <!-- Table User -->
      <table class="request-table users-table">
        <thead>
          <tr>
            <th>No</th>
            <th>ID</th>
            <th>Username</th>
            <th>Role</th>
            <th>Email</th>
            <th>Telepon</th>
            <th>Dibuat</th>
            <th v-if="userRole === 'HCM'">Aksi</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(user, index) in paginatedUsers" :key="user.id">
            <td>{{ (currentPage - 1) * perPage + index + 1 }}</td>
            <td>{{ user.id }}</td>
            <td>{{ user.username }}</td>
            <td>{{ user.role }}</td>
            <td>{{ user.email }}</td>
            <td>{{ user.telp }}</td>
            <td>{{ formatDate(user.created_at) }}</td>
            <td v-if="userRole === 'HCM'" class="actions-cell">
              <button class="btn-edit" @click="goToEditUser(user.id)">
                Edit
              </button>
              <button class="btn-delete" @click="deleteUser(user.id)">
                Hapus
              </button>
            </td>
          </tr>
          <tr v-if="filteredUsers.length === 0">
            <td :colspan="userRole === 'HCM' ? 8 : 7" class="text-center">
              Tidak ada kandidat.
            </td>
          </tr>
        </tbody>
      </table>

      <!-- Pagination -->
      <div class="pagination" v-if="totalPages > 1">
        <button :disabled="currentPage === 1" @click="currentPage--">
          Prev
        </button>
        <span>Halaman {{ currentPage }} dari {{ totalPages }}</span>
        <button :disabled="currentPage === totalPages" @click="currentPage++">
          Next
        </button>
      </div>

      <!-- Alert & Confirm -->
      <div v-if="showAlert" class="alert-overlay">
        <div class="alert-box">
          <p>{{ alertMessage }}</p>
          <button @click="closeAlert">OK</button>
        </div>
      </div>
      <div v-if="showConfirm" class="alert-overlay">
        <div class="alert-box">
          <p>{{ confirmMessage }}</p>
          <div class="alert-actions">
            <button @click="confirmYes">Ya</button>
            <button @click="confirmNo">Tidak</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "ManageUsers",
  data() {
    const user = JSON.parse(localStorage.getItem("user")) || {};
    return {
      users: [],
      searchQuery: "",
      token: user.token,
      userRole: user.role,
      perPage: 10,
      currentPage: 1,
      alertMessage: "",
      showAlert: false,
      confirmMessage: "",
      showConfirm: false,
      confirmCallback: null,
    };
  },
  computed: {
    filteredUsers() {
      const query = this.searchQuery.toLowerCase();
      return this.users.filter(
        (user) =>
          user.username?.toLowerCase().includes(query) ||
          user.role?.toLowerCase().includes(query) ||
          user.email?.toLowerCase().includes(query) ||
          user.telp?.includes(query) ||
          String(user.id).includes(query), // TAMBAHKAN PENCARIAN BERDASARKAN ID
      );
    },
    paginatedUsers() {
      const start = (this.currentPage - 1) * this.perPage;
      return this.filteredUsers.slice(start, start + this.perPage);
    },
    totalPages() {
      return Math.ceil(this.filteredUsers.length / this.perPage);
    },
  },
  watch: {
    searchQuery() {
      this.currentPage = 1;
    },
  },
  mounted() {
    this.getUsers();
  },
  methods: {
    async getUsers() {
      try {
        const res = await axios.get("http://localhost:5000/users", {
          headers: { Authorization: `Bearer ${this.token}` },
        });
        this.users = res.data;
      } catch (err) {
        this.showCustomAlert("Gagal memuat data user.");
      }
    },
    goToAddUser() {
      this.$router.push("/add-user");
    },
    goToEditUser(id) {
      this.$router.push({ name: "EditUsers", params: { id } });
    },
    deleteUser(id) {
      this.showCustomConfirm("Yakin ingin menghapus user ini?", async () => {
        try {
          await axios.delete(`http://localhost:5000/users/${id}`, {
            headers: { Authorization: `Bearer ${this.token}` },
          });
          this.showCustomAlert("User berhasil dihapus!");
          this.getUsers();
        } catch (err) {
          console.error(err);
          this.showCustomAlert("Gagal menghapus user.");
        }
      });
    },
    formatDate(dateStr) {
      if (!dateStr) return "-";
      const date = new Date(dateStr);
      return date.toLocaleDateString("id-ID", {
        day: "2-digit",
        month: "short",
        year: "numeric",
      });
    },
    showCustomAlert(message) {
      this.alertMessage = message;
      this.showAlert = true;
    },
    closeAlert() {
      this.showAlert = false;
    },
    showCustomConfirm(message, callback) {
      this.confirmMessage = message;
      this.confirmCallback = callback;
      this.showConfirm = true;
    },
    confirmYes() {
      if (this.confirmCallback) this.confirmCallback();
      this.showConfirm = false;
    },
    confirmNo() {
      this.showConfirm = false;
    },
  },
};
</script>

<style scoped>
.dashboard-wrapper {
  background: linear-gradient(180deg, #e8f4fb, #fdfcff);
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 100px 0 40px;
}

.dashboard-container {
  width: 92%;
  max-width: 1240px;
  color: #1f3148;
  font-family: "Poppins", sans-serif;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.dashboard-title {
  font-size: 32px;
  font-weight: 700;
  color: #14375f;
  margin: 0;
}

.title-underline {
  width: 88px;
  height: 5px;
  background: linear-gradient(120deg, #1f7fca, #18b3c7);
  border-radius: 999px;
  margin-bottom: 12px;
}

.search-bar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 18px 22px;
  background: #ffffff;
  border-radius: 18px;
  border: 1px solid rgba(31, 127, 202, 0.14);
  box-shadow: 0 18px 30px rgba(20, 46, 83, 0.06);
}

.search-input {
  width: 100%;
  max-width: 420px;
  padding: 14px 16px;
  border-radius: 14px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  background: #f8fbff;
  color: #1f3857;
  font-size: 14px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.search-input:focus {
  outline: none;
  border-color: #1f7fca;
  box-shadow: 0 0 0 4px rgba(31, 127, 202, 0.14);
}

.btn-add {
  background: linear-gradient(135deg, #1f7fca, #18b3c7);
  color: #ffffff;
  padding: 12px 18px;
  border-radius: 14px;
  font-weight: 600;
  cursor: pointer;
  border: none;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.btn-add:hover {
  transform: translateY(-1px);
  box-shadow: 0 14px 28px rgba(27, 197, 194, 0.2);
}

.request-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  min-width: 800px;
  background: #ffffff;
}

.request-table th,
.request-table td {
  padding: 16px 14px;
  text-align: center;
  border-bottom: 1px solid #edf3f9;
}

.request-table th {
  background: #f4fbff;
  color: #1f3d63;
  font-weight: 700;
  font-size: 13px;
  letter-spacing: 0.02em;
  position: sticky;
  top: 0;
  z-index: 1;
}

.request-table tbody tr {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.request-table tbody tr:nth-child(even) {
  background: #f7fbff;
}

.request-table tbody tr:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 18px rgba(20, 46, 83, 0.06);
}

.request-table td {
  color: #3b4d67;
  font-size: 14px;
}

.text-center {
  text-align: center;
}

.actions-cell {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

.btn-edit,
.btn-delete {
  padding: 10px 14px;
  border: none;
  border-radius: 14px;
  color: #ffffff;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-edit {
  background: linear-gradient(135deg, #1f7fca, #16c3d4);
}

.btn-delete {
  background: linear-gradient(135deg, #d6453d, #b33030);
}

.btn-edit:hover,
.btn-delete:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 22px rgba(20, 46, 83, 0.12);
}

.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
  gap: 12px;
  padding: 14px 18px;
  background: #eef7ff;
  border-radius: 18px;
  border: 1px solid rgba(31, 127, 202, 0.14);
}

.pagination button {
  padding: 10px 14px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  border-radius: 999px;
  background: #ffffff;
  color: #1f3d63;
  cursor: pointer;
  transition: transform 0.2s ease, background 0.2s ease;
}

.pagination button:hover:not(:disabled) {
  transform: translateY(-1px);
  background: #e8f4ff;
}

.pagination button:disabled {
  background: #f3f6fa;
  color: #9ba9c2;
  cursor: not-allowed;
}

.pagination span {
  color: #5d6f8c;
}

.alert-overlay {
  position: fixed;
  inset: 0;
  background: rgba(7, 23, 44, 0.35);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
}

.alert-box {
  background: #ffffff;
  padding: 24px;
  border-radius: 22px;
  width: min(340px, 100%);
  text-align: center;
  box-shadow: 0 22px 44px rgba(16, 37, 80, 0.14);
}

.alert-box p {
  margin: 0 0 18px;
  color: #4c5f7b;
}

.alert-box button {
  padding: 12px 18px;
  border: none;
  border-radius: 14px;
  background: linear-gradient(135deg, #1f7fca, #16c3d4);
  color: #ffffff;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.alert-box button:hover {
  transform: translateY(-1px);
}

.alert-actions {
  display: flex;
  justify-content: space-around;
  margin-top: 15px;
  gap: 10px;
}

.alert-actions button {
  min-width: 120px;
  padding: 10px 14px;
  border-radius: 14px;
  border: none;
  color: #ffffff;
  cursor: pointer;
}

.alert-actions button:first-child {
  background: linear-gradient(135deg, #1f7fca, #16c3d4);
}

.alert-actions button:last-child {
  background: #b0bed4;
}
</style>
