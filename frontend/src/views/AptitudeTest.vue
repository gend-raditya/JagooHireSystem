<!-- AptitudeTest.vue -->
<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="dashboard-title">Aptitude Test</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Search Bar -->
      <div class="search-bar">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Cari aptitude test..."
          class="search-input"
        />
      </div>

      <!-- ========== TABEL 1: BELUM MELAKUKAN APTITUDE TEST ========== -->
      <p class="dashboard-subtitle">Belum Melakukan Aptitude Test</p>
      <div class="table-scroll-wrapper">
        <table class="aptitude-table">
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
              <th>Candidate Status</th>
              <th>Tanggal Tes</th>
              <th v-if="userRole === 'HCM'">Aksi</th>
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
              <td>{{ p.candidate_status }}</td>
              <td>
                {{
                  p.test_date ? formatCellValue("test_date", p.test_date) : "-"
                }}
              </td>
              <td v-if="userRole === 'HCM'" class="actions-cell">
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
                Tidak ada kandidat yang menunggu aptitude test.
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

      <!-- ========== TABEL 2: SUDAH MELAKUKAN APTITUDE TEST ========== -->
      <h2 class="dashboard-subtitle">Sudah Melakukan Aptitude Test</h2>
      <div class="table-scroll-wrapper">
        <table class="aptitude-table">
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
              <th>Motivasi</th>
              <th>Kemampuan Wajib</th>
              <th>Notes</th>
              <th>Candidate Created At</th>
              <th v-if="userRole === 'HCM'">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(t, index) in paginatedDone" :key="t.aptitude_test_id">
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
              <td>{{ formatCellValue("test_date", t.test_date) }}</td>
              <td>{{ t.aptitude_score }}</td>
              <td>{{ t.candidate_status }}</td>
              <td>
                <span
                  v-if="getCellClass('continue_next', t.continue_next)"
                  :class="[
                    'status-badge',
                    getCellClass('continue_next', t.continue_next),
                  ]"
                >
                  {{ formatCellValue("continue_next", t.continue_next) }}
                </span>
                <span v-else>{{
                  formatCellValue("continue_next", t.continue_next)
                }}</span>
              </td>
              <td>
                <span
                  v-if="getCellClass('motivation', t.motivation)"
                  :class="[
                    'status-badge',
                    getCellClass('motivation', t.motivation),
                  ]"
                >
                  {{ formatCellValue("motivation", t.motivation) }}
                </span>
                <span v-else>{{
                  formatCellValue("motivation", t.motivation)
                }}</span>
              </td>
              <td>{{ t.must_have_skill }}</td>
              <td>{{ t.notes }}</td>
              <td>
                {{ formatCellValue("test_created_at", t.test_created_at) }}
              </td>
              <td v-if="userRole === 'HCM'" class="actions-cell">
                <button class="btn-edit" @click="editTest(t)">Edit</button>
                <button class="btn-delete" @click="deleteTest(t)">Hapus</button>
              </td>
            </tr>
            <tr v-if="paginatedDone.length === 0">
              <td colspan="22" class="text-center">
                Belum ada kandidat yang melakukan aptitude test.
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
      <h3>Atur Jadwal Aptitude Test</h3>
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
      <h3>Hapus Data Aptitude Test</h3>
      <p><strong>Konfirmasi Penghapusan</strong></p>
      <p>Apakah Anda yakin ingin menghapus data aptitude test untuk:</p>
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
  name: "AptitudeTest",
  data() {
    const user = JSON.parse(localStorage.getItem("user")) || {};
    return {
      searchQuery: "",
      token: user.token || "",
      userRole: user.role || "",
      pendingAptitude: [],
      doneAptitude: [],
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
      return this.pendingAptitude.filter(
        (p) =>
          p.candidate_name?.toLowerCase().includes(query) ||
          String(p.rc_id).includes(query) ||
          p.applied_role?.toLowerCase().includes(query) ||
          p.requested_role?.toLowerCase().includes(query),
      );
    },
    filteredDone() {
      const query = this.searchQuery.toLowerCase();
      return this.doneAptitude.filter(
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
  },
  watch: {
    searchQuery() {
      this.currentPagePending = 1;
      this.currentPageDone = 1;
    },
  },
  mounted() {
    this.getAptitudeOverview();
  },

  methods: {
    async getAptitudeOverview() {
      try {
        const res = await axios.get(
          "http://localhost:5000/aptitude_tests/overview",
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );
        this.pendingAptitude = res.data.pending_aptitude;
        this.doneAptitude = res.data.done_aptitude;
      } catch (err) {
        this.showCustomAlert("Gagal memuat data overview aptitude test.");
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
          "http://localhost:5000/aptitude_tests/schedule",
          {
            request_candidate_id: this.selectedCandidate.rc_id,
            test_date: this.scheduleDate,
          },
          { headers: { Authorization: `Bearer ${this.token}` } },
        );
        this.showCustomAlert("Jadwal tes berhasil disimpan!");
        await this.getAptitudeOverview(); // refresh tabel
        this.closeScheduleModal();
      } catch (err) {
        this.showCustomAlert("Gagal menyimpan jadwal tes.");
      }
    },
    async goToPenilaian(candidate) {
      const res = await axios.get(
        `http://localhost:5000/aptitude_tests/${candidate.rc_id}`,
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

      this.$router.push("/aptitude-test/penilaian");
    },
    formatCellValue(key, value) {
      if (!value) return "—";

      const dateKeys = ["test_date", "test_created_at"];

      if (dateKeys.includes(key)) {
        const date = new Date(value);
        if (!isNaN(date.getTime())) {
          return date.toLocaleDateString("id-ID", {
            day: "2-digit",
            month: "short",
            year: "numeric",
          });
        }
      }

      if (key === "motivation") {
        if (value === "green_flag") return "Green Flag";
        if (value === "red_flag") return "Red Flag";
      }

      return value;
    },
    getCellClass(key, value) {
      if (key === "motivation") {
        if (value === "green_flag") return "cell-green";
        if (value === "red_flag") return "cell-red";
      }
      if (key === "continue_next") {
        const v = String(value).toLowerCase();
        if (v === "ya") return "cell-green";
        if (v === "tidak") return "cell-red";
      }
      return "";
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
          must_have_skill: test.must_have_skill,
          motivation: test.motivation,
          aptitude_score: test.aptitude_score,
          continue_next: test.continue_next,
          notes: test.notes,
          aptitude_test_id: test.aptitude_test_id,
          mode: "edit",
        }),
      );

      this.$router.push("/aptitude-test/penilaian");
    },
    deleteTest(test) {
      this.candidateToDelete = test;
      this.showDeleteModal = true;
    },
    async confirmDelete() {
      if (!this.candidateToDelete) return;

      try {
        await axios.delete(
          `http://localhost:5000/aptitude_tests/${this.candidateToDelete.aptitude_test_id}`,
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );

        this.showCustomAlert("Data aptitude berhasil dihapus!");
        await this.getAptitudeOverview();
        this.closeDeleteModal();
      } catch (err) {
        this.showCustomAlert("Gagal menghapus data aptitude test.");
      }
    },
    closeDeleteModal() {
      this.showDeleteModal = false;
      this.candidateToDelete = null;
    },
    showCustomAlert(message) {
      this.alertMessage = message;
      this.showAlert = true;
    },
    closeAlert() {
      this.showAlert = false;
    },
  },
};
</script>

<style scoped>
/* TABLE SCROLL WRAPPER */
.table-scroll-wrapper {
  width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  border-radius: 20px;
  -webkit-overflow-scrolling: touch;
  margin-top: 10px;
  box-shadow: 0 18px 30px rgba(20, 46, 83, 0.06);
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
  background: linear-gradient(180deg, #eaf4fb, #fdfcff);
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 100px 0 40px;
}

.dashboard-container {
  width: 92%;
  max-width: 1280px;
  color: #1d304d;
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
  color: #14375f;
  margin: 0;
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
  justify-content: space-between;
  align-items: center;
  background: #ffffff;
  padding: 18px 22px;
  border-radius: 20px;
  border: 1px solid rgba(31, 127, 202, 0.12);
  box-shadow: 0 18px 32px rgba(31, 127, 202, 0.07);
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
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.search-input:focus {
  outline: none;
  border-color: #1f7fca;
  box-shadow: 0 0 0 4px rgba(31, 127, 202, 0.14);
}

.aptitude-table {
  width: 100%;
  min-width: 1100px;
  border-collapse: separate;
  border-spacing: 0;
  background: #ffffff;
}

.aptitude-table th,
.aptitude-table td {
  padding: 16px 14px;
  text-align: center;
  border-bottom: 1px solid #edf3f9;
}

.aptitude-table th {
  background: #f4fbff;
  color: #1f3d63;
  font-weight: 700;
  font-size: 13px;
  letter-spacing: 0.03em;
  position: sticky;
  top: 0;
  z-index: 1;
}

.aptitude-table tbody tr {
  background: #ffffff;
  transition: transform 0.2s ease, box-shadow 0.2s ease,
    background-color 0.2s ease;
}

.aptitude-table tbody tr:nth-child(even) {
  background: #f7fbff;
}

.aptitude-table tbody tr:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 20px rgba(20, 46, 83, 0.06);
}

.aptitude-table td {
  color: #3b4e69;
  font-size: 14px;
}

.aptitude-table a {
  color: #1f7fca;
  text-decoration: none;
}

.aptitude-table a:hover {
  text-decoration: underline;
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
  background: linear-gradient(135deg, #da4e4e, #d33226);
}

.btn-edit:hover,
.btn-delete:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 22px rgba(31, 127, 202, 0.18);
}

.modal-overlay-schedule {
  position: fixed;
  inset: 0;
  background: rgba(7, 23, 44, 0.35);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 9000;
}

.alert-box {
  width: 100%;
  max-width: 440px;
  padding: 30px 28px;
  border-radius: 24px;
  background: linear-gradient(180deg, #ffffff, #f6fbff);
  box-shadow: 0 24px 55px rgba(16, 37, 80, 0.18);
  text-align: center;
}

.alert-box h3 {
  margin: 0 0 10px;
  color: #1c3f6b;
  font-size: 20px;
}

.alert-box p {
  margin: 0 0 18px;
  color: #4c5f7b;
  line-height: 1.6;
}

.alert-box input[type="date"] {
  width: 100%;
  padding: 12px 14px;
  border-radius: 14px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  background: #f8fbff;
  color: #1f3d63;
  margin-top: 12px;
}

.alert-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 20px;
}

.alert-actions button {
  min-width: 120px;
  padding: 12px 18px;
  border-radius: 14px;
  border: none;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.alert-actions button:hover {
  transform: translateY(-1px);
}

.alert-actions .btn-delete {
  background: #d6453d;
  color: #ffffff;
}

.alert-actions button:not(.btn-delete) {
  background: #eef5ff;
  color: #1f3d63;
}

.cell-green {
  color: #0f7f3f;
  font-weight: 700;
}

.cell-red {
  color: #c32a2a;
  font-weight: 700;
}

.aptitude-table td.cell-green {
  background-color: #e7f7ec;
}

.aptitude-table td.cell-red {
  background-color: #fde7e7;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  text-transform: capitalize;
  color: #ffffff;
  min-width: 80px;
  text-align: center;
}

.status-badge.cell-green {
  background-color: #1f8a46;
}

.status-badge.cell-red {
  background-color: #c42f2f;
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
}

.pagination button {
  min-width: 100px;
  padding: 11px 16px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  border-radius: 999px;
  background: #ffffff;
  color: #1f3d63;
  cursor: pointer;
  transition: transform 0.2s ease, background 0.2s ease;
}

.pagination button:hover:not(:disabled) {
  transform: translateY(-1px);
  background: #e3f1ff;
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
  padding: 24px 26px;
  border-radius: 24px;
  width: min(360px, 100%);
  text-align: center;
  box-shadow: 0 20px 45px rgba(16, 37, 80, 0.14);
}

.alert-box p {
  color: #4c5f7b;
  margin-bottom: 24px;
}

.alert-box button {
  padding: 12px 18px;
  border: none;
  border-radius: 14px;
  background: linear-gradient(135deg, #1f7fca, #16c3d4);
  color: #ffffff;
  cursor: pointer;
}

.alert-box button:hover {
  transform: translateY(-1px);
}
</style>
