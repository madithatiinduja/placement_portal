const API_BASE = 'http://localhost:5000/api';

export default {
  name: 'App',
  template: `
    <div class="min-vh-100 bg-light">
      <nav class="navbar navbar-expand-lg navbar-dark bg-primary" v-if="token">
        <div class="container">
          <span class="navbar-brand">Placement Portal</span>
          <span class="text-white me-3">{{ user && (user.full_name || user.username) }}</span>
          <button class="btn btn-outline-light btn-sm" @click="logout">Logout</button>
        </div>
      </nav>
      <main class="container py-4">
        <template v-if="!token">
          <LoginRegister @login="onLogin" @register-student="onRegisterStudent" @register-company="onRegisterCompany" />
        </template>
        <template v-else>
          <AdminDashboard v-if="user && user.role === 'admin'" :user="user" />
          <CompanyDashboard v-else-if="user && user.role === 'company'" :user="user" />
          <StudentDashboard v-else-if="user && user.role === 'student'" :user="user" />
          <div v-else>Loading...</div>
        </template>
      </main>
    </div>
  `,
  data() {
    return {
      token: localStorage.getItem('token') || '',
      user: null,
    };
  },
  async mounted() {
    if (this.token) await this.fetchUser();
  },
  methods: {
    async fetchUser() {
      try {
        const r = await fetch(API_BASE + '/auth/me', { headers: { Authorization: 'Bearer ' + this.token } });
        if (r.ok) this.user = await r.json();
        else this.logout();
      } catch (_) { this.logout(); }
    },
    onLogin(payload) {
      this.token = payload.token;
      this.user = payload.user;
      localStorage.setItem('token', this.token);
    },
    async onRegisterStudent(payload) {
      this.token = payload.token;
      this.user = payload.user;
      localStorage.setItem('token', this.token);
    },
    async onRegisterCompany(payload) {
      this.token = payload.token;
      this.user = payload.user;
      localStorage.setItem('token', this.token);
    },
    logout() {
      this.token = '';
      this.user = null;
      localStorage.removeItem('token');
    },
  },
  components: {
    LoginRegister: window.LoginRegister,
    AdminDashboard: window.AdminDashboard,
    CompanyDashboard: window.CompanyDashboard,
    StudentDashboard: window.StudentDashboard,
  },
};
