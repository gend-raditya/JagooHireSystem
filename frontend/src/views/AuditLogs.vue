<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="dashboard-title">Audit Logs</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Actions Bar -->
      <div class="actions-bar">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Cari audit logs..."
          class="search-input"
        />
      </div>

      <!-- Tabel Audit Logs -->
      <div class="table-scroll-wrapper">
        <table class="logs-table">
          <thead>
            <tr>
              <th>No</th>
              <th>Date/Time</th>
              <th>User</th>
              <th>Category</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(log, index) in paginatedLogs" :key="log.id">
              <td>{{ (currentPage - 1) * itemsPerPage + index + 1 }}</td>
              <td>{{ formatDateTime(log.timestamp) }}</td>
              <td>{{ log.username || "System" }}</td>
              <td>
                <span class="category-badge">{{ log.table_name }}</span>
              </td>
              <td class="action-cell">{{ log.action }}</td>
            </tr>
            <tr v-if="paginatedLogs.length === 0">
              <td colspan="5" class="text-center">
                Tidak ada data audit logs.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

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
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "AuditLogs",
  data() {
    const user = JSON.parse(localStorage.getItem("user")) || {};
    return {
      logs: [],
      searchQuery: "",
      token: user.token || "",
      userRole: user.role || "",

      currentPage: 1,
      itemsPerPage: 10,
    };
  },
  computed: {
    filteredLogs() {
      const q = this.searchQuery.toLowerCase();
      return this.logs.filter(
        (log) =>
          (log.username || "").toLowerCase().includes(q) ||
          (log.action || "").toLowerCase().includes(q) ||
          (log.table_name || "").toLowerCase().includes(q),
      );
    },
    paginatedLogs() {
      const start = (this.currentPage - 1) * this.itemsPerPage;
      return this.filteredLogs.slice(start, start + this.itemsPerPage);
    },

    totalPages() {
      return Math.ceil(this.filteredLogs.length / this.itemsPerPage);
    },
  },
  watch: {
    searchQuery() {
      this.currentPage = 1;
    },
  },
  mounted() {
    this.getAuditLogs();
  },
  methods: {
    async getAuditLogs() {
      try {
        const res = await axios.get("http://localhost:5000/audit_logs", {
          headers: { Authorization: `Bearer ${this.token}` },
        });
        this.logs = res.data;
      } catch (err) {
        console.error("Gagal memuat audit logs:", err);
      }
    },
    formatDateTime(timestamp) {
      if (!timestamp) return "-";
      const date = new Date(timestamp);
      return date.toLocaleString("id-ID", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    },
  },
};
</script>

<style scoped>
.dashboard-wrapper {
  background: linear-gradient(180deg, #e9f4fb, #fdfcff);
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 100px 0 40px;
}

.dashboard-container {
  width: 92%;
  max-width: 1240px;
  color: #1f3248;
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
  width: 90px;
  height: 5px;
  background: linear-gradient(120deg, #1f7fca, #18b3c7);
  border-radius: 999px;
  margin-bottom: 12px;
}

.actions-bar {
  display: flex;
  justify-content: flex-start;
  align-items: center;
  width: 100%;
  padding: 18px 22px;
  background: #ffffff;
  border-radius: 18px;
  border: 1px solid rgba(31, 127, 202, 0.14);
  box-shadow: 0 18px 30px rgba(20, 46, 83, 0.06);
}

.search-input {
  width: 100%;
  max-width: 360px;
  padding: 14px 16px;
  border-radius: 14px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  background: #f7fbff;
  color: #1f3d63;
  font-size: 14px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.search-input:focus {
  outline: none;
  border-color: #1f7fca;
  box-shadow: 0 0 0 4px rgba(31, 127, 202, 0.14);
}

.table-scroll-wrapper {
  width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  border-radius: 18px;
  -webkit-overflow-scrolling: touch;
  margin-top: 10px;
  box-shadow: 0 20px 35px rgba(20, 46, 83, 0.06);
}

.table-scroll-wrapper::-webkit-scrollbar {
  height: 8px;
}

.table-scroll-wrapper::-webkit-scrollbar-thumb {
  background: rgba(31, 127, 202, 0.35);
  border-radius: 4px;
}

.table-scroll-wrapper::-webkit-scrollbar-thumb:hover {
  background: rgba(31, 127, 202, 0.55);
}

.logs-table {
  width: 100%;
  min-width: 860px;
  border-collapse: separate;
  border-spacing: 0;
  background: #ffffff;
}

.logs-table th,
.logs-table td {
  padding: 16px 14px;
  text-align: center;
  border-bottom: 1px solid #edf3f9;
}

.logs-table th {
  background: #f4fbff;
  color: #1f3d63;
  font-weight: 700;
  font-size: 13px;
  letter-spacing: 0.02em;
  position: sticky;
  top: 0;
  z-index: 1;
}

.logs-table tbody tr {
  transition: transform 0.2s ease, box-shadow 0.2s ease,
    background-color 0.2s ease;
}

.logs-table tbody tr:nth-child(even) {
  background-color: #f7fbff;
}

.logs-table tbody tr:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 20px rgba(20, 46, 83, 0.06);
}

.text-center {
  text-align: center;
}

.category-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 14px;
  background: rgba(31, 127, 202, 0.12);
  color: #1f3d63;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.action-cell {
  text-align: left;
  max-width: 400px;
  word-wrap: break-word;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 18px;
  gap: 12px;
}

.pagination button {
  min-width: 100px;
  padding: 10px 16px;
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
</style>
