<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="dashboard-title">Technical Test</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Search Bar -->
      <div class="search-bar">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Cari technical test..."
          class="search-input"
        />
      </div>

      <!-- ========== TABEL 1: BELUM MELAKUKAN TECHNICAL TEST ========== -->
      <p class="dashboard-subtitle">Belum Melakukan Technical Test</p>
      <div class="table-scroll-wrapper">
        <table class="technical-table">
          <thead>
            <tr>
              <th>No</th>
              <th>Request Candidate ID</th>
              <th>Nama Kandidat</th>
              <th>Role Dilamar</th>
              <th>Role Dibutuhkan</th>
              <th>Email Kandidat</th>
              <th>Hp/Telp</th>
              <th>Domisili</th>
              <th>Perusahaan</th>
              <th>Lokasi Kerja</th>
              <th>Metode Kerja</th>
              <th>Jadwal Kerja</th>
              <th>Level Dibutuhkan</th>
              <th>Aptitude Score</th>
              <th>Candidate Status</th>
              <th>Tanggal Tes</th>
              <th v-if="userRole === 'AM'">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(p, index) in paginatedPending" :key="p.rc_id">
              <td>{{ (currentPagePending - 1) * itemsPerPage + index + 1 }}</td>
              <td>{{ p.rc_id }}</td>
              <td>{{ p.candidate_name }}</td>
              <td>{{ p.applied_role }}</td>
              <td>{{ p.requested_role }}</td>
              <td>
                <a
                  v-if="p.candidate_email"
                  :href="`mailto:${p.candidate_email}`"
                >
                  {{ p.candidate_email }}
                </a>
                <span v-else>—</span>
              </td>
              <td>{{ p.no_telp }}</td>
              <td>{{ p.domisili }}</td>
              <td>{{ p.company_name }}</td>
              <td>{{ p.location }}</td>
              <td>{{ p.work_method }}</td>
              <td>{{ p.work_schedule }}</td>
              <td>{{ p.level }}</td>
              <td>{{ p.aptitude_score }}</td>
              <td>{{ p.candidate_status }}</td>
              <td>{{ p.test_date ? formatDate(p.test_date) : "-" }}</td>
              <td v-if="userRole === 'AM'" class="actions-cell">
                <button class="btn-edit" @click="openScheduleModal(p)">
                  Atur Jadwal
                </button>
                <button class="btn-edit" @click="goToPenilaian(p)">
                  Penilaian
                </button>
              </td>
            </tr>
            <tr v-if="paginatedPending.length === 0">
              <td colspan="17" class="text-center">
                Tidak ada kandidat yang menunggu technical test.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination untuk tabel belum test -->
      <div class="pagination" v-if="totalPagesPending > 1">
        <button
          :disabled="currentPagePending === 1"
          @click="currentPagePending--"
        >
          Prev
        </button>
        <span
          >Halaman {{ currentPagePending }} dari {{ totalPagesPending }}</span
        >
        <button
          :disabled="currentPagePending === totalPagesPending"
          @click="currentPagePending++"
        >
          Next
        </button>
      </div>

      <br />

      <!-- ========== TABEL 2: SUDAH MELAKUKAN TECHNICAL TEST ========== -->
      <h2 class="dashboard-subtitle">Sudah Melakukan Technical Test</h2>
      <div class="table-scroll-wrapper">
        <table class="technical-table">
          <thead>
            <tr>
              <th>No</th>
              <th>Request Candidate ID</th>
              <th>Nama Kandidat</th>
              <th>Role Dilamar</th>
              <th>Role Dibutuhkan</th>
              <th>Email Kandidat</th>
              <th>Hp/Telp</th>
              <th>Domisili</th>
              <th>Perusahaan</th>
              <th>Lokasi Kerja</th>
              <th>Metode Kerja</th>
              <th>Jadwal Kerja</th>
              <th>Level Dibutuhkan</th>
              <th>Tanggal Tes</th>
              <th>Aptitude Score</th>
              <th>Candidate Status</th>
              <th>Lanjut?</th>
              <th>Domain 1 & 2 Score</th>
              <th>Notes</th>
              <th>Portfolio Eval</th>
              <th>Stack Eval</th>
              <th>Candidate Created At</th>
              <th v-if="userRole === 'AM'">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(t, index) in paginatedDone" :key="t.technical_test_id">
              <td>{{ (currentPageDone - 1) * itemsPerPage + index + 1 }}</td>
              <td>{{ t.rc_id }}</td>
              <td>{{ t.candidate_name }}</td>
              <td>{{ t.applied_role }}</td>
              <td>{{ t.requested_role }}</td>
              <td>
                <a
                  v-if="t.candidate_email"
                  :href="`mailto:${t.candidate_email}`"
                >
                  {{ t.candidate_email }}
                </a>
                <span v-else>—</span>
              </td>
              <td>{{ t.no_telp }}</td>
              <td>{{ t.domisili }}</td>
              <td>{{ t.company_name }}</td>
              <td>{{ t.location }}</td>
              <td>{{ t.work_method }}</td>
              <td>{{ t.work_schedule }}</td>
              <td>{{ t.level }}</td>
              <td>{{ formatDate(t.test_date) }}</td>
              <td>{{ t.aptitude_score }}</td>
              <td>{{ t.candidate_status }}</td>
              <td>
                <span
                  :class="[
                    'status-badge',
                    getContinueNextClass(t.continue_next),
                  ]"
                >
                  {{ t.continue_next }}
                </span>
              </td>
              <td>{{ t.domain12_score }}</td>
              <td>{{ t.notes }}</td>
              <td>{{ t.portfolio_eval }}</td>
              <td>{{ t.stack_eval }}</td>
              <td>{{ formatDate(t.test_created_at) }}</td>
              <td v-if="userRole === 'AM'" class="actions-cell">
                <button class="btn-edit" @click="editTest(t)">Edit</button>
                <button class="btn-delete" @click="deleteTest(t)">Hapus</button>
              </td>
            </tr>
            <tr v-if="paginatedDone.length === 0">
              <td :colspan="emptyRowColspan" class="text-center">
                Belum ada kandidat yang melakukan technical test.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination untuk tabel sudah test -->
      <div class="pagination" v-if="totalPagesDone > 1">
        <button :disabled="currentPageDone === 1" @click="currentPageDone--">
          Prev
        </button>
        <span>Halaman {{ currentPageDone }} dari {{ totalPagesDone }}</span>
        <button
          :disabled="currentPageDone === totalPagesDone"
          @click="currentPageDone++"
        >
          Next
        </button>
      </div>

      <!-- Alert -->
      <div v-if="showAlert" class="alert-overlay">
        <div class="alert-box">
          <p>{{ alertMessage }}</p>
          <button @click="closeAlert">OK</button>
        </div>
      </div>
    </div>
  </div>

  <!-- ATUR JADWAL -->
  <div v-if="showScheduleModal" class="modal-overlay-schedule">
    <div class="alert-box">
      <h3>Atur Jadwal Technical Test</h3>
      <p><strong>Kandidat:</strong> {{ selectedCandidate.candidate_name }}</p>
      <input v-model="scheduleDate" type="date" />
      <div class="alert-actions">
        <button @click="saveSchedule">Simpan</button>
        <button @click="closeScheduleModal">Batal</button>
      </div>
    </div>
  </div>

  <!-- POPUP HAPUS -->
  <div v-if="showDeleteModal" class="modal-overlay-schedule">
    <div class="alert-box">
      <h3>Hapus Data Technical Test</h3>
      <p><strong>Konfirmasi Penghapusan</strong></p>
      <p>Apakah Anda yakin ingin menghapus data technical test untuk:</p>
      <p>
        <strong>{{ candidateToDelete?.candidate_name }}</strong>
      </p>
      <p>Data yang dihapus tidak dapat dikembalikan.</p>
      <div class="alert-actions">
        <button @click="confirmDelete" class="btn-delete">Hapus</button>
        <button @click="closeDeleteModal">Batal</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "TechnicalTest",
  data() {
    const user = JSON.parse(localStorage.getItem("user")) || {};
    return {
      searchQuery: "",
      token: user.token || "",
      userRole: user.role || "",
      pendingTechnical: [],
      doneTechnical: [],
      currentPagePending: 1,
      currentPageDone: 1,
      itemsPerPage: 10,
      showAlert: false,
      alertMessage: "",
      showScheduleModal: false,
      selectedCandidate: {},
      scheduleDate: "",
      showDeleteModal: false,
      candidateToDelete: null,
    };
  },
  computed: {
    filteredPending() {
      const query = this.searchQuery.toLowerCase();
      return this.pendingTechnical.filter(
        (p) =>
          p.candidate_name?.toLowerCase().includes(query) ||
          String(p.rc_id).includes(query) ||
          p.applied_role?.toLowerCase().includes(query) ||
          p.requested_role?.toLowerCase().includes(query),
      );
    },
    filteredDone() {
      const query = this.searchQuery.toLowerCase();
      return this.doneTechnical.filter(
        (t) =>
          t.candidate_name?.toLowerCase().includes(query) ||
          String(t.rc_id).includes(query) ||
          t.applied_role?.toLowerCase().includes(query) ||
          t.requested_role?.toLowerCase().includes(query),
      );
    },
    paginatedPending() {
      const start = (this.currentPagePending - 1) * this.itemsPerPage;
      return this.filteredPending.slice(start, start + this.itemsPerPage);
    },
    totalPagesPending() {
      return Math.ceil(this.filteredPending.length / this.itemsPerPage);
    },
    paginatedDone() {
      const start = (this.currentPageDone - 1) * this.itemsPerPage;
      return this.filteredDone.slice(start, start + this.itemsPerPage);
    },
    totalPagesDone() {
      return Math.ceil(this.filteredDone.length / this.itemsPerPage);
    },
    emptyRowColspan() {
      return this.userRole === "AM" ? 23 : 22;
    },
  },
  watch: {
    searchQuery() {
      this.currentPagePending = 1;
      this.currentPageDone = 1;
    },
  },
  mounted() {
    this.getTechnicalOverview();
  },

  methods: {
    async getTechnicalOverview() {
      try {
        const res = await axios.get(
          "http://localhost:5000/technical_tests/overview",
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );
        this.pendingTechnical = res.data.pending_technical;
        this.doneTechnical = res.data.done_technical;
      } catch (err) {
        this.showCustomAlert("Gagal memuat data overview technical test.");
      }
    },
    openScheduleModal(candidate) {
      this.selectedCandidate = candidate;
      this.scheduleDate = candidate.test_date
        ? new Date(candidate.test_date).toISOString().substr(0, 10)
        : "";
      this.showScheduleModal = true;
    },
    closeScheduleModal() {
      this.showScheduleModal = false;
      this.selectedCandidate = {};
      this.scheduleDate = "";
    },
    async saveSchedule() {
      if (!this.scheduleDate) {
        return this.showCustomAlert("Silakan pilih tanggal terlebih dahulu!");
      }

      try {
        await axios.patch(
          "http://localhost:5000/technical_tests/schedule",
          {
            rc_id: this.selectedCandidate.rc_id,
            test_date: this.scheduleDate,
          },
          { headers: { Authorization: `Bearer ${this.token}` } },
        );
        this.showCustomAlert("Jadwal tes berhasil disimpan!");
        await this.getTechnicalOverview(); // refresh tabel
        this.closeScheduleModal();
      } catch (err) {
        this.showCustomAlert("Gagal menyimpan jadwal tes.");
      }
    },
    async goToPenilaian(candidate) {
      const res = await axios.get(
        `http://localhost:5000/technical_tests/${candidate.rc_id}`,
        { headers: { Authorization: `Bearer ${this.token}` } },
      );

      const existing = res.data[0] || {};

      localStorage.setItem(
        "selectedCandidate",
        JSON.stringify({
          rc_id: candidate.rc_id,
          candidate_name: candidate.candidate_name,
          test_date: existing.test_date || "",
        }),
      );

      this.$router.push("/technical-test/penilaian");
    },
    editTest(test) {
      const testDate = test.test_date
        ? new Date(test.test_date).toISOString().split("T")[0]
        : "";

      localStorage.setItem(
        "selectedCandidate",
        JSON.stringify({
          rc_id: test.rc_id,
          candidate_name: test.candidate_name,
          test_date: testDate,
          domain12_score: test.domain12_score || "",
          notes: test.notes || "",
          portfolio_eval: test.portfolio_eval || "",
          stack_eval: test.stack_eval || "",
          continue_next: test.continue_next || "",
          technical_test_id: test.technical_test_id || null,
          mode: "edit",
        }),
      );

      this.$router.push("/technical-test/penilaian");
    },
    deleteTest(test) {
      this.candidateToDelete = test;
      this.showDeleteModal = true;
    },
    async confirmDelete() {
      if (!this.candidateToDelete) return;

      try {
        await axios.delete(
          `http://localhost:5000/technical_tests/${this.candidateToDelete.technical_test_id}`,
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );

        this.showCustomAlert("Data technical test berhasil dihapus!");
        await this.getTechnicalOverview(); // refresh data
        this.closeDeleteModal();
      } catch (err) {
        this.showCustomAlert("Gagal menghapus data technical test.");
      }
    },
    closeDeleteModal() {
      this.showDeleteModal = false;
      this.candidateToDelete = null;
    },
    formatDate(dateStr) {
      if (!dateStr) return "-";
      const date = new Date(dateStr);
      return date.toLocaleString("id-ID", {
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
    getContinueNextClass(value) {
      if (!value) return "";
      const v = String(value).toLowerCase();
      if (v === "ya") return "cell-green";
      if (v === "tidak") return "cell-red";
      return "";
    },
  },
};
</script>

<style scoped>
.table-scroll-wrapper {
  width: 100%;
  overflow-x: auto;
  border-radius: 18px;
  -webkit-overflow-scrolling: touch;
  margin-top: 14px;
  box-shadow: 0 20px 38px rgba(20, 46, 83, 0.07);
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
  animation: pageFade 0.8s ease both;
}

.dashboard-title {
  font-size: 32px;
  font-weight: 700;
  color: #14375f;
}
.title-underline {
  width: 96px;
  height: 5px;
  background: linear-gradient(120deg, #1f7fca, #18b3c7);
  border-radius: 999px;
  margin-bottom: 12px;
}
.dashboard-subtitle {
  font-size: 22px;
  font-weight: 700;
  color: #1e3a5a;
  margin: 0;
}

.search-bar {
  display: flex;
  justify-content: flex-start;
  align-items: center;
  gap: 14px;
  padding: 18px 22px;
  background: #ffffff;
  border-radius: 20px;
  border: 1px solid rgba(31, 127, 202, 0.14);
  box-shadow: 0 18px 32px rgba(20, 46, 83, 0.06);
}

.search-input {
  width: 100%;
  max-width: 420px;
  padding: 14px 16px;
  border-radius: 14px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  background: #f7fbff;
  color: #1f3d63;
  font-size: 14px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.search-input:focus {
  outline: none;
  border-color: #1f7fca;
  box-shadow: 0 0 0 4px rgba(31, 127, 202, 0.14);
  transform: translateY(-1px);
}

.technical-table {
  width: 100%;
  min-width: 1080px;
  border-collapse: separate;
  border-spacing: 0;
  background: #ffffff;
}

.technical-table th,
.technical-table td {
  padding: 16px 14px;
  text-align: center;
  border-bottom: 1px solid #edf3f9;
  color: #3b4d67;
}

.technical-table th {
  background: #f4fbff;
  color: #1f3d63;
  font-weight: 700;
  position: sticky;
  top: 0;
  z-index: 1;
  letter-spacing: 0.02em;
}

.technical-table tbody tr {
  transition: transform 0.2s ease, box-shadow 0.2s ease,
    background-color 0.2s ease;
}

.technical-table tbody tr:nth-child(even) {
  background: #f7fbff;
}

.technical-table tbody tr:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 20px rgba(20, 46, 83, 0.06);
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

.btn-action {
  min-width: 110px;
  padding: 11px 14px;
  border: none;
  border-radius: 14px;
  color: #ffffff;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-action:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 22px rgba(20, 46, 83, 0.12);
}

.btn-edit {
  background: linear-gradient(135deg, #1f7fca, #16c3d4);
}

.btn-delete {
  background: linear-gradient(135deg, #d6453d, #b33030);
}

.modal-overlay-schedule,
.alert-overlay {
  position: fixed;
  inset: 0;
  background: rgba(7, 23, 44, 0.35);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 9999;
}

.alert-box {
  width: 100%;
  max-width: 440px;
  padding: 30px 26px;
  border-radius: 24px;
  background: linear-gradient(180deg, #ffffff, #f6fbff);
  box-shadow: 0 24px 55px rgba(16, 37, 80, 0.18);
  text-align: center;
}

.alert-box h3 {
  margin: 0 0 14px;
  color: #1c3f6b;
  font-size: 20px;
}

.alert-box p {
  color: #4c5f7b;
  margin-bottom: 22px;
  line-height: 1.6;
}

.alert-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
}

.alert-actions button {
  min-width: 120px;
  padding: 12px 16px;
  border-radius: 14px;
  border: none;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.alert-actions button:hover {
  transform: translateY(-1px);
}

.alert-actions button:first-child {
  background: #1f7fca;
  color: #ffffff;
}

.alert-actions button:last-child {
  background: #d6453d;
  color: #ffffff;
}

input[type="date"] {
  width: 160px;
  padding: 12px 14px;
  border-radius: 14px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  background: #f8fbff;
  color: #1f3d63;
}

.pagination {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-top: 16px;
  padding: 14px 18px;
  background: #eef7ff;
  border-radius: 18px;
  border: 1px solid rgba(31, 127, 202, 0.14);
}

.pagination button {
  min-width: 98px;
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

.status-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  color: #ffffff;
  min-width: 80px;
  text-transform: capitalize;
}

.status-badge.cell-green {
  background: #1f8a46;
}

.status-badge.cell-red {
  background: #c42f2f;
}

@keyframes pageFade {
  from {
    opacity: 0;
    transform: translateY(25px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
