<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-container">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="dashboard-title">Feedback Management</h1>
        <div class="title-underline"></div>
      </div>

      <!-- Search Bar -->
      <div class="actions-bar">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Cari kandidat..."
          class="search-input"
        />
      </div>

      <!-- ============================== -->
      <!-- FEEDBACK - BELUM DIREVIEW -->
      <!-- ============================== -->
      <p class="dashboard-subtitle">
        Kandidat Yang Siap Direview ({{ filteredBelumReview.length }})
      </p>
      <div class="table-scroll-wrapper">
        <table class="request-table">
          <thead>
            <tr>
              <th>No</th>
              <th>Candidate ID</th>
              <th>Nama</th>
              <th>Email</th>
              <th>Telepon</th>
              <th>Domisili</th>
              <th>Status</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(candidate, index) in filteredBelumReview"
              :key="candidate.candidate_id"
            >
              <td>{{ index + 1 }}</td>
              <td>{{ candidate.candidate_id }}</td>
              <td>{{ candidate.name }}</td>
              <td>{{ candidate.email || "-" }}</td>
              <td>{{ candidate.telepon || "-" }}</td>
              <td>{{ candidate.domisili || "-" }}</td>
              <td>
                <span :class="getStatusClass(candidate.status)">
                  {{ formatStatus(candidate.status) }}
                </span>
              </td>
              <td class="actions-cell">
                <button class="btn-edit" @click="goToAddFeedback(candidate)">
                  ➕ Review
                </button>
              </td>
            </tr>
            <tr v-if="filteredBelumReview.length === 0">
              <td colspan="8" class="text-center">
                Tidak ada kandidat yang siap direview.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <br />

      <!-- ============================================ -->
      <!-- FEEDBACK HISTORY - SUDAH DIREVIEW -->
      <!-- ============================================ -->
      <h2 class="dashboard-subtitle">
        Feedback Yang Sudah Diberikan ({{ filteredSudahReview.length }})
      </h2>
      <div class="table-scroll-wrapper">
        <table class="request-table">
          <thead>
            <tr>
              <th>No</th>
              <th>Candidate ID</th>
              <th>Nama</th>
              <th>Email</th>
              <th>Telepon</th>
              <th>Domisili</th>
              <th>Rating</th>
              <th>Komentar</th>
              <th>Tanggal</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(feedback, index) in filteredSudahReview"
              :key="feedback.id"
            >
              <td>{{ index + 1 }}</td>
              <td>{{ feedback.candidate_id }}</td>
              <td>{{ feedback.candidate_name }}</td>
              <td>{{ feedback.candidate_email || "-" }}</td>
              <td>{{ feedback.candidate_telepon || "-" }}</td>
              <td>{{ feedback.candidate_domisili || "-" }}</td>
              <td>
                <span class="rating-badge">⭐ {{ feedback.rating }}</span>
              </td>
              <td
                class="comment-cell"
                @click="showFeedbackDetail(feedback.id)"
                style="cursor: pointer"
              >
                {{ truncateComment(feedback.comment) }}
              </td>
              <td>{{ formatDate(feedback.created_at) }}</td>
              <td class="actions-cell">
                <button
                  @click="goToEditFeedback(feedback)"
                  class="btn-edit-small"
                >
                  ✏️ Edit
                </button>
                <button
                  @click="deleteFeedback(feedback.id)"
                  class="btn-delete-small"
                >
                  🗑️ Hapus
                </button>
              </td>
            </tr>
            <tr v-if="filteredSudahReview.length === 0">
              <td colspan="10" class="text-center">
                Belum ada feedback yang diberikan.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Feedback Detail Modal -->
      <div v-if="showDetailModal" class="modal-overlay">
        <div class="modal">
          <h3>Detail Feedback</h3>
          <div v-if="selectedFeedback" class="feedback-detail">
            <div class="detail-row">
              <strong>Candidate ID:</strong> {{ selectedFeedback.candidate.id }}
            </div>
            <div class="detail-row">
              <strong>Kandidat:</strong> {{ selectedFeedback.candidate.name }}
            </div>
            <div class="detail-row">
              <strong>Email:</strong>
              {{ selectedFeedback.candidate.email || "-" }}
            </div>
            <div class="detail-row">
              <strong>Telepon:</strong>
              {{ selectedFeedback.candidate.telepon || "-" }}
            </div>
            <div class="detail-row">
              <strong>Domisili:</strong>
              {{ selectedFeedback.candidate.domisili || "-" }}
            </div>
            <div class="detail-row">
              <strong>Status:</strong>
              {{ formatStatus(selectedFeedback.candidate.status) }}
            </div>
            <div class="detail-row">
              <strong>Rating:</strong> ⭐ {{ selectedFeedback.rating }}
            </div>
            <div class="detail-row">
              <strong>Komentar:</strong>
              <p class="comment-full">{{ selectedFeedback.comment }}</p>
            </div>
            <div class="detail-row">
              <strong>Diberikan oleh:</strong>
              {{ selectedFeedback.given_by.name }} ({{
                selectedFeedback.given_by.role
              }})
            </div>
            <div class="detail-row">
              <strong>Tanggal:</strong>
              {{ formatDate(selectedFeedback.created_at) }}
            </div>
          </div>
          <div class="modal-actions">
            <button @click="closeDetailModal" class="btn-close">Tutup</button>
          </div>
        </div>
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
</template>

<script>
import axios from "axios";

export default {
  name: "FeedbackList",
  data() {
    const user = JSON.parse(localStorage.getItem("user")) || {};
    return {
      candidates: [],
      feedbacks: [],
      searchQuery: "",
      token: user.token || "",

      showDetailModal: false,
      selectedFeedback: null,

      showAlert: false,
      alertMessage: "",
    };
  },
  computed: {
    filteredBelumReview() {
      const q = this.searchQuery.toLowerCase();
      return this.candidates.filter(
        (candidate) =>
          !candidate.already_feedback &&
          (candidate.name.toLowerCase().includes(q) ||
            candidate.candidate_id.toString().includes(q) ||
            (candidate.email && candidate.email.toLowerCase().includes(q)) ||
            (candidate.telepon &&
              candidate.telepon.toLowerCase().includes(q)) ||
            (candidate.domisili &&
              candidate.domisili.toLowerCase().includes(q)) ||
            candidate.status.toLowerCase().includes(q)),
      );
    },

    filteredSudahReview() {
      const q = this.searchQuery.toLowerCase();
      return this.feedbacks.filter(
        (feedback) =>
          (feedback.candidate_name &&
            feedback.candidate_name.toLowerCase().includes(q)) ||
          feedback.candidate_id.toString().includes(q) ||
          (feedback.candidate_email &&
            feedback.candidate_email.toLowerCase().includes(q)) ||
          (feedback.candidate_telepon &&
            feedback.candidate_telepon.toLowerCase().includes(q)) ||
          (feedback.candidate_domisili &&
            feedback.candidate_domisili.toLowerCase().includes(q)) ||
          (feedback.comment && feedback.comment.toLowerCase().includes(q)),
      );
    },
  },
  mounted() {
    this.loadData();
  },
  methods: {
    async loadData() {
      try {
        console.log("Loading feedback data...");

        // Load semua candidate untuk feedback (endpoint baru)
        const candidatesRes = await axios.get(
          "http://localhost:5000/candidates/for-feedback",
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );
        console.log("Candidates data:", candidatesRes.data);
        this.candidates = candidatesRes.data.data || [];

        // Load existing feedbacks
        const feedbacksRes = await axios.get(
          "http://localhost:5000/feedbacks",
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );
        console.log("Feedbacks data:", feedbacksRes.data);
        this.feedbacks = feedbacksRes.data.data || [];
      } catch (error) {
        console.error("Error loading data:", error);
        console.error("Error response:", error.response);
        this.showCustomAlert(
          "Gagal memuat data feedback: " +
            (error.response?.data?.message || error.message),
        );
      }
    },

    goToAddFeedback(candidate) {
      this.$router.push({
        name: "AddFeedback",
        params: { candidateId: candidate.candidate_id },
        query: {
          candidateName: candidate.name,
          candidateEmail: candidate.email,
          candidateTelepon: candidate.telepon,
          candidateDomisili: candidate.domisili,
          candidateStatus: candidate.status,
        },
      });
    },

    goToEditFeedback(feedback) {
      console.log("Navigating to edit feedback:", feedback);
      this.$router.push({
        name: "EditFeedback",
        params: { id: feedback.id },
      });
    },

    async showFeedbackDetail(feedbackId) {
      try {
        const res = await axios.get(
          `http://localhost:5000/feedbacks/${feedbackId}`,
          {
            headers: { Authorization: `Bearer ${this.token}` },
          },
        );
        this.selectedFeedback = res.data.data;
        this.showDetailModal = true;
      } catch (error) {
        console.error("Error loading feedback detail:", error);
        this.showCustomAlert(
          "Gagal memuat detail feedback: " +
            (error.response?.data?.message || error.message),
        );
      }
    },

    closeDetailModal() {
      this.showDetailModal = false;
      this.selectedFeedback = null;
    },

    async deleteFeedback(feedbackId) {
      if (!confirm("Apakah Anda yakin ingin menghapus feedback ini?")) {
        return;
      }

      try {
        await axios.delete(`http://localhost:5000/feedbacks/${feedbackId}`, {
          headers: { Authorization: `Bearer ${this.token}` },
        });

        this.showCustomAlert("Feedback berhasil dihapus!");
        await this.loadData();
      } catch (error) {
        console.error("Error deleting feedback:", error);
        this.showCustomAlert(
          "Gagal menghapus feedback: " +
            (error.response?.data?.message || error.message),
        );
      }
    },

    showCustomAlert(message) {
      this.alertMessage = message;
      this.showAlert = true;
    },

    closeAlert() {
      this.showAlert = false;
    },

    getStatusClass(status) {
      const statusMap = {
        Unconfirmed: "status-pending",
        Onboarding: "status-lulus",
        "Not Available": "status-tidak-lulus",
        ASAP: "status-pending",
        "Few Weeks": "status-pending",
        "1 Month Notice": "status-pending",
        "2 Month Notice": "status-pending",
      };
      return statusMap[status] || "status-pending";
    },

    formatStatus(status) {
      const statusMap = {
        Unconfirmed: "Belum Dikonfirmasi",
        Onboarding: "Onboarding",
        "Not Available": "Tidak Tersedia",
        ASAP: "ASAP",
        "Few Weeks": "Beberapa Minggu",
        "1 Month Notice": "1 Month Notice",
        "2 Month Notice": "2 Month Notice",
      };
      return statusMap[status] || status;
    },

    truncateComment(comment) {
      if (!comment) return "-";
      return comment.length > 50 ? comment.substring(0, 50) + "..." : comment;
    },

    formatDate(isoString) {
      if (!isoString) return "-";
      const date = new Date(isoString);
      return date.toLocaleDateString("id-ID", {
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
      });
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

.btn-edit,
.btn-edit-small,
.btn-delete-small {
  min-width: 110px;
  padding: 11px 14px;
  border: none;
  border-radius: 14px;
  color: #ffffff;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-edit {
  background: linear-gradient(135deg, #008a5d, #16bf95);
}

.btn-edit-small {
  background: linear-gradient(135deg, #f39c12, #e67e22);
  color: #ffffff;
}

.btn-delete-small {
  background: linear-gradient(135deg, #d6453d, #b33030);
}

.btn-edit:hover,
.btn-edit-small:hover,
.btn-delete-small:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 22px rgba(20, 46, 83, 0.12);
}

.modal-overlay,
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

.modal {
  width: 100%;
  max-width: 600px;
  padding: 30px 26px;
  border-radius: 24px;
  background: linear-gradient(180deg, #ffffff, #f6fbff);
  box-shadow: 0 24px 55px rgba(16, 37, 80, 0.18);
  text-align: center;
}

.modal h3 {
  margin: 0 0 12px;
  color: #1c3f6b;
  font-size: 20px;
}

.feedback-detail {
  text-align: left;
  margin: 20px 0;
}

.detail-row {
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #edf3f9;
}

.detail-row:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.comment-full {
  margin-top: 5px;
  padding: 10px;
  background: #f7fbff;
  border-radius: 8px;
  border-left: 4px solid #1f7fca;
}

.modal-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.btn-close {
  min-width: 120px;
  padding: 12px 16px;
  border-radius: 14px;
  border: none;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease;
  background: #1f7fca;
  color: #ffffff;
}

.btn-close:hover {
  transform: translateY(-1px);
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

.alert-box p {
  margin: 0 0 18px;
  color: #4c5f7b;
  line-height: 1.6;
}

.alert-box button {
  min-width: 120px;
  padding: 12px 16px;
  border-radius: 14px;
  border: none;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease;
  background: #1f7fca;
  color: #ffffff;
}

.alert-box button:hover {
  transform: translateY(-1px);
}

.status-lulus,
.status-tidak-lulus,
.status-pending {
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

.status-lulus {
  background: #1f8a46;
}

.status-tidak-lulus {
  background: #c42f2f;
}

.status-pending {
  background: #f39c12;
}

.rating-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  color: #ffffff;
  min-width: 80px;
  background: linear-gradient(135deg, #ffd700, #ffb347);
}

.comment-cell {
  max-width: 200px;
  text-align: left;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  cursor: pointer;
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
