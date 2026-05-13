  <template>
    <div class="dashboard-wrapper">
      <div class="dashboard-container">
        <div class="dashboard-header">
          <h1 class="dashboard-title">Aptitude Test</h1>
          <div class="title-underline"></div>
        </div>

        <div class="form-container">
          <form @submit.prevent="submitForm">
            <div class="form-group">
              <label>Nama Kandidat</label>
              <input v-model="form.candidate_name" readonly />
            </div>

            <div class="form-group">
              <label>Tanggal Tes</label>
              <input v-model="form.test_date" type="date" required />
            </div>

            <div class="form-group">
              <label>Kemampuan Wajib</label>
              <input v-model="form.must_have_skill" required />
            </div>

            <div class="form-group">
              <label>Motivasi</label>
              <select v-model="form.motivation" required>
                <option value="green_flag">Green Flag</option>
                <option value="red_flag">Red Flag</option>
              </select>
            </div>

            <div class="form-group">
              <label>Aptitude Score</label>
              <input v-model="form.aptitude_score" type="number" step="0.01" required />
            </div>

            <div class="form-group">
              <label>Lanjut?</label>
              <select v-model="form.continue_next" required>
                <option value="ya">Ya</option>
                <option value="tidak">Tidak</option>
              </select>
            </div>

            <div class="form-group">
              <label>Notes</label>
              <textarea v-model="form.notes" rows="3"></textarea>
            </div>

            <div class="form-actions">
              <button type="submit" class="btn-add">
                Simpan
              </button>
              <button type="button" class="btn-cancel" @click="goBack">
                Batal
              </button>
            </div>
          </form>
        </div>
        </div>
    </div>
  </template>

  <script>
  import axios from "axios";

  export default {
    name: "AptitudeTestForm",
    data() {
      const user = JSON.parse(localStorage.getItem("user")) || {};
      const selected = JSON.parse(localStorage.getItem("selectedCandidate")) || {};

      return {
        form: {
          request_candidate_id: selected.rc_id || "",
          candidate_name: selected.candidate_name || "",
          test_date: this.formatDate(selected.test_date),
          must_have_skill: selected.must_have_skill || "",
          motivation: selected.motivation || "",
          aptitude_score: selected.aptitude_score || "",
          continue_next: selected.continue_next || "",
          notes: selected.notes || "",
          aptitude_test_id: selected.aptitude_test_id || null,
        },
        token: user.token,
        // Status popup dihapus
      };
    },
    methods: {
      formatDate(dateStr) {
        if (!dateStr) return "";
        return dateStr.includes("T") ? dateStr.split("T")[0] : dateStr;
      },
      async submitForm() {
        try {
          const payload = {
            request_candidate_id: this.form.request_candidate_id,
            test_date: this.form.test_date,
            must_have_skill: this.form.must_have_skill,
            motivation: this.form.motivation,
            aptitude_score: this.form.aptitude_score,
            continue_next: this.form.continue_next,
            notes: this.form.notes,
          };

          await axios.post("http://localhost:5000/aptitude_tests", payload, {
            headers: { Authorization: `Bearer ${this.token}` },
          });

          // Langsung arahkan kembali ke Dashboard atau Daftar Test
          // User akan melihat notifikasi masuk di lonceng Dashboard secara otomatis
          this.$router.push("/dashboard"); 
        } catch (error) {
          console.error("Gagal menyimpan:", error);
          alert("Gagal menyimpan data. Silakan cek koneksi atau inputan Anda.");
        }
      },
      goBack() {
        this.$router.push("/aptitude-tests");
      },
    },
  };
  </script>

  <style scoped>
  /* CSS untuk popup dihapus agar file lebih bersih */
  .dashboard-wrapper {
    background: linear-gradient(180deg, #f9f3f3, #fff);
    min-height: 100vh;
    display: flex;
    justify-content: flex-start;
    align-items: flex-start;
    padding: 80px 60px;
    box-sizing: border-box;
  }
  .dashboard-container {
    width: 100%;
    max-width: 800px;
    color: #333;
    font-family: "Poppins", sans-serif;
    display: flex;
    flex-direction: column;
  }
  .dashboard-title {
    font-size: 32px;
    font-weight: 700;
    color: #7a3e3e;
  }
  .title-underline {
    width: 80px;
    height: 4px;
    background: #a26060;
    border-radius: 5px;
    margin-bottom: 25px;
  }
  .form-container {
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    padding: 25px;
    width: 100%;
    max-width: 600px;
  }
  .form-group {
    display: flex;
    flex-direction: column;
    margin-bottom: 15px;
  }
  label {
    font-weight: 600;
    color: #7a3e3e;
  }
  input, select, textarea {
    padding: 10px;
    border-radius: 8px;
    border: 1px solid #ccc;
  }
  .form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }
  .btn-add {
    background: #a26060;
    color: #fff;
    padding: 10px 16px;
    border-radius: 8px;
    border: none;
    cursor: pointer;
  }
  .btn-cancel {
    background: #ccc;
    padding: 10px 16px;
    border-radius: 8px;
    border: none;
    cursor: pointer;
  }
  </style>