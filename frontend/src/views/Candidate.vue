<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <div class="dashboard-header">
        <h1 class="dashboard-title">Manajemen Kandidat</h1>
        <div class="title-underline"></div>
      </div>

      <div class="actions-bar">
        <div class="search-wrapper">
          <input
            type="text"
            v-model="searchQuery"
            placeholder="Cari nama, email, atau posisi..."
            class="search-input"
          />
        </div>
        <button
          v-if="userRole === 'HCM'"
          class="btn-add"
          @click="goToAddCandidate"
        >
          <i class="fas fa-plus"></i> Tambah Kandidat
        </button>
      </div>

      <div class="table-card">
        <table class="request-table candidates-table">
          <thead>
            <tr>
              <th>No</th>

              <th>Nama Lengkap</th>
              <th>Email</th>
              <th>No. Telepon</th>
              <th>Domisili</th>
              <th>Posisi Dilamar</th>
              <th>Status</th>
              <th>Tanggal Daftar</th>
              <th v-if="userRole === 'HCM'">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(candidate, index) in paginatedCandidates"
              :key="candidate.id"
            >
              <td>{{ index + 1 + (currentPage - 1) * perPage }}</td>
              <!-- <td>{{ candidate.id }}</td> -->
              <td class="text-bold">{{ candidate.name }}</td>
              <td>{{ candidate.email }}</td>
              <td>{{ candidate.phone }}</td>
              <td>{{ candidate.domisili }}</td>
              <td>{{ candidate.applied_role }}</td>
              <td>
                <span :class="['status-badge', candidate.statusClass]">
                  {{ candidate.status }}
                </span>
              </td>
              <td>{{ formatDate(candidate.created_at) }}</td>
              <td v-if="userRole === 'HCM'" class="actions-cell">
                <button
                  class="btn-action btn-edit"
                  @click="goToEditCandidate(candidate.id)"
                  title="Edit"
                >
                  <i class="fas fa-edit"></i>
                </button>
                <button
                  class="btn-action btn-delete"
                  @click="deleteCandidate(candidate.id)"
                  title="Hapus"
                >
                  <i class="fas fa-trash"></i>
                </button>
              </td>
            </tr>
            <tr v-if="filteredCandidates.length === 0">
              <td :colspan="userRole === 'HCM' ? 10 : 9" class="no-data">
                <p>Data kandidat tidak ditemukan.</p>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="pagination-container" v-if="totalPages > 1">
        <div class="pagination-info">
          Menampilkan {{ paginatedCandidates.length }} dari
          {{ filteredCandidates.length }} kandidat
        </div>
        <div class="pagination-buttons">
          <button
            :disabled="currentPage === 1"
            @click="currentPage--"
            class="pg-btn"
          >
            <i class="fas fa-chevron-left"></i> Prev
          </button>
          <div class="pg-numbers">
            <button
              v-for="page in totalPages"
              :key="page"
              @click="currentPage = page"
              :class="['pg-num', { active: currentPage === page }]"
            >
              {{ page }}
            </button>
          </div>
          <button
            :disabled="currentPage === totalPages"
            @click="currentPage++"
            class="pg-btn"
          >
            Next <i class="fas fa-chevron-right"></i>
          </button>
        </div>
      </div>

      <transition name="fade">
        <div v-if="showAlert" class="overlay">
          <div class="modal-box alert-box">
            <div class="modal-icon info">!</div>
            <h3>Informasi</h3>
            <p style="white-space: pre-line">{{ alertMessage }}</p>
            <button @click="closeAlert" class="btn-modal-primary">
              Mengerti
            </button>
          </div>
        </div>
      </transition>

      <transition name="fade">
        <div v-if="showConfirm" class="overlay">
          <div class="modal-box confirm-box">
            <div class="modal-icon warning">?</div>
            <h3>Konfirmasi</h3>
            <p>{{ confirmMessage }}</p>
            <div class="modal-footer">
              <button @click="confirmNo" class="btn-modal-secondary">
                Batal
              </button>
              <button @click="confirmYes" class="btn-modal-danger">
                Hapus Data
              </button>
            </div>
          </div>
        </div>
      </transition>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "CandidatePage",

  data() {
    // Mengambil data user dari localStorage dengan pengamanan
    const userData = localStorage.getItem("user");
    const user = userData ? JSON.parse(userData) : {};

    return {
      candidates: [],
      searchQuery: "",
      token: user.token || "",
      userRole: user.role || "",

      // Pagination
      perPage: 10,
      currentPage: 1,

      // UI States
      alertMessage: "",
      showAlert: false,
      confirmMessage: "",
      showConfirm: false,
      confirmCallback: null,
    };
  },

  computed: {
    // Filter pencarian kandidat
    filteredCandidates() {
      const query = (this.searchQuery || "").toLowerCase();
      return this.candidates
        .filter((c) => {
          return (
            c.name?.toLowerCase().includes(query) ||
            c.email?.toLowerCase().includes(query) ||
            c.phone?.toLowerCase().includes(query) ||
            c.domisili?.toLowerCase().includes(query) ||
            c.applied_role?.toLowerCase().includes(query)
          );
        })
        .map((c) => ({
          ...c,
          statusClass: this.getStatusClass(c.status),
        }));
    },

    // Data yang ditampilkan per halaman
    paginatedCandidates() {
      const start = (this.currentPage - 1) * this.perPage;
      const end = start + this.perPage;
      return this.filteredCandidates.slice(start, end);
    },

    // Total halaman yang tersedia
    totalPages() {
      const count = this.filteredCandidates.length;
      return count > 0 ? Math.ceil(count / this.perPage) : 1;
    },
  },

  watch: {
    // Reset ke halaman 1 setiap kali user mengetik di search bar
    searchQuery() {
      this.currentPage = 1;
    },
  },

  mounted() {
    this.getCandidates();
  },

  methods: {
    // Mengambil data dari Backend
    async getCandidates() {
      try {
        const response = await axios.get("http://localhost:5000/candidates", {
          headers: {
            Authorization: `Bearer ${this.token}`,
          },
        });

        this.candidates = response.data;

        // Menjalankan pengecekan notifikasi satu kali saat data dimuat
        this.checkAllStatusNotifications();
      } catch (err) {
        console.error("Fetch Error:", err);
        this.showCustomAlert(
          "Gagal terhubung ke server. Pastikan API berjalan.",
        );
      }
    },

    // Pengecekan notifikasi (Logic agar tidak spam alert)
    checkAllStatusNotifications() {
      // Kita hanya tampilkan notifikasi jika kandidat baru diupdate
      // Anda bisa menambahkan logika pengecekan 'is_read' di sini jika API mendukungnya
      this.candidates.forEach((candidate) => {
        let messages = [];
        if (candidate.hcm_status === "done")
          messages.push(`HCM telah menilai ${candidate.name}`);
        if (candidate.am_status === "done")
          messages.push(`AM telah menilai ${candidate.name}`);
        if (candidate.director_status === "done")
          messages.push(`Director telah menilai ${candidate.name}`);

        if (messages.length > 0) {
          console.info("Status Update:", messages.join(" | "));
          // Opsional: Aktifkan line di bawah jika ingin alert muncul otomatis
          // this.showCustomAlert(messages.join("\n"));
        }
      });
    },

    getStatusClass(status) {
      const map = {
        FCFS: "new",
        Unconfirmed: "review",
        "Not Available": "rejected",
        Onboarding: "onboard",
        ASAP: "interview",
        "Few Weeks": "interview",
        "1 Month Notice": "interview",
        "2 Month Notice": "interview",
      };
      return map[status] || "default";
    },

    // Navigasi
    goToAddCandidate() {
      this.$router.push("/add-candidate");
    },

    goToEditCandidate(id) {
      this.$router.push({
        name: "EditCandidate",
        params: { id },
      });
    },

    // Fungsi Hapus
    deleteCandidate(id) {
      this.showCustomConfirm(
        "Apakah Anda yakin ingin menghapus data kandidat ini secara permanen?",
        async () => {
          try {
            await axios.delete(`http://localhost:5000/candidates/${id}`, {
              headers: { Authorization: `Bearer ${this.token}` },
            });
            this.showCustomAlert("Data kandidat berhasil dihapus.");
            this.getCandidates();
          } catch (err) {
            this.showCustomAlert("Gagal menghapus data. Silakan coba lagi.");
          }
        },
      );
    },

    // Formatting Tanggal (Indonesia)
    formatDate(dateStr) {
      if (!dateStr) return "—";
      const date = new Date(dateStr);
      return date.toLocaleDateString("id-ID", {
        day: "2-digit",
        month: "long",
        year: "numeric",
      });
    },

    // Custom UI Dialogs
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
  background: linear-gradient(180deg, #e9f3fb, #fdfdff);
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 100px 0 40px;
}

.dashboard-container {
  width: 90%;
  max-width: 1200px;
  color: #1f2a3a;
  font-family: "Poppins", sans-serif;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.dashboard-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px;
}

.dashboard-title {
  font-size: 32px;
  font-weight: 700;
  color: #0e3a5e;
  margin: 0;
}

.title-underline {
  width: 90px;
  height: 4px;
  background: linear-gradient(120deg, #1f7fca, #18b3c7);
  border-radius: 999px;
  margin-bottom: 12px;
}

.actions-bar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 18px 20px;
  background: #ffffff;
  border-radius: 18px;
  border: 1px solid rgba(36, 80, 123, 0.08);
  box-shadow: 0 18px 35px rgba(25, 60, 99, 0.08);
}

.search-wrapper {
  flex: 1 1 320px;
}

.search-input {
  width: 100%;
  padding: 12px 16px;
  border-radius: 14px;
  border: 1px solid rgba(15, 42, 70, 0.14);
  background: #f8fbff;
  color: #0f2440;
  font-size: 14px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.search-input:focus {
  outline: none;
  border-color: #3d8de8;
  box-shadow: 0 0 0 3px rgba(61, 141, 232, 0.16);
}

.btn-add {
  background: linear-gradient(135deg, #1f7fca, #18b3c7);
  color: #ffffff;
  padding: 12px 18px;
  border-radius: 14px;
  font-weight: 600;
  cursor: pointer;
  border: none;
  box-shadow: 0 12px 26px rgba(27, 197, 194, 0.18);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.btn-add:hover {
  transform: translateY(-1px);
  box-shadow: 0 18px 28px rgba(27, 197, 194, 0.22);
}

.table-card {
  background: #ffffff;
  border-radius: 22px;
  padding: 18px 22px;
  box-shadow: 0 18px 40px rgba(15, 42, 70, 0.08);
  overflow-x: auto;
}

.request-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  min-width: 900px;
}

.request-table th,
.request-table td {
  padding: 16px 14px;
  text-align: center;
  border-bottom: 1px solid #eef2f8;
}

.request-table th {
  background: #f4fafc;
  color: #1f3250;
  font-weight: 700;
  font-size: 14px;
  letter-spacing: 0.02em;
  position: sticky;
  top: 0;
  z-index: 2;
}

.request-table tbody tr {
  background: #ffffff;
  transition: transform 0.2s ease, box-shadow 0.2s ease,
    background-color 0.2s ease;
}

.request-table tbody tr:nth-child(even) {
  background: #f8fbff;
}

.request-table tbody tr:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 20px rgba(17, 45, 85, 0.06);
}

.request-table td {
  color: #3b4d67;
  font-size: 14px;
}

.text-bold {
  font-weight: 700;
  color: #1f3250;
}

.no-data {
  padding: 36px 0;
  color: #556077;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  color: #ffffff;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.status-badge.new {
  background: #1bc5c2;
}

.status-badge.review {
  background: #4f7cdb;
}

.status-badge.interview {
  background: #1071d0;
}

.status-badge.onboard {
  background: #1f8a46;
}

.status-badge.rejected {
  background: #d6453d;
}

.status-badge.default {
  background: #7d8ca3;
}

.actions-cell {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

.btn-action {
  width: 42px;
  height: 42px;
  border: none;
  border-radius: 12px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-action:hover {
  transform: translateY(-1px);
}

.btn-edit {
  background: #1bc5c2;
  color: #ffffff;
}

.btn-delete {
  background: #d6453d;
  color: #ffffff;
}

.btn-action i {
  font-size: 14px;
}

.pagination-container {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 16px 18px;
  background: #f5f9ff;
  border-radius: 16px;
  border: 1px solid rgba(31, 55, 91, 0.08);
}

.pagination-info {
  color: #5f6f8c;
  font-size: 14px;
}

.pagination-buttons {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.pg-btn,
.pg-num {
  min-width: 90px;
  border: 1px solid #dce7f4;
  border-radius: 999px;
  padding: 10px 16px;
  background: #ffffff;
  color: #1f2e4f;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s ease, transform 0.2s ease, border-color 0.2s ease;
}

.pg-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pg-num.active {
  background: #1f7fca;
  color: #ffffff;
  border-color: #1f7fca;
}

.pg-num:hover:not(.active) {
  background: #eef5fb;
}

.pg-btn:hover:not(:disabled) {
  transform: translateY(-1px);
}

.overlay {
  position: fixed;
  inset: 0;
  background: rgba(7, 23, 44, 0.45);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 50;
}

.modal-box {
  width: 100%;
  max-width: 420px;
  border-radius: 20px;
  padding: 28px 26px;
  background: linear-gradient(180deg, #ffffff, #f7fbff);
  box-shadow: 0 24px 55px rgba(11, 27, 54, 0.18);
  text-align: center;
}

.modal-icon {
  width: 60px;
  height: 60px;
  margin: 0 auto 16px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
  color: #ffffff;
}

.modal-icon.info {
  background: #1bc5c2;
}

.modal-icon.warning {
  background: #f3a544;
}

.modal-box h3 {
  margin: 0 0 10px;
  color: #102a4a;
  font-size: 22px;
}

.modal-box p {
  color: #4a5d7c;
  line-height: 1.6;
  margin-bottom: 22px;
}

.btn-modal-primary,
.btn-modal-secondary,
.btn-modal-danger {
  min-width: 110px;
  padding: 10px 18px;
  border-radius: 12px;
  border: none;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.btn-modal-primary {
  background: #1bc5c2;
  color: #ffffff;
}

.btn-modal-secondary {
  background: #e9edf5;
  color: #293949;
}

.btn-modal-danger {
  background: #d6453d;
  color: #ffffff;
}

.btn-modal-primary:hover,
.btn-modal-danger:hover {
  transform: translateY(-1px);
}

.btn-modal-secondary:hover {
  background: #d8e1f3;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
