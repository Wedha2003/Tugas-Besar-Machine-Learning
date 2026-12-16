const { createApp } = Vue;
createApp({
  data() {
    return {
      tab: 'prediksi', meta: null, loading: false, error: '', hasil: null, q: '',
      form: { region: '', kecamatan: '', tipe_kos: 'Kos Campur', luas_kamar: 9, listrik: false,
              fasilitas: [], model: 'Random Forest' }
    };
  },
  computed: {
    kecList() { return this.meta && this.form.region ? this.meta.kecamatan_by_region[this.form.region] : []; },
    shownFac() {
      const q = this.q.trim().toLowerCase();
      return this.meta.facilities.filter(f => !q || f.label.toLowerCase().includes(q));
    }
  },
  methods: {
    rp(x) { return 'Rp' + (Math.round(x / 1000) * 1000).toLocaleString('id-ID'); },
    async predict() {
      this.loading = true; this.error = '';
      try {
        const r = await fetch('/api/predict', { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(this.form) });
        const j = await r.json();
        if (!r.ok) { this.error = j.error || 'Terjadi kesalahan.'; this.hasil = null; } else { this.hasil = j; }
      } catch (e) { this.error = 'Tidak dapat terhubung ke server.'; }
      this.loading = false;
    }
  },
  async mounted() {
    const r = await fetch('/api/meta'); this.meta = await r.json();
  }
}).mount('#app');
