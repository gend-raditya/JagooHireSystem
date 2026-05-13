<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="dashboard-title">Professional Test</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Actions Bar -->
      <div class="actions-bar">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Cari professional test..."
          class="search-input"
        />
      </div>

      <!-- ========== TABEL 1: BELUM MELAKUKAN PROFESSIONAL TEST ========== -->
      <p class="dashboard-subtitle">Belum Melakukan Professional Test</p>
      <div class="table-scroll-wrapper">
        <table class="request-table">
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
              <th>Technical Score</th>
              <th>Candidate Status</th>
              <th>Tanggal Tes</th>
              <th v-if="userRole === 'Director'">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(p, index) in filteredPending"
              :key="p.request_candidate_id"
            >
              <td>{{ index + 1 }}</td>
              <td>{{ p.request_candidate_id }}</td>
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
              <td>{{ p.technical_score }}</td>
              <td>{{ p.candidate_status }}</td>
              <td>{{ p.test_date ? formatDate(p.test_date) : "-" }}</td>
              <td v-if="userRole === 'Director'" class="actions-cell">
                <button class="btn-schedule" @click="openScheduleModal(p)">
                  Set Tanggal
                </button>
                <button class="btn-edit" @click="goToPenilaian(p)">
                  Penilaian
                </button>
              </td>
            </tr>
            <tr v-if="filteredPending.length === 0">
              <td colspan="18" class="text-center">
                Tidak ada kandidat yang menunggu professional test.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <br />

      <!-- ========== TABEL 2: SUDAH MELAKUKAN PROFESSIONAL TEST ========== -->
      <h2 class="dashboard-subtitle">Sudah Melakukan Professional Test</h2>
      <div class="table-scroll-wrapper">
        <table class="request-table">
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
              <th>Technical Score</th>
              <th>Candidate Status</th>
              <th>Programming Fundamentals</th>
              <th>Software Engineering</th>
              <th>Portfolio Eval</th>
              <th>Communication</th>
              <th>Adaptability</th>
              <th>Discipline</th>
              <th>Commitment</th>
              <th>Final Result</th>
              <th>Notes</th>
              <th v-if="userRole === 'Director'">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(t, index) in filteredDone"
              :key="t.professional_test_id"
            >
              <td>{{ index + 1 }}</td>
              <td>{{ t.request_candidate_id }}</td>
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
              <td>{{ t.technical_score }}</td>
              <td>{{ t.candidate_status }}</td>
              <td>{{ t.programming_fundamentals }}</td>
              <td>{{ t.software_engineering }}</td>
              <td>{{ t.portfolio_eval }}</td>
              <td>{{ t.communication }}</td>
              <td>{{ t.adaptability }}</td>
              <td>{{ t.discipline }}</td>
              <td>{{ t.commitment }}</td>
              <td>
                <span
                  :class="['status-badge', getFinalResultClass(t.final_result)]"
                >
                  {{ formatFinalResult(t.final_result) }}
                </span>
              </td>
              <td>{{ t.notes }}</td>
              <td v-if="userRole === 'Director'" class="actions-cell">
                <button class="btn-edit" @click="editTest(t)">Edit</button>
                <button class="btn-delete" @click="deleteTest(t)">Hapus</button>
              </td>
            </tr>
            <tr v-if="filteredDone.length === 0">
              <td
                :colspan="userRole === 'Director' ? 27 : 26"
                class="text-center"
              >
                Belum ada kandidat yang melakukan professional test.
              </td>
            </tr>
          </tbody>
        </table>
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
      <h3>Set Tanggal Professional Test</h3>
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
      <h3>Hapus Data Professional Test</h3>
      <p><strong>Konfirmasi Penghapusan</strong></p>
      <p>Apakah Anda yakin ingin menghapus data professional test untuk:</p>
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
  name: "ProfessionalTest",
  data() {
    const user = JSON.parse(localStorage.getItem("user")) || {};
    return {
      searchQuery: "",
      token: user.token || "",
      userRole: user.role || "",
      pendingProfessional: [],
      doneProfessional: [],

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
      const q = this.searchQuery.toLowerCase();
      return this.pendingProfessional.filter(
        (p) =>
          (p.candidate_name || "").toLowerCase().includes(q) ||
          String(p.request_candidate_id).includes(q) ||
          (p.applied_role || "").toLowerCase().includes(q) ||
          (p.requested_role || "").toLowerCase().includes(q),
      );
    },

    filteredDone() {
      const q = this.searchQuery.toLowerCase();
      return this.doneProfessional.filter(
        (t) =>
          (t.candidate_name || "").toLowerCase().includes(q) ||
          String(t.request_candidate_id).includes(q) ||
          (t.applied_role || "").toLowerCase().includes(q) ||
          (t.requested_role || "").toLowerCase().includes(q),
      );
    },
  },
  mounted() {
    this.getProfessionalOverview();
  },

  methods: {
    async getProfessionalOverview() {
      try {
        const res = await axios.get(
          "http://localhost:5000/professional_tests/overview",
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );

        this.pendingProfessional = res.data.pending_professional || [];
        this.doneProfessional = res.data.done_professional || [];

        console.log("Pending Professional:", this.pendingProfessional);
        console.log("Done Professional:", this.doneProfessional);
      } catch (err) {
        console.error(err);
        this.showCustomAlert("Gagal memuat data overview professional test.");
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
          "http://localhost:5000/professional_tests/schedule",
          {
            request_candidate_id: this.selectedCandidate.request_candidate_id,
            test_date: this.scheduleDate,
          },
          { headers: { Authorization: `Bearer ${this.token}` } },
        );

        this.showCustomAlert("Jadwal tes berhasil disimpan!");
        await this.getProfessionalOverview();
        this.closeScheduleModal();
      } catch (err) {
        console.error(err);
        this.showCustomAlert("Gagal menyimpan jadwal tes.");
      }
    },

    async goToPenilaian(candidate) {
      try {
        const res = await axios.get(
          `http://localhost:5000/professional_tests/${candidate.request_candidate_id}`,
          { headers: { Authorization: `Bearer ${this.token}` } },
        );

        const existing = res.data || {};

        // PERBAIKAN: Simpan SEMUA data yang diperlukan
        localStorage.setItem(
          "selectedCandidate",
          JSON.stringify({
            // Data identitas
            request_candidate_id: candidate.request_candidate_id,
            candidate_name: candidate.candidate_name,

            // Data tanggal - prioritaskan yang existing
            test_date: existing.test_date || candidate.test_date || "",

            // Data scores
            aptitude_score: existing.aptitude_score || candidate.aptitude_score,
            technical_score: candidate.technical_score,

            // Data professional test yang sudah ada
            programming_fundamentals: existing.programming_fundamentals || "",
            software_engineering: existing.software_engineering || "",
            portfolio_eval: existing.portfolio_eval || "",
            communication: existing.communication || "",
            adaptability: existing.adaptability || "",
            discipline: existing.discipline || "",
            commitment: existing.commitment || "",
            final_result: existing.final_result || "",
            notes: existing.notes || "",

            // Metadata untuk edit
            professional_test_id: existing.id || null,
            mode: existing.id ? "edit" : "add",
          }),
        );

        this.$router.push("/professional-test/penilaian");
      } catch (err) {
        console.error(err);
        this.showCustomAlert("Gagal mengambil data penilaian.");
      }
    },

    editTest(test) {
      localStorage.setItem(
        "selectedCandidate",
        JSON.stringify({
          request_candidate_id: test.request_candidate_id,
          candidate_name: test.candidate_name,
          test_date: test.test_date
            ? new Date(test.test_date).toISOString().split("T")[0]
            : "",
          aptitude_score: test.aptitude_score || "",
          programming_fundamentals: test.programming_fundamentals || "",
          software_engineering: test.software_engineering || "",
          portfolio_eval: test.portfolio_eval || "",
          communication: test.communication || "",
          adaptability: test.adaptability || "",
          discipline: test.discipline || "",
          commitment: test.commitment || "",
          final_result: test.final_result || "",
          notes: test.notes || "",
          professional_test_id: test.professional_test_id || null,
          mode: "edit",
        }),
      );

      this.$router.push("/professional-test/penilaian");
    },

    deleteTest(test) {
      this.candidateToDelete = test;
      this.showDeleteModal = true;
    },

    async confirmDelete() {
      if (!this.candidateToDelete) return;

      try {
        await axios.delete(
          `http://localhost:5000/professional_tests/${this.candidateToDelete.professional_test_id}`,
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );

        this.showCustomAlert("Data professional test berhasil dihapus!");
        await this.getProfessionalOverview();
        this.closeDeleteModal();
      } catch (err) {
        console.error(err);
        this.showCustomAlert("Gagal menghapus data professional test.");
        this.closeDeleteModal();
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

    formatFinalResult(value) {
      if (value === "lulus") return "Lulus";
      if (value === "tidak_lulus") return "Tidak Lulus";
      return value;
    },

    showCustomAlert(message) {
      this.alertMessage = message;
      this.showAlert = true;
    },

    closeAlert() {
      this.showAlert = false;
    },

    getFinalResultClass(value) {
      if (!value) return "";
      const v = String(value).toLowerCase();
      if (v === "lulus") return "cell-green";
      if (v === "tidak_lulus") return "cell-red";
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
  box-shadow: 0 20px 35px rgba(20, 46, 83, 0.07);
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
  animation: fadeInUp 0.8s ease both;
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

.actions-bar {
  display: flex;
  justify-content: flex-start;
  align-items: center;
  padding: 18px 22px;
  background: #ffffff;
  border-radius: 20px;
  border: 1px solid rgba(31, 127, 202, 0.14);
  box-shadow: 0 18px 30px rgba(20, 46, 83, 0.06);
}

.search-input {
  width: 100%;
  max-width: 420px;
  padding: 14px 16px;
  border-radius: 14px;
  border: 1px solid rgba(31, 127, 202, 0.18);
  background: #f7fbff;
  color: #1f3d63;
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.search-input:focus {
  outline: none;
  border-color: #1f7fca;
  box-shadow: 0 0 0 4px rgba(31, 127, 202, 0.14);
  transform: translateY(-1px);
}

.request-table {
  width: 100%;
  min-width: 1080px;
  border-collapse: separate;
  border-spacing: 0;
  background: #ffffff;
}

.request-table th,
.request-table td {
  padding: 16px 14px;
  text-align: center;
  border-bottom: 1px solid #edf3f9;
  color: #3b4d67;
}

.request-table th {
  background: #f4fbff;
  color: #1f3d63;
  font-weight: 700;
  position: sticky;
  top: 0;
  z-index: 1;
  letter-spacing: 0.02em;
}

.request-table tbody tr {
  transition: transform 0.2s ease, box-shadow 0.2s ease,
    background-color 0.2s ease;
}

.request-table tbody tr:nth-child(even) {
  background: #f7fbff;
}

.request-table tbody tr:hover {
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

.btn-schedule,
.btn-edit,
.btn-delete {
  min-width: 110px;
  padding: 11px 14px;
  border: none;
  border-radius: 14px;
  color: #ffffff;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-schedule {
  background: linear-gradient(135deg, #1f7fca, #16c3d4);
}

.btn-edit {
  background: linear-gradient(135deg, #008a5d, #16bf95);
}

.btn-delete {
  background: linear-gradient(135deg, #d6453d, #b33030);
}

.btn-schedule:hover,
.btn-edit:hover,
.btn-delete:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 22px rgba(20, 46, 83, 0.12);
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
  max-width: 460px;
  padding: 30px 26px;
  border-radius: 24px;
  background: linear-gradient(180deg, #ffffff, #f6fbff);
  box-shadow: 0 24px 55px rgba(16, 37, 80, 0.18);
  text-align: center;
}

.alert-box h3 {
  margin: 0 0 12px;
  color: #1c3f6b;
  font-size: 20px;
}

.alert-box p {
  margin: 0 0 18px;
  color: #4c5f7b;
  line-height: 1.6;
}

.alert-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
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

@keyframes fadeInUp {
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
