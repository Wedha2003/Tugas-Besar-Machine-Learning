const { createApp } = Vue;
createApp({
  data() {
    return {
      tab: 'prediksi', meta: null, metaError: false, loading: false, error: '', hasil: null, q: '',
      form: { region: '', kecamatan: '', tipe_kos: 'Kos Campur', luas_kamar: 9, listrik: false,
              fasilitas: [], model: 'Random Forest' }
    };
  },
  computed: {
    kecList() { return this.meta && this.form.region ? (this.meta.kecamatan_by_region[this.form.region] || []) : []; },
    shownFac() {
      const q = this.q.trim().toLowerCase();
      return this.meta.facilities.filter(f => !q || f.label.toLowerCase().includes(q));
    }
  },
  methods: {
    rp(x) { return 'Rp' + (Math.round(x / 1000) * 1000).toLocaleString('id-ID'); },
    async loadMeta() {
      this.metaError = false;
      try {
        const r = await fetch('/api/meta');
        if (!r.ok) throw new Error('Metadata unavailable');
        this.meta = await r.json();
        if (!this.meta.tipe_kos.includes(this.form.tipe_kos)) this.form.tipe_kos = this.meta.tipe_kos[0] || '';
        if (!this.meta.models.includes(this.form.model)) this.form.model = this.meta.models[0] || '';
      } catch (e) { this.metaError = true; }
    },
    async predict() {
      if (this.loading || !this.form.region) return;
      this.loading = true; this.error = ''; this.hasil = null;
      const payload = { ...this.form, fasilitas: [...this.form.fasilitas] };
      try {
        const r = await fetch('/api/predict', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
        const j = await r.json();
        if (!r.ok) this.error = j.error || 'Terjadi kesalahan. Silakan coba lagi.';
        else this.hasil = { ...j, region: payload.region };
      } catch (e) { this.error = 'Tidak dapat terhubung ke server. Silakan coba lagi.'; }
      finally { this.loading = false; }
    }
  },
  mounted() { this.loadMeta(); }
}).mount('#app');
