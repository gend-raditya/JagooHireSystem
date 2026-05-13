<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="dashboard-title">Manajemen Request</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Actions Bar -->
      <div class="actions-bar">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Cari request..."
          class="search-input"
        />
        <div class="action-buttons">
          <button class="btn-export" @click="exportRequestsToExcel">
            Export Excel
          </button>
          <button
            v-if="userRole === 'HCM'"
            class="btn-add"
            @click="goToAddRequest"
          >
            Tambah Request
          </button>
        </div>
      </div>

      <!-- ============================ -->
      <!-- TABLE REQUESTS  -->
      <!-- ============================ -->

      <!-- WRAPPER SCROLL DITAMBAHKAN DI SINI -->
      <div class="table-scroll-request">
        <table class="request-table">
          <thead>
            <tr>
              <th>No</th>
              <!-- <th>ID</th> -->
              <th>Role Dibutuhkan</th>
              <th>Perusahaan</th>
              <th>Durasi</th>
              <th>Kuantitas</th>
              <th>Maks. Gaji</th>
              <th>Lokasi</th>
              <th>Metode Kerja</th>
              <th>Jadwal Kerja</th>
              <th>Level</th>
              <th>Tanggal Mulai</th>
              <th>Stage</th>
              <th>Job Description</th>
              <th v-if="userRole === 'HCM'">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(req, index) in paginatedRequests" :key="req.id">
              <td>{{ index + 1 + (currentPage - 1) * perPage }}</td>
              <!-- <td>{{ req.id }}</td> -->
              <td>{{ req.role }}</td>
              <td>{{ req.company_name }}</td>
              <td>{{ req.duration }}</td>
              <td>{{ req.quantity }}</td>
              <td>{{ formatCurrency(req.max_salary) }}</td>
              <td>{{ req.location }}</td>
              <td>{{ req.work_method }}</td>
              <td>{{ req.work_schedule }}</td>
              <td>{{ req.level }}</td>
              <td>{{ formatDate(req.est_start_date) }}</td>
              <td>{{ req.current_stage }}</td>
              <td>{{ req.job_description }}</td>
              <td v-if="userRole === 'HCM'" class="actions-cell">
                <button class="btn-edit" @click="goToEditRequest(req.id)">
                  Edit
                </button>
                <button
                  class="btn-delete"
                  @click="openConfirmDeleteRequest(req.id)"
                >
                  Hapus
                </button>
              </td>
            </tr>
            <tr v-if="filteredRequests.length === 0">
              <td :colspan="userRole === 'HCM' ? 15 : 14" class="text-center">
                Tidak ada request.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination untuk Request -->
      <div class="pagination" v-if="totalPages > 1">
        <button :disabled="currentPage === 1" @click="currentPage--">
          Prev
        </button>
        <span>Halaman {{ currentPage }} dari {{ totalPages }}</span>
        <button :disabled="currentPage === totalPages" @click="currentPage++">
          Next
        </button>
      </div>

      <!-- ============================ -->
      <!-- TABLE REQUEST CANDIDATES -->
      <!-- ============================ -->

      <h2 class="sub-title">Daftar Kandidat Request</h2>

      <div class="actions-bar">
        <input
          type="text"
          v-model="searchQueryCandidate"
          placeholder="Cari kandidat request..."
          class="search-input"
        />
        <div class="action-buttons">
          <button class="btn-export" @click="exportRequestCandidatesToExcel">
            Export Excel
          </button>
          <button
            v-if="['HCM'].includes(userRole)"
            class="btn-add"
            @click="goToAddRequestCandidate"
          >
            Tambah Kandidat Request
          </button>
        </div>
      </div>

      <!-- WRAPPER SCROLL ORIGINAL -->
      <div class="table-scroll">
        <table class="request-candidate-table">
          <thead>
            <tr>
              <th>No</th>
              <th>Nama Kandidat</th>
              <th>Role Dilamar</th>
              <th>Role Dibutuhkan</th>
              <th>Email</th>
              <th>No. Telp</th>
              <th>Domisili</th>
              <th>Perusahaan</th>
              <th>Lokasi Kerja</th>
              <th>Metode Kerja</th>
              <th>Jadwal Kerja</th>
              <th>Level</th>
              <th>Durasi</th>
              <th>Kuantitas</th>
              <th>Maks. Gaji</th>
              <th>Stage</th>
              <th>Status Kandidat</th>
              <th v-if="['HCM'].includes(userRole)">Aksi</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="(rc, index) in paginatedRequestCandidates"
              :key="rc.request_candidate_id"
            >
              <td>
                {{ index + 1 + (currentPageCandidate - 1) * perPageCandidate }}
              </td>
              <td>{{ rc.nama_kandidat }}</td>
              <td>{{ rc.role_dilamar }}</td>
              <td>{{ rc.role_dibutuhkan }}</td>
              <td>{{ rc.email_kandidat }}</td>
              <td>{{ rc.no_telp }}</td>
              <td>{{ rc.domisili }}</td>
              <td>{{ rc.perusahaan }}</td>
              <td>{{ rc.lokasi_kerja }}</td>
              <td>{{ rc.metode_kerja }}</td>
              <td>{{ rc.jadwal_kerja }}</td>
              <td>{{ rc.level }}</td>
              <td>{{ rc.durasi }}</td>
              <td>{{ rc.kuantitas }}</td>
              <td>{{ formatCurrency(rc.maks_gaji) }}</td>
              <td>{{ rc.stage }}</td>
              <td>{{ rc.status_kandidat }}</td>

              <td v-if="['HCM'].includes(userRole)" class="actions-cell">
                <button
                  class="btn-edit"
                  @click="goToEditRequestCandidate(rc.request_candidate_id)"
                >
                  Edit
                </button>
                <button
                  class="btn-delete"
                  @click="openConfirmDeleteCandidate(rc.request_candidate_id)"
                >
                  Hapus
                </button>
              </td>
            </tr>

            <tr v-if="filteredRequestCandidates.length === 0">
              <td
                :colspan="['HCM'].includes(userRole) ? 18 : 17"
                class="text-center"
              >
                Tidak ada kandidat request.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination untuk Request Candidates -->
      <div class="pagination" v-if="totalPagesCandidate > 1">
        <button
          :disabled="currentPageCandidate === 1"
          @click="currentPageCandidate--"
        >
          Prev
        </button>
        <span
          >Halaman {{ currentPageCandidate }} dari
          {{ totalPagesCandidate }}</span
        >
        <button
          :disabled="currentPageCandidate === totalPagesCandidate"
          @click="currentPageCandidate++"
        >
          Next
        </button>
      </div>
    </div>

    <!-- ======================== -->
    <!-- POPUP ALERT -->
    <!-- ======================== -->
    <div v-if="showAlert" class="alert-overlay">
      <div class="alert-box">
        <p>{{ alertMessage }}</p>
        <button @click="closeAlert">OK</button>
      </div>
    </div>

    <!-- ======================== -->
    <!-- POPUP KONFIRMASI DELETE -->
    <!-- ======================== -->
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
</template>

<script>
import axios from "axios";
import * as XLSX from "xlsx";

export default {
  name: "RequestsPage",
  data() {
    const user = JSON.parse(localStorage.getItem("user")) || {};
    return {
      requests: [],
      requestCandidates: [],
      searchQuery: "",
      searchQueryCandidate: "",
      token: user.token || "",
      userRole: user.role || "",
      perPage: 10,
      currentPage: 1,
      perPageCandidate: 10,
      currentPageCandidate: 1,
      alertMessage: "",
      showAlert: false,
      confirmMessage: "",
      showConfirm: false,
      confirmCallback: null,
    };
  },
  computed: {
    filteredRequests() {
      const q = this.searchQuery.toLowerCase();
      return this.requests.filter(
        (r) =>
          (r.role && r.role.toLowerCase().includes(q)) ||
          (r.company_name && r.company_name.toLowerCase().includes(q)) ||
          (r.location && r.location.toLowerCase().includes(q)),
      );
    },
    paginatedRequests() {
      const start = (this.currentPage - 1) * this.perPage;
      return this.filteredRequests.slice(start, start + this.perPage);
    },
    totalPages() {
      return Math.ceil(this.filteredRequests.length / this.perPage) || 1;
    },
    filteredRequestCandidates() {
      const q = this.searchQueryCandidate.toLowerCase();
      return this.requestCandidates.filter(
        (rc) =>
          rc.nama_kandidat?.toLowerCase().includes(q) ||
          rc.role_dibutuhkan?.toLowerCase().includes(q) ||
          rc.perusahaan?.toLowerCase().includes(q),
      );
    },
    paginatedRequestCandidates() {
      const start = (this.currentPageCandidate - 1) * this.perPageCandidate;
      return this.filteredRequestCandidates.slice(
        start,
        start + this.perPageCandidate,
      );
    },
    totalPagesCandidate() {
      return (
        Math.ceil(
          this.filteredRequestCandidates.length / this.perPageCandidate,
        ) || 1
      );
    },
  },
  watch: {
    searchQuery() {
      this.currentPage = 1;
    },
    searchQueryCandidate() {
      this.currentPageCandidate = 1;
    },
  },
  mounted() {
    this.getRequests();
    this.getRequestCandidates();
  },
  methods: {
    async getRequests() {
      try {
        const res = await axios.get("http://localhost:5000/requests", {
          headers: { Authorization: `Bearer ${this.token}` },
        });
        this.requests = res.data || [];
      } catch (err) {
        console.error(err);
        this.showCustomAlert("Gagal mengambil data request.");
      }
    },
    async getRequestCandidates() {
      try {
        const res = await axios.get(
          "http://localhost:5000/request_candidates",
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );
        this.requestCandidates = res.data || [];
      } catch (err) {
        console.error(err);
        this.showCustomAlert("Gagal mengambil data kandidat request.");
      }
    },
    goToAddRequest() {
      this.$router.push("/add-request");
    },
    goToEditRequest(id) {
      this.$router.push({ name: "EditRequest", params: { id } });
    },
    goToAddRequestCandidate() {
      this.$router.push("/add-request-candidate");
    },
    goToEditRequestCandidate(id) {
      this.$router.push({ name: "EditRequestCandidate", params: { id } });
    },
    openConfirmDeleteRequest(id) {
      this.showCustomConfirm("Yakin ingin menghapus request ini?", async () => {
        try {
          await axios.delete(`http://localhost:5000/requests/${id}`, {
            headers: { Authorization: `Bearer ${this.token}` },
          });
          this.showCustomAlert("Request berhasil dihapus!");
          this.getRequests();
        } catch (err) {
          console.error(err);
          this.showCustomAlert("Gagal menghapus request.");
        }
      });
    },
    openConfirmDeleteCandidate(id) {
      this.showCustomConfirm(
        "Yakin ingin menghapus kandidat request ini?",
        async () => {
          try {
            await axios.delete(
              `http://localhost:5000/request_candidates/${id}`,
              {
                headers: { Authorization: `Bearer ${this.token}` },
              },
            );
            this.showCustomAlert("Kandidat request berhasil dihapus!");
            this.getRequestCandidates();
          } catch (err) {
            console.error(err);
            this.showCustomAlert("Gagal menghapus kandidat request.");
          }
        },
      );
    },
    formatCurrency(value) {
      if (value === null || value === undefined) return "-";
      return new Intl.NumberFormat("id-ID", {
        style: "currency",
        currency: "IDR",
        maximumFractionDigits: 0,
      }).format(value || 0);
    },
    formatDate(dateStr) {
      if (!dateStr) return "-";
      const date = new Date(dateStr);
      if (isNaN(date.getTime())) return dateStr;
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
    exportRequestsToExcel() {
      const data = this.filteredRequests.map((req, index) => ({
        No: index + 1,
        "Role Dibutuhkan": req.role,
        Perusahaan: req.company_name,
        Durasi: req.duration,
        Kuantitas: req.quantity,
        "Maks. Gaji": req.max_salary,
        Lokasi: req.location,
        "Metode Kerja": req.work_method,
        "Jadwal Kerja": req.work_schedule,
        Level: req.level,
        "Tanggal Mulai": this.formatDate(req.est_start_date),
        Stage: req.current_stage,
        "Job Description": req.job_description,
      }));

      if (!data.length) {
        this.showCustomAlert("Tidak ada request untuk diekspor.");
        return;
      }

      this.downloadExcelFile(data, "requests.xlsx", "Requests");
    },
    exportRequestCandidatesToExcel() {
      const data = this.filteredRequestCandidates.map((rc, index) => ({
        No: index + 1,
        "Nama Kandidat": rc.nama_kandidat,
        "Role Dilamar": rc.role_dilamar,
        "Role Dibutuhkan": rc.role_dibutuhkan,
        Email: rc.email_kandidat,
        "No. Telp": rc.no_telp,
        Domisili: rc.domisili,
        Perusahaan: rc.perusahaan,
        "Lokasi Kerja": rc.lokasi_kerja,
        "Metode Kerja": rc.metode_kerja,
        "Jadwal Kerja": rc.jadwal_kerja,
        Level: rc.level,
        Durasi: rc.durasi,
        Kuantitas: rc.kuantitas,
        "Maks. Gaji": rc.maks_gaji,
        Stage: rc.stage,
        "Status Kandidat": rc.status_kandidat,
      }));

      if (!data.length) {
        this.showCustomAlert("Tidak ada kandidat request untuk diekspor.");
        return;
      }

      this.downloadExcelFile(
        data,
        "request_candidates.xlsx",
        "RequestCandidates",
      );
    },
    downloadExcelFile(data, fileName, sheetName) {
      const worksheet = XLSX.utils.json_to_sheet(data);
      const workbook = XLSX.utils.book_new();
      XLSX.utils.book_append_sheet(workbook, worksheet, sheetName);
      XLSX.writeFile(workbook, fileName);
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
  background: radial-gradient(
      circle at top left,
      rgba(79, 163, 220, 0.16),
      transparent 35%
    ),
    linear-gradient(180deg, #f6f8fb 0%, #ffffff 100%);
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 100px 0 40px;
  animation: pageFadeIn 0.6s ease;
}

.dashboard-container {
  width: 90%;
  max-width: 1200px;
  color: #2b363f;
  font-family: "Poppins", sans-serif;
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 20px;
  padding: 24px 28px;
  background: rgba(255, 255, 255, 0.84);
  border: 1px solid rgba(109, 120, 138, 0.14);
  border-radius: 22px;
  box-shadow: 0 18px 40px rgba(35, 62, 82, 0.08);
  backdrop-filter: blur(10px);
}

.dashboard-title {
  font-size: 32px;
  font-weight: 700;
  color: #1f3340;
  margin: 0;
}

.title-underline {
  width: 90px;
  height: 5px;
  background: linear-gradient(90deg, #4fa3dc, #2dd4bf);
  border-radius: 999px;
  margin-top: 10px;
  animation: expandLine 0.8s ease forwards;
}

.actions-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 18px 22px;
  border-radius: 20px;
  background: #ffffff;
  border: 1px solid rgba(109, 120, 138, 0.12);
  box-shadow: 0 12px 30px rgba(35, 62, 82, 0.06);
}

.search-input {
  width: 100%;
  max-width: 320px;
  padding: 12px 16px;
  border-radius: 14px;
  border: 1px solid #dce4ea;
  background: #f7fafc;
  font-size: 14px;
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: #4fa3dc;
  box-shadow: 0 0 0 6px rgba(79, 163, 220, 0.12);
  background: #ffffff;
}

.btn-add {
  background: linear-gradient(135deg, #4fa3dc, #2a5298);
  color: #fff;
  padding: 12px 18px;
  border-radius: 14px;
  font-weight: 700;
  cursor: pointer;
  border: none;
  box-shadow: 0 12px 25px rgba(79, 163, 220, 0.24);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.btn-add:hover {
  transform: translateY(-2px);
  box-shadow: 0 16px 30px rgba(79, 163, 220, 0.3);
}

.action-buttons {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-export {
  background: #ffffff;
  color: #2b363f;
  border: 1px solid #dce4ea;
  padding: 12px 18px;
  border-radius: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.3s ease, box-shadow 0.3s ease, background 0.3s ease;
}

.btn-export:hover {
  transform: translateY(-2px);
  background: #f4f8ff;
  box-shadow: 0 12px 22px rgba(79, 163, 220, 0.16);
}

.request-table,
.request-candidate-table {
  width: 100%;
  border-collapse: collapse;
  border-radius: 18px;
  overflow: hidden;
  background: #ffffff;
  box-shadow: 0 18px 45px rgba(35, 62, 82, 0.08);
  animation: fadeInUp 0.6s ease;
}

.request-table th,
.request-table td,
.request-candidate-table th,
.request-candidate-table td {
  padding: 14px 12px;
  text-align: center;
  border-bottom: 1px solid #eef2f5;
}

.request-table th,
.request-candidate-table th {
  background: linear-gradient(135deg, #4fa3dc, #2a5298);
  color: #ffffff;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.request-table tbody tr,
.request-candidate-table tbody tr {
  background: #ffffff;
  transition: transform 0.3s ease, background 0.3s ease, box-shadow 0.3s ease;
}

.request-table tbody tr:hover,
.request-candidate-table tbody tr:hover {
  background: #f2f8ff;
  transform: translateX(6px);
  box-shadow: 0 10px 18px rgba(79, 163, 220, 0.08);
}

.request-table tbody tr:nth-child(even),
.request-candidate-table tbody tr:nth-child(even) {
  background-color: #fbfcfe;
}

.text-center {
  text-align: center;
}

.sub-title {
  font-size: 24px;
  font-weight: 700;
  color: #1f3340;
  margin-top: 30px;
}

.table-scroll,
.table-scroll-request {
  width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
  border-radius: 18px;
}

.table-scroll::-webkit-scrollbar,
.table-scroll-request::-webkit-scrollbar {
  height: 8px;
}

.table-scroll::-webkit-scrollbar-thumb,
.table-scroll-request::-webkit-scrollbar-thumb {
  background-color: rgba(79, 163, 220, 0.35);
  border-radius: 10px;
}

.table-scroll::-webkit-scrollbar-track,
.table-scroll-request::-webkit-scrollbar-track {
  background-color: #edf2f7;
}

.request-candidate-table {
  min-width: 1300px;
}

.actions-cell {
  display: flex;
  justify-content: center;
  gap: 10px;
}

.btn-edit,
.btn-delete {
  padding: 8px 14px;
  border-radius: 12px;
  border: none;
  color: #ffffff;
  cursor: pointer;
  font-weight: 600;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.btn-edit {
  background: #2f8d4c;
  box-shadow: 0 10px 20px rgba(47, 141, 76, 0.18);
}

.btn-edit:hover {
  transform: translateY(-2px);
  box-shadow: 0 14px 26px rgba(47, 141, 76, 0.24);
}

.btn-delete {
  background: #d0504b;
  box-shadow: 0 10px 20px rgba(208, 80, 75, 0.18);
}

.btn-delete:hover {
  transform: translateY(-2px);
  box-shadow: 0 14px 26px rgba(208, 80, 75, 0.24);
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  margin-top: 10px;
}

.pagination button {
  padding: 10px 16px;
  border-radius: 12px;
  border: none;
  cursor: pointer;
  font-weight: 700;
  background: linear-gradient(135deg, #4fa3dc, #2a5298);
  color: #ffffff;
  transition: transform 0.3s ease, box-shadow 0.3s ease, opacity 0.3s ease;
}

.pagination button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 18px rgba(79, 163, 220, 0.24);
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.alert-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(12, 27, 42, 0.45);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  animation: fadeIn 0.35s ease;
}

.alert-box {
  background: #ffffff;
  padding: 28px 32px;
  border-radius: 20px;
  max-width: 380px;
  text-align: center;
  font-weight: 500;
  box-shadow: 0 18px 50px rgba(12, 27, 42, 0.14);
  border-top: 4px solid #4fa3dc;
}

.alert-box button,
.alert-actions button {
  margin-top: 18px;
  padding: 10px 18px;
  border: none;
  border-radius: 12px;
  background: #2a5298;
  color: #ffffff;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.alert-box button:hover,
.alert-actions button:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 22px rgba(42, 82, 152, 0.24);
}

.alert-actions {
  display: flex;
  justify-content: center;
  gap: 14px;
  margin-top: 18px;
}

.alert-actions button {
  min-width: 90px;
}

@keyframes pageFadeIn {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes expandLine {
  from {
    width: 0;
  }
  to {
    width: 90px;
  }
}
</style>
