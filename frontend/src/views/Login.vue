<template>
  <div class="background-container">
    <div class="login-container">
      <h1 class="text-center">Login</h1>
      <form class="login-form" @submit.prevent="handleLogin">
        <!-- Username -->
        <div class="form-group">
          <label for="username" class="form-label label-bold">Username</label>
          <input
            type="text"
            id="username"
            v-model="username"
            class="form-control input-large"
            placeholder="Masukkan username"
            required
          />
        </div>

        <!-- Password -->
        <div class="form-group">
          <label for="password" class="form-label label-bold">Password</label>
          <input
            type="password"
            id="password"
            v-model="password"
            class="form-control input-large"
            placeholder="Masukkan password"
            required
          />
        </div>

        <div v-if="error" class="error">{{ error }}</div>

        <!-- Tombol -->
        <button class="btn login-button" type="submit">Login</button>
      </form>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "LoginPage",
  data() {
    return {
      username: "",
      password: "",
      error: "",
    };
  },
  methods: {
    async handleLogin() {
      this.error = "";
      try {
        const response = await axios.post(
          "http://localhost:5000/login",
          {
            username: this.username,
            password: this.password,
          },
          { withCredentials: true },
        );

        const { token, user_id, role } = response.data;

        // Simpan token dan user_id untuk akses endpoint protected
        localStorage.setItem("user", JSON.stringify({ token, user_id, role }));
        localStorage.setItem("justLoggedIn", "true");

        // Redirect sesuai role
        if (role === "HCM") this.$router.push("/dashboard");
        else if (role === "AM") this.$router.push("/dashboard");
        else if (role === "Director") this.$router.push("/dashboard");
      } catch (err) {
        this.error = err.response?.data?.message || "Login gagal";
      }
    },
  },
};
</script>

<style scoped>
body,
html {
  margin: 0;
  padding: 0;
  height: 100%;
  width: 100%;
  overflow: auto;
  background: #e9f4fb;
}

.background-container {
  width: 100vw;
  height: 100vh;
  background-image: url("/public/assets/img/bg.jpg");
  background-size: cover;
  background-position: center;
  display: flex;
  justify-content: center;
  align-items: center;
  overflow: hidden;
  position: relative;
}

.background-container::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    180deg,
    rgba(16, 55, 101, 0.35),
    rgba(19, 127, 203, 0.25)
  );
  z-index: 1;
}

.background-container::after {
  content: "";
  position: absolute;
  inset: 0;
  background: radial-gradient(
      circle at top left,
      rgba(255, 255, 255, 0.22),
      transparent 28%
    ),
    radial-gradient(
      circle at bottom right,
      rgba(255, 255, 255, 0.18),
      transparent 22%
    );
  z-index: 1;
}

.background-container > * {
  position: relative;
  z-index: 2;
}

.login-container {
  max-width: 420px;
  width: 100%;
  padding: 36px 32px;
  background: rgba(255, 255, 255, 0.96);
  border-radius: 24px;
  box-shadow: 0 24px 80px rgba(18, 45, 79, 0.18);
  box-sizing: border-box;
  border: 1px solid rgba(31, 127, 202, 0.16);
  animation: floatIn 0.8s ease-out both;
}

.login-container::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: 24px;
  padding: 1px;
  background: linear-gradient(
    135deg,
    rgba(31, 127, 202, 0.22),
    rgba(24, 179, 199, 0.16)
  );
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: destination-out;
  mask-composite: exclude;
  pointer-events: none;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  color: #1f3d63;
  font-size: 0.95rem;
  font-weight: 700;
}

.input-large {
  height: 50px;
  font-size: 1rem;
  padding: 12px 14px;
  width: 100%;
  box-sizing: border-box;
  border-radius: 14px;
  border: 1px solid rgba(31, 127, 202, 0.22);
  background: #f7fbff;
  color: #1c324f;
  transition: border-color 0.25s ease, box-shadow 0.25s ease,
    transform 0.25s ease;
}

.input-large:focus {
  outline: none;
  border-color: #1f7fca;
  box-shadow: 0 0 0 4px rgba(31, 127, 202, 0.14);
  transform: translateY(-1px);
}

.login-button {
  background: linear-gradient(135deg, #1f7fca, #16c3d4) !important;
  color: #fff !important;
  padding: 14px 22px;
  border: none;
  width: 100%;
  font-size: 15px;
  border-radius: 16px;
  cursor: pointer;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
  align-self: stretch;
  font-weight: 700;
  box-shadow: 0 16px 26px rgba(27, 197, 194, 0.2);
}

.login-button:hover {
  background: linear-gradient(135deg, #1667b6, #0f9eb4) !important;
  transform: translateY(-2px);
  box-shadow: 0 20px 32px rgba(27, 197, 194, 0.26);
}

.error {
  color: #c62828;
  margin-top: 4px;
  font-size: 0.95rem;
  text-align: center;
}

h1 {
  font-weight: 800;
  margin-bottom: 16px;
  font-size: 30px;
  text-align: center;
  color: #102841;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

button {
  background-color: #1f7fca !important;
  color: #fff !important;
}

.login-container p a {
  color: #1f7fca;
  font-weight: bold;
}

.custom-swal-popup {
  font-size: 12px !important;
  padding: 10px !important;
  max-width: 280px !important;
}

.custom-swal-title {
  font-size: 14px !important;
  margin-bottom: 5px !important;
}

.custom-swal-text {
  font-size: 14px !important;
}

.custom-success-icon .swal2-success-line-tip,
.custom-success-icon .swal2-success-line-long,
.custom-success-icon .swal2-success-ring {
  border-color: #1f7fca !important;
}

.custom-success-icon .swal2-success-ring {
  border-width: 4px !important;
}

.custom-error-button {
  background-color: #1f7fca !important;
  color: #fff !important;
  font-size: 12px !important;
  padding: 5px 15px !important;
  border-radius: 4px !important;
  box-shadow: none !important;
  border: none !important;
}

@keyframes floatIn {
  from {
    opacity: 0;
    transform: translateY(30px) scale(0.96);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes pulseGlow {
  0%,
  100% {
    box-shadow: 0 16px 26px rgba(27, 197, 194, 0.18);
  }
  50% {
    box-shadow: 0 18px 32px rgba(27, 197, 194, 0.24);
  }
}
</style>
