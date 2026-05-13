<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <div class="dashboard-header">
        <div>
          <h1 class="dashboard-title">Dashboard</h1>
          <div class="title-underline"></div>
        </div>
        <div class="notification-wrapper">
          <button class="notif-btn" @click="toggleNotif">
            🔔
            <span v-if="unreadCount > 0" class="notif-count">{{
              unreadCount
            }}</span>
          </button>
          <div v-if="showNotif" class="notif-dropdown">
            <h4>Notifikasi</h4>
            <div v-if="notifications.length === 0">Tidak ada notifikasi</div>
            <div
              v-for="n in notifications"
              :key="n.id"
              :class="['notif-item', { unread: n.is_read == 0 }]"
            >
              <p>
                <b>{{ n.title }}</b>
              </p>
              <p>{{ n.message }}</p>
            </div>
          </div>
          <div v-if="showPopup" class="popup-overlay">
            <div class="popup-box">
              <button class="popup-close" @click="showPopup = false">×</button>
              <div class="popup-header">
                <div class="popup-icon">🔔</div>
                <div>
                  <h3>Notifikasi Baru</h3>
                  <p class="popup-subtitle">
                    Anda memiliki update terbaru dari proses rekrutmen.
                  </p>
                </div>
              </div>
              <div class="popup-content">{{ popupMessage }}</div>
              <button @click="showPopup = false" class="popup-btn">
                Tutup
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="summary-cards">
        <div class="card" v-for="(item, i) in summaryItems" :key="i">
          <div class="card-content">
            <div class="card-icon"><i :class="item.icon"></i></div>
            <div class="card-info">
              <h3>{{ item.title }}</h3>
              <p class="card-value">{{ item.value }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="section">
        <div class="section-header">
          <h2>Active Requests Overview</h2>
        </div>
        <input
          type="text"
          v-model="searchRequests"
          class="requests-search"
          placeholder="Search requests..."
        />
        <div class="table-scroll-wrapper">
          <table class="request-table">
            <thead>
              <tr>
                <th>Role</th>
                <th>Company</th>
                <th>Max Salary</th>
                <th>Qty Required</th>
                <th>Status (Onboarded/Total)</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in paginatedRequests" :key="r.id">
                <td>{{ r.role }}</td>
                <td>{{ r.company_name || "—" }}</td>
                <td>{{ r.max_salary || "—" }}</td>
                <td>{{ r.quantity }}</td>
                <td>{{ rStatus(r.id) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-if="requestsTotalPages > 1" class="pagination">
          <button @click="prevRequestsPage" :disabled="requestsPage === 1">
            Prev
          </button>
          <span>Page {{ requestsPage }} of {{ requestsTotalPages }}</span>
          <button
            @click="nextRequestsPage"
            :disabled="requestsPage === requestsTotalPages"
          >
            Next
          </button>
        </div>
      </div>

      <div class="section schedule-section">
        <h2>This week's assessment schedule</h2>
        <div v-if="upcomingWeekSchedules.length > 0" class="calendar-container">
          <div
            v-for="s in upcomingWeekSchedules"
            :key="s.request_candidate_id"
            class="calendar-card"
            :class="getWarningClass(s.schedule_datetime)"
          >
            <div class="calendar-date">
              <div class="calendar-day">
                {{ new Date(s.schedule_datetime).getDate() }}
              </div>
              <div class="calendar-month">
                {{
                  new Date(s.schedule_datetime).toLocaleString("default", {
                    month: "short",
                  })
                }}
              </div>
            </div>
            <div class="calendar-info">
              <span
                v-if="
                  getWarningClass(s.schedule_datetime) === 'calendar-danger'
                "
                class="badge-today"
                >TODAY</span
              >
              <h4 class="stage">{{ s.stage }}</h4>
              <p class="candidate-name">
                <i class="fa fa-user"></i> {{ s.candidate_name }}
              </p>
            </div>
          </div>
        </div>
        <p v-else class="no-schedule">
          There are no assessments scheduled for this week.
        </p>
      </div>

      <div class="section">
        <h2>Test Phases Data</h2>
        <div class="phase-header">
          <div class="phase-buttons">
            <button
              v-for="(phase, index) in [
                'Aptitude',
                'Technical',
                'Professional',
              ]"
              :key="index"
              @click="changePhase(phase)"
              :class="{ active: activePhase === phase }"
            >
              {{ phase }}
            </button>
          </div>
          <input
            type="text"
            v-model="searchPhase"
            class="phase-search"
            placeholder="Search phases..."
          />
        </div>
        <div v-if="paginatedData.length" class="table-scroll-wrapper">
          <table class="request-table">
            <thead>
              <tr>
                <th>No</th>
                <th>Nama Kandidat</th>
                <th>Role Dilamar</th>
                <th>Perusahaan</th>
                <th>Tanggal Tes</th>
                <th v-for="key in dynamicColumnsFiltered" :key="key">
                  {{ readableColumnName(key) }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, i) in paginatedData" :key="i">
                <td>{{ (currentPage - 1) * itemsPerPage + i + 1 }}</td>
                <td>{{ row.candidate_name || "—" }}</td>
                <td>{{ row.applied_role || "—" }}</td>
                <td>{{ row.company_name || "—" }}</td>
                <td>{{ formatCellValue("test_date", row.test_date) }}</td>
                <td v-for="key in dynamicColumnsFiltered" :key="key">
                  <span
                    v-if="getCellClass(key, row[key])"
                    :class="['status-badge', getCellClass(key, row[key])]"
                    >{{ formatCellValue(key, row[key]) }}</span
                  >
                  <span v-else>{{ formatCellValue(key, row[key]) }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-if="totalPages > 1" class="pagination">
          <button @click="prevPage" :disabled="currentPage === 1">Prev</button>
          <span>Page {{ currentPage }} of {{ totalPages }}</span>
          <button @click="nextPage" :disabled="currentPage === totalPages">
            Next
          </button>
        </div>
        <p v-else-if="!activePhaseData.length" class="no-schedule">
          No data available for this phase.
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "DashboardPage",
  data() {
    return {
      requests: [],
      candidates: [],
      todaysSchedule: [],
      dashboardData: {},
      activePhase: "Aptitude",
      currentPage: 1,
      itemsPerPage: 10,
      // pagination for requests table
      requestsPage: 1,
      requestsPerPage: 8,
      // search states
      searchRequests: "",
      searchPhase: "",
      notifications: [],
      showNotif: false,
      showPopup: false,
      popupMessage: "",
    };
  },

  computed: {
    unreadNotifications() {
      if (!this.notifications) return [];
      return this.notifications.filter((n) => n.is_read == 0);
    },

    unreadCount() {
      return this.unreadNotifications.length;
    },

    summaryItems() {
      const onboarded = this.candidates.filter(
        (c) => c.status === "Onboarding",
      ).length;
      const total = this.candidates.length;
      const avgConversion = total ? Math.round((onboarded / total) * 100) : 0;

      return [
        {
          title: "Active Requests",
          value: this.requests.length,
          icon: "fa fa-briefcase",
        },
        { title: "Total Candidates", value: total, icon: "fa fa-users" },
        {
          title: "Positions Filled",
          value: onboarded,
          icon: "fa fa-check-circle",
        },
        {
          title: "Avg Conversion",
          value: `${avgConversion}%`,
          icon: "fa fa-area-chart",
        },
      ];
    },

    // ---------------------
    // REQUESTS: frontend FAST filter (searchRequests)
    // ---------------------
    normalizedRequests() {
      // ensure default structure if API returns non-array
      return Array.isArray(this.requests) ? this.requests : [];
    },

    filteredRequests() {
      if (!this.searchRequests) return this.normalizedRequests;
      const q = this.searchRequests.toLowerCase();
      return this.normalizedRequests.filter((row) =>
        Object.values(row).some(
          (val) =>
            val !== null &&
            val !== undefined &&
            String(val).toLowerCase().includes(q),
        ),
      );
    },

    requestsTotalPages() {
      return (
        Math.ceil(this.filteredRequests.length / this.requestsPerPage) || 1
      );
    },

    paginatedRequests() {
      const start = (this.requestsPage - 1) * this.requestsPerPage;
      return this.filteredRequests.slice(start, start + this.requestsPerPage);
    },

    // ---------------------
    // PHASES: original phase data (from dashboardData)
    // We'll create filtered versions based on searchPhase (global across phases)
    // ---------------------
    rawAptitude() {
      return this.dashboardData.aptitude_phase || [];
    },
    rawTechnical() {
      return this.dashboardData.technical_phase || [];
    },
    rawProfessional() {
      return this.dashboardData.professional_phase || [];
    },

    // helper: filtered arrays per-phase using searchPhase (case-insensitive)
    filteredAptitude() {
      return this._filterRowsByQuery(this.rawAptitude, this.searchPhase);
    },
    filteredTechnical() {
      return this._filterRowsByQuery(this.rawTechnical, this.searchPhase);
    },
    filteredProfessional() {
      return this._filterRowsByQuery(this.rawProfessional, this.searchPhase);
    },

    // activePhaseData returns filtered data for the currently active phase
    activePhaseData() {
      switch (this.activePhase) {
        case "Aptitude":
          return this.filteredAptitude;
        case "Technical":
          return this.filteredTechnical;
        case "Professional":
          return this.filteredProfessional;
        default:
          return [];
      }
    },

    // dynamicColumnsFiltered logic remains same: infer extra columns from activePhaseData
    filteredColumns() {
      if (!this.activePhaseData.length) return [];

      const hidden = [
        "id",
        "aptitude_test_id",
        "technical_test_id",
        "professional_test_id",
        "candidate_id",
        "rc_id",
        "request_id",
        "applied_role",
        "requested_role",
        "candidate_email",
        "no_telp",
        "domisili",
        "company_name",
        "location",
        "work_method",
        "work_schedule",
        "level",
        "test_date",
        "request_candidate_id",
      ];

      return Object.keys(this.activePhaseData[0]).filter(
        (key) => !hidden.includes(key) && key !== "candidate_name",
      );
    },

    dynamicColumnsFiltered() {
      return this.filteredColumns;
    },

    totalPages() {
      return Math.ceil(this.activePhaseData.length / this.itemsPerPage) || 1;
    },

    paginatedData() {
      const start = (this.currentPage - 1) * this.itemsPerPage;
      return this.activePhaseData.slice(start, start + this.itemsPerPage);
    },

    // =========================
    // SCHEDULE 7 HARI KE DEPAN
    // =========================
   upcomingWeekSchedules() {
      const now = new Date().setHours(0,0,0,0);
      const sevenDaysLater = now + (7 * 24 * 60 * 60 * 1000);
      return (this.todaysSchedule || []).filter(s => {
        const time = new Date(s.schedule_datetime).getTime();
        return time >= now && time <= sevenDaysLater;
      });
    }
  
  },

  async created() {
    const user = JSON.parse(localStorage.getItem("user"));
    const token = user?.token;
    const headers = { Authorization: `Bearer ${token}` };

    try {
      const dashboardRes = await axios.get("http://localhost:5000/dashboard", {
        headers,
      });
      this.dashboardData = dashboardRes.data;

      const [reqRes, candRes] = await Promise.all([
        axios.get("http://localhost:5000/requests", { headers }),
        axios.get("http://localhost:5000/candidates", { headers }),
      ]);

      this.requests = reqRes.data;
      this.candidates = candRes.data;

      this.todaysSchedule = this.dashboardData.todays_schedule || [];
    } catch (e) {
      console.error(e);
    }
  },

  async mounted() {
    await this.getNotifications();
  },

  methods: {
    // FUNGSI NOTIFIKASI (WAJIB ADA AGAR BISA DIKLIK)
    // ==============================
    // 🔔 AMBIL NOTIF DARI BACKEND
    // ==============================
    async getNotifications() {
      try {
        const user = JSON.parse(localStorage.getItem("user"));
        const token = user?.token;

        const res = await axios.get("http://localhost:5000/notifications", {
          headers: { Authorization: `Bearer ${token}` },
        });

        this.notifications = res.data;

        // 🔥 POPUP (TANPA MARK AS READ)
        if (this.unreadCount > 0) {
          this.showPopupNotif();
        }
      } catch (err) {
        console.error(err);
      }
    },

    // 🔥 POPUP NOTIF (TIDAK MENGUBAH STATUS)
    showPopupNotif() {
      let message = "🔔 Notifikasi Baru:\n\n";

      this.unreadNotifications.forEach((n) => {
        message += `• ${n.title} - ${n.message}\n`;
      });

      this.popupMessage = message;
      this.showPopup = true;
    },

    // 🔔 TOGGLE DROPDOWN
    async toggleNotif() {
      this.showNotif = !this.showNotif;

      // ✅ BARU DIANGGAP TERBACA SAAT DIKLIK
      if (this.showNotif && this.unreadCount > 0) {
        await this.markAllAsRead();
      }
    },

    // ✅ MARK SEMUA SEBAGAI READ
    async markAllAsRead() {
      try {
        const user = JSON.parse(localStorage.getItem("user"));
        const token = user?.token;

        await axios.post(
          "http://localhost:5000/notifications/read",
          {},
          {
            headers: { Authorization: `Bearer ${token}` },
          },
        );

        // update lokal
        this.notifications = this.notifications.map((n) => ({
          ...n,
          is_read: 1,
        }));

        console.log("Semua notifikasi sudah dibaca");
      } catch (e) {
        console.error("Gagal update status notifikasi:", e);
      }
    },

    // CEK APAKAH SCHEDULE SUDAH <= 3 HARI
    isNearSchedule(date) {
      const today = new Date();
      const schedule = new Date(date);
      today.setHours(0, 0, 0, 0);
      schedule.setHours(0, 0, 0, 0);
      const diffTime = schedule.getTime() - today.getTime();
      const diffDays = diffTime / (1000 * 60 * 60 * 24);
      return diffDays >= 0 && diffDays <= 3;
    },

    getWarningClass(date) {
      const today = new Date();
      const schedule = new Date(date);
      today.setHours(0, 0, 0, 0);
      schedule.setHours(0, 0, 0, 0);
      const diffDays = (schedule - today) / (1000 * 60 * 60 * 24);
      if (diffDays === 0) return "calendar-danger";
      if (diffDays <= 2 && diffDays > 0) return "calendar-warning";
      if (diffDays === 3) return "calendar-alert";
      return "";
    },

    changePhase(phase) {
      this.activePhase = phase;
      this.currentPage = 1;
    },

    nextPage() {
      if (this.currentPage < this.totalPages) this.currentPage++;
    },

    prevPage() {
      if (this.currentPage > 1) this.currentPage--;
    },

    nextRequestsPage() {
      if (this.requestsPage < this.requestsTotalPages) this.requestsPage++;
    },

    prevRequestsPage() {
      if (this.requestsPage > 1) this.requestsPage--;
    },

    _filterRowsByQuery(rows, query) {
      if (!Array.isArray(rows)) return [];
      if (!query) return rows;
      const q = String(query).toLowerCase();
      return rows.filter((row) =>
        Object.values(row).some(
          (val) =>
            val !== null &&
            val !== undefined &&
            String(val).toLowerCase().includes(q),
        ),
      );
    },

    rStatus(requestId) {
      const role = this.requests.find((r) => r.id === requestId)?.role;
      const related = this.candidates.filter((c) => c.applied_role === role);
      const onboarded = related.filter((c) => c.status === "Onboarding").length;
      return `${onboarded}/${related.length}`;
    },

    readableColumnName(key) {
      const map = {
        company_name: "Perusahaan",
        must_have_skill: "Kemampuan Wajib",
        request_candidate_id: "Request Candidate ID",
        test_date: "Tanggal Tes",
        motivation: "Motivasi",
        continue_next: "Lanjut?",
        final_result: "Hasil Akhir",
        no_telp: "HP/Telp",
        domisili: "Domisili",
        domain12_score: "Domain 1 & 2 Score",
        test_created_at: "Candidate Created At",
      };
      return (
        map[key] ||
        key.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase())
      );
    },

    formatCellValue(key, value) {
      if (!value) return "—";
      const dateKeys = [
        "test_date",
        "schedule_datetime",
        "created_at",
        "updated_at",
        "aptitude_date",
        "technical_date",
        "professional_date",
      ];
      if (dateKeys.includes(key)) {
        const d = new Date(value);
        if (!isNaN(d))
          return d.toLocaleDateString("id-ID", {
            day: "2-digit",
            month: "short",
            year: "numeric",
          });
      }
      return value;
    },

    getCellClass(key, value) {
      const val = String(value).toLowerCase();
      if (key === "motivation") {
        if (val === "green_flag") return "cell-green";
        if (val === "red_flag") return "cell-red";
      }
      if (key === "continue_next") {
        if (val === "ya") return "cell-green";
        if (val === "tidak") return "cell-red";
      }
      if (key === "final_result") {
        if (val === "lulus") return "cell-green";
        if (val.includes("tidak")) return "cell-red";
      }
      return "";
    },
  },
};
</script>

<style scoped>
/* ===== DASHBOARD WRAPPER ===== */
.dashboard-wrapper {
  background: linear-gradient(135deg, #b2d4ec 0%, #ffffff 100%);
  min-height: 100vh;
  display: flex;
  justify-content: center;
  padding: 90px 20px;
  box-sizing: border-box;
}

/* ===== DASHBOARD CONTAINER ===== */
.dashboard-container {
  width: 100%;
  max-width: 1200px;
  color: #333;
  font-family: "Poppins", sans-serif;
  display: flex;
  flex-direction: column;
  gap: 40px;
}

/* ===== HEADER ===== */
.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  text-align: left;
  position: relative;
  z-index: 10;
}

.dashboard-title {
  font-size: 36px;
  font-weight: 700;
  color: #151414;
  margin-bottom: 8px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.title-underline {
  width: 100px;
  height: 5px;
  background: linear-gradient(90deg, #4fa3dc, #2dd4bf);
  border-radius: 5px;
}

/* ===== NOTIFICATION STYLES ===== */
.notification-wrapper {
  position: relative;
  overflow: visible;
  z-index: 1000;
}

.notif-btn {
  width: 55px;
  height: 55px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(45deg, #4fa3dc, #2dd4bf);
  color: white;
  font-size: 24px;
  cursor: pointer;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4);
}

.notif-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 20px rgba(255, 107, 107, 0.6);
}

.notif-count {
  position: absolute;
  top: -5px;
  right: -5px;
  background: #ff4757;
  color: white;
  font-size: 12px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  border: 2px solid #fff;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
  }
}

.notif-dropdown {
  position: absolute;
  top: 70px;
  right: 0;
  width: 320px;
  background: #fff;
  border-radius: 15px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  padding: 20px;
  z-index: 9999;
  border: 1px solid #eee;
}

.notif-dropdown h4 {
  margin: 0 0 15px 0;
  color: #333;
  font-size: 18px;
  border-bottom: 2px solid #f0f0f0;
  padding-bottom: 10px;
}

.notif-item {
  padding: 10px 0;
  border-bottom: 1px solid #f5f5f5;
}

.notif-item.unread {
  background: #fff3cd;
  border-radius: 8px;
  padding: 10px;
  margin-bottom: 5px;
}

.notif-item p {
  margin: 5px 0;
  font-size: 14px;
}

/* ===== POPUP ===== */
.popup-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
}

.popup-box {
  background: #fff;
  border-radius: 15px;
  padding: 25px;
  max-width: 400px;
  width: 90%;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.popup-close {
  position: absolute;
  top: 10px;
  right: 15px;
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #666;
}

.popup-header {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.popup-icon {
  font-size: 40px;
  margin-right: 15px;
}

.popup-header h3 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.popup-subtitle {
  margin: 5px 0 0 0;
  font-size: 14px;
  color: #666;
}

.popup-content {
  margin-bottom: 20px;
  font-size: 14px;
  line-height: 1.5;
}

.popup-btn {
  background: linear-gradient(45deg, #4fa3dc, #2a5298);
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: 0.3s;
}

.popup-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

/* ===== SUMMARY CARDS ===== */
.summary-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 30px;
}

.card {
  background: linear-gradient(135deg, #fff 0%, #f8f9fa 100%);
  border-radius: 20px;
  padding: 25px;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border: 1px solid #e9ecef;
  transition: all 0.4s ease;
  position: relative;
  overflow: hidden;
}

.card::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 4px;
  background: linear-gradient(90deg, #4fa3dc, #2dd4bf);
}

.card:hover {
  transform: translateY(-10px) scale(1.02);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
}

.card-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.card-icon {
  background: linear-gradient(45deg, #4fa3dc, #2a5298);
  color: #fff;
  border-radius: 50%;
  width: 65px;
  height: 65px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  box-shadow: 0 5px 15px rgba(79, 163, 220, 0.4);
}

.card-info h3 {
  font-size: 16px;
  color: #495057;
  margin: 0;
  font-weight: 600;
}

.card-value {
  font-size: 28px;
  font-weight: 700;
  color: #343a40;
  margin: 5px 0 0 0;
}

/* ===== SECTIONS ===== */
.section {
  background: #fff;
  border-radius: 20px;
  padding: 30px;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border: 1px solid #e9ecef;
}

.section h2 {
  font-size: 24px;
  font-weight: 700;
  color: #495057;
  border-left: 5px solid #4fa3dc;
  padding-left: 15px;
  margin-bottom: 25px;
}

/* ===== INPUTS ===== */
.requests-search,
.phase-search {
  padding: 12px 16px;
  border: 2px solid #dee2e6;
  border-radius: 10px;
  width: 250px;
  font-size: 14px;
  outline: none;
  transition: all 0.3s ease;
  background: #f8f9fa;
}

.requests-search:focus,
.phase-search:focus {
  border-color: #4fa3dc;
  box-shadow: 0 0 8px rgba(79, 163, 220, 0.3);
  background: #fff;
}

/* ===== TABLES ===== */
.table-scroll-wrapper {
  width: 100%;
  overflow-x: auto;
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
}

.request-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 15px;
  border-radius: 10px;
  overflow: hidden;
}

.request-table thead th {
  background: linear-gradient(45deg, #4fa3dc, #2a5298);
  color: #fff;
  text-align: center;
  padding: 15px;
  font-weight: 600;
  font-size: 14px;
}

.request-table tbody tr {
  background: #fff;
  border-bottom: 1px solid #dee2e6;
  transition: background 0.3s;
}

.request-table tbody tr:hover {
  background: #f8f9ff;
  transform: scale(1.01);
}

.request-table td {
  padding: 15px;
  text-align: center;
  font-size: 14px;
}

/* ===== CELL COLORS ===== */
.status-badge.cell-green {
  color: #28a745;
  font-weight: 600;
  background: #d4edda;
  padding: 4px 8px;
  border-radius: 6px;
}

.status-badge.cell-red {
  color: #dc3545;
  font-weight: 600;
  background: #f8d7da;
  padding: 4px 8px;
  border-radius: 6px;
}

/* ===== PAGINATION ===== */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 15px;
  margin-top: 20px;
}

.pagination button {
  background: linear-gradient(45deg, #4fa3dc, #ecedf0);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
}

.pagination button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.pagination button:disabled {
  background: #6c757d;
  cursor: not-allowed;
  opacity: 0.6;
}

.pagination span {
  font-weight: 600;
  color: #495057;
}

/* ===== CALENDAR ===== */
.calendar-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 25px;
  margin-top: 25px;
}

.calendar-card {
  display: flex;
  align-items: center;
  background: #fff;
  border-radius: 15px;
  padding: 20px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
  border: 1px solid #e9ecef;
  transition: all 0.4s ease;
  position: relative;
}

.calendar-card:hover {
  transform: translateY(-5px) scale(1.02);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
}

.calendar-card.calendar-warning {
  border-left: 5px solid #ffc107;
}

.calendar-card.calendar-danger {
  border-left: 5px solid #dc3545;
  animation: shake 0.5s;
}

@keyframes shake {
  0%,
  100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-5px);
  }
  75% {
    transform: translateX(5px);
  }
}

.calendar-date {
  background: linear-gradient(45deg, #4fa3dc, #f4f5f7);
  color: #fff;
  border-radius: 12px;
  width: 75px;
  height: 75px;
  text-align: center;
  display: flex;
  flex-direction: column;
  justify-content: center;
  margin-right: 20px;
  box-shadow: 0 4px 15px rgba(79, 163, 220, 0.4);
}

.calendar-day {
  font-size: 24px;
  font-weight: 700;
}

.calendar-month {
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.stage {
  font-size: 18px;
  font-weight: 700;
  color: #495057;
  margin-bottom: 8px;
}

.candidate-name {
  font-size: 15px;
  color: #6c757d;
}

.candidate-name i {
  color: #4fa3dc;
  margin-right: 8px;
}

.badge-today {
  background: #dc3545;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  position: absolute;
  top: 10px;
  right: 10px;
}

/* ===== PHASE BUTTONS ===== */
.phase-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.phase-buttons {
  display: flex;
  gap: 12px;
}

.phase-buttons button {
  background: #e9ecef;
  color: #495057;
  border: 2px solid #dee2e6;
  padding: 10px 18px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-weight: 600;
}

.phase-buttons button:hover {
  background: #dee2e6;
  transform: translateY(-2px);
}

.phase-buttons button.active {
  background: linear-gradient(45deg, #4fa3dc, #2a5298);
  color: white;
  border-color: #4fa3dc;
  box-shadow: 0 4px 15px rgba(79, 163, 220, 0.4);
}

/* ===== NO DATA ===== */
.no-schedule {
  text-align: center;
  color: #6c757d;
  margin-top: 30px;
  font-size: 16px;
  font-style: italic;
}
</style>
