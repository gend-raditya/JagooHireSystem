<template>
  <div class="landing">
    <!-- HERO SECTION -->
    <section class="hero">
      <div class="hero-content">
        <h1>Jagoo Hire System</h1>

        <p class="subtitle">
          Sistem Manajemen Rekrutmen untuk mempermudah proses seleksi kandidat
          secara cepat, terstruktur, dan efisien.
        </p>

       <button class="btn-primary" @click="goAddCandidate">
  Tambah Kandidat
</button>

      </div>
    </section>

    <!-- FEATURES SECTION -->
    <section class="features">
      <h2>Fitur Utama</h2>

      <div class="feature-list">
        <div class="card">
          <h3>Manajemen Kandidat</h3>
          <p>Kelola data kandidat secara terpusat dan terorganisir.</p>
        </div>

        <div class="card">
          <h3>Proses Seleksi</h3>
          <p>
            Penilaian Aptitude, Technical, dan Professional secara sistematis.
          </p>
        </div>

        <div class="card">
          <h3>Audit & Monitoring</h3>
          <p>Melacak aktivitas sistem untuk transparansi dan keamanan.</p>
        </div>
      </div>
    </section>
  </div>
</template>
<script>
export default {
  name: "LandingPage",
  methods: {
    goAddCandidate() {
      this.$router.push("/add-candidate");
    },
  },
};
</script>

<style scoped>
.landing {
  font-family: Arial, sans-serif;
}

/* HERO FULL IMAGE */
.hero {
  height: 100vh;
  background: url("@/assets/landing.jpeg") center center / cover no-repeat;
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
}

/* Overlay biar teks kebaca */
.hero::before {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.35);
}

/* Content di tengah meja */
.hero-content {
  position: relative;
 
  text-align: center;
  color: white;
  max-width: 600px;
  padding: 30px;
  background: rgba(0, 0, 0, 0.35);
  border-radius: 12px;
  backdrop-filter: blur(4px);
}

.hero-content h1 {
  font-size: 48px;
  margin-bottom: 15px;
}

.subtitle {
  font-size: 18px;
  margin-bottom: 25px;
  line-height: 1.6;
}

.btn-primary {
  padding: 14px 30px;
  background-color: #1e8e6e;
  color: white;
  font-size: 16px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s;
}

.btn-primary:hover {
  background-color: #166e55;
}

/* FEATURES */
.features {
  padding: 60px 20px;
  background: white;
  text-align: center;
}

.features h2 {
  margin-bottom: 40px;
  font-size: 32px;
}

.feature-list {
  display: flex;
  justify-content: center;
  gap: 25px;
  flex-wrap: wrap;
}

.card {
  background: #f8f9fa;
  padding: 25px;
  width: 280px;
  border-radius: 10px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.05);
  transition: 0.3s;
}

.card:hover {
  transform: translateY(-5px);
}
</style>
