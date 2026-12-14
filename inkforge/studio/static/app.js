(() => {
  let catalog = null;
  let galleryItems = [];
  let activeInspectItem = null;
  let pollTimer = null;
  let thumbObserver = null;

  // Lightweight throttled thumbnail loader (max 3 concurrent fetches so 500 cards stay whisper-quiet on Lubuntu!)
  const thumbQueue = [];
  let activeThumbFetches = 0;
  const MAX_CONCURRENT_THUMBS = 3;

  const $ = (id) => document.getElementById(id);

  function showToast(msg, duration = 3500) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.add("hidden"), duration);
  }

  async function api(url, opts = {}) {
    const res = await fetch(url, opts);
    if (!res.ok) {
      let detail = res.statusText;
      try {
        const j = await res.json();
        detail = j.detail || JSON.stringify(j);
      } catch (_) {}
      throw new Error(detail);
    }
    return res.json();
  }

  function populateSelect(sel, options, labelFn, valueFn) {
    sel.innerHTML = "";
    for (const item of options) {
      const o = document.createElement("option");
      o.value = valueFn ? valueFn(item) : item;
      o.textContent = labelFn ? labelFn(item) : item;
      sel.appendChild(o);
    }
  }

  function updateModeVisibility() {
    const mode = $("sel-mode").value;
    $("wrap-pillar").classList.toggle("hidden", !["pillar", "category", "concept"].includes(mode));
    $("wrap-category").classList.toggle("hidden", !["category", "concept"].includes(mode));
    $("wrap-concept").classList.toggle("hidden", mode !== "concept");
    $("wrap-fusion").classList.toggle("hidden", mode !== "fusion");
  }

  function populateCategoriesForPillar() {
    if (!catalog) return;
    const pillar = $("sel-pillar").value;
    const cats = Object.keys(catalog.tree[pillar] || {});
    populateSelect($("sel-category"), cats);
    populateConceptsForCategory();
  }

  function populateConceptsForCategory() {
    if (!catalog) return;
    const pillar = $("sel-pillar").value;
    const cat = $("sel-category").value;
    const list = (catalog.tree[pillar] && catalog.tree[pillar][cat]) || [];
    populateSelect($("sel-concept"), list, (c) => c.name, (c) => c.id);
  }

  function populatePalettesForFamily() {
    if (!catalog) return;
    const fam = $("sel-pal-family").value;
    const filtered = fam === "All" ? catalog.palettes : catalog.palettes.filter((p) => p.family === fam);
    const sel = $("sel-pal-name");
    sel.innerHTML = '<option value="">Otomatis dari Keluarga (Acak)</option>';
    for (const p of filtered) {
      const o = document.createElement("option");
      o.value = p.name;
      o.textContent = `${p.name} (${p.family})`;
      sel.appendChild(o);
    }
  }

  function updateProfileAndArtboardBadge() {
    if (!catalog) return;
    const pid = $("sel-profile").value;
    const ratio = $("sel-ratio").value || "16:9";
    const prof = catalog.profiles.find((p) => p.id === pid);
    $("profile-desc").textContent = prof ? prof.description : "";
    if (prof && prof.resolutions && prof.resolutions[ratio]) {
      const [w, h] = prof.resolutions[ratio];
      const mp = ((w * h) / 1000000).toFixed(2);
      $("live-artboard-badge").textContent = `Artboard & JPG: ${w} × ${h} px (${mp} MP) • 1:1 Inkscape`;
    }
  }

  function syncPreviewButtonWithBatchSize() {
    const n = parseInt($("sel-batchsize").value, 10) || 10;
    $("btn-gen-preview").textContent = `Buat Pratinjau Galeri (${n} Desain)`;
  }

  function collectParams() {
    const formats = [];
    if ($("fmt-svg").checked) formats.push("svg");
    if ($("fmt-eps").checked) formats.push("eps");
    if ($("fmt-jpg").checked) formats.push("jpg");
    return {
      mode: $("sel-mode").value,
      pillar: $("sel-pillar").value || "",
      category: $("sel-category").value || "",
      concept_id: $("sel-concept").value || "",
      fusion_id: $("sel-fusion").value || "",
      style_engine: $("sel-style").value,
      palette_family: $("sel-pal-family").value,
      palette_name: $("sel-pal-name").value,
      harmonic_variant: $("chk-harmonic").checked,
      ratio: $("sel-ratio").value,
      agency_profile: $("sel-profile").value,
      drop_layout: $("sel-drop").value,
      presentation_mode: $("chk-presentation").checked,
      slide_set_mode: $("chk-slideset").checked,
      text_mode: $("sel-textmode").value,
      batch_size: parseInt($("sel-batchsize").value, 10) || 10,
      formats: formats.length ? formats : ["svg", "eps", "jpg"],
      gradient_mode: $("sel-gradmode").value,
      cpu_mode: $("sel-cpumode").value,
      make_zip: $("fmt-zip").checked,
      expand_strokes: $("chk-expand-strokes").checked,
    };
  }

  function pumpThumbQueue() {
    while (activeThumbFetches < MAX_CONCURRENT_THUMBS && thumbQueue.length > 0) {
      const img = thumbQueue.shift();
      if (!img || !img.isConnected || img.dataset.loaded === "1") continue;
      const url = img.dataset.src;
      if (!url) continue;
      activeThumbFetches++;
      img.dataset.loaded = "1";
      const done = () => {
        activeThumbFetches = Math.max(0, activeThumbFetches - 1);
        img.classList.remove("thumb-loading");
        pumpThumbQueue();
      };
      img.onload = done;
      img.onerror = done;
      img.src = url;
    }
  }

  function setupLazyObserver() {
    if (thumbObserver) thumbObserver.disconnect();
    thumbQueue.length = 0;
    thumbObserver = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            const img = entry.target;
            thumbObserver.unobserve(img);
            if (img.dataset.loaded !== "1") {
              thumbQueue.push(img);
              pumpThumbQueue();
            }
          }
        }
      },
      { rootMargin: "260px 0px" }
    );
  }

  function buildCardElement(item, index) {
    const card = document.createElement("div");
    card.className = "card";
    card.dataset.key = item.key;

    let copyHtml = "";
    if (item.has_copy_space) {
      copyHtml = `<div class="copyspace-box" style="left:6%;top:12%;width:64%;height:76%;"></div>`;
    }
    const swatches = (item.palette_colors || []).map((c) => `<span class="swatch" style="background:${c}" title="${c}"></span>`).join("");

    card.innerHTML = `
      <div class="card-thumb-wrap" title="Klik untuk Zoom Inspeksi">
        <img class="thumb-img thumb-loading" data-src="${item.thumb_url}" alt="${item.sub_concept}" decoding="async" />
        <span class="card-num">#${index + 1}</span>
        ${copyHtml}
      </div>
      <div class="card-body">
        <div class="card-title">${item.sub_concept}</div>
        <div class="card-meta">
          <span class="pill">${item.width_px}×${item.height_px} px (${item.megapixels} MP)</span>
          <span class="pill">${item.agency_profile}</span>
          <span class="pill">${item.style_engine}</span>
          ${item.is_seamless ? `<span class="pill">${item.drop_layout}</span>` : ""}
        </div>
        <div class="card-meta">
          <div class="swatches">${swatches}</div>
          <span>${item.palette_name} &bull; ${item.ratio}</span>
        </div>
      </div>
      <div class="card-actions">
        <button class="btn btn-sm act-inspect">Zoom Inspeksi</button>
        <button class="btn btn-sm act-seamless">${item.is_seamless ? "Uji 2x2 / 3x3" : "Uji Tile 2x2"}</button>
        <button class="btn btn-sm btn-primary act-inkscape">Buka di Inkscape</button>
        <button class="btn btn-sm btn-danger act-ban">Hapus &amp; Ganti</button>
      </div>
    `;

    const imgEl = card.querySelector(".thumb-img");
    if (thumbObserver) thumbObserver.observe(imgEl);

    card.querySelector(".card-thumb-wrap").addEventListener("click", () => openInspector(item, "single"));
    card.querySelector(".act-inspect").addEventListener("click", () => openInspector(item, "single"));
    card.querySelector(".act-seamless").addEventListener("click", () => openInspector(item, "2x2"));
    card.querySelector(".act-inkscape").addEventListener("click", () => openInInkscape(item.key));
    card.querySelector(".act-ban").addEventListener("click", () => banAndReplace(item.key));
    return card;
  }

  function renderGallery() {
    const grid = $("gallery-grid");
    $("gallery-count-pill").textContent = `${galleryItems.length} Desain`;
    if (!galleryItems.length) {
      grid.innerHTML = '<div class="empty-state"><h3>Galeri Kosong</h3><p>Klik <strong>Buat Pratinjau Galeri</strong> untuk mulai.</p></div>';
      return;
    }
    setupLazyObserver();
    grid.innerHTML = "";
    const frag = document.createDocumentFragment();
    galleryItems.forEach((item, idx) => {
      frag.appendChild(buildCardElement(item, idx));
    });
    grid.appendChild(frag);
  }

  function openInspector(item, viewMode = "single") {
    activeInspectItem = item;
    $("modal-title").textContent = item.sub_concept;
    $("modal-meta").textContent = `${item.width_px}×${item.height_px} px (${item.megapixels} MP) • ${item.agency_profile} • ${item.style_engine} • ${item.palette_name}`;
    $("inspector-modal").classList.remove("hidden");
    renderInspectorStage(viewMode);
  }

  function renderInspectorStage(viewMode) {
    if (!activeInspectItem) return;
    const stage = $("modal-stage");
    const k = activeInspectItem.key;
    if (viewMode === "single") {
      stage.innerHTML = `<img src="/api/preview/${k}/svg?t=${Date.now()}" alt="SVG Preview" />`;
    } else if (viewMode === "2x2") {
      stage.innerHTML = `<img src="/api/preview/${k}/seamless?repeat=2&t=${Date.now()}" alt="Seamless 2x2" />`;
    } else {
      stage.innerHTML = `<img src="/api/preview/${k}/seamless?repeat=3&t=${Date.now()}" alt="Seamless 3x3" />`;
    }
  }

  async function openInInkscape(key) {
    try {
      const res = await api(`/api/preview/${key}/open_inkscape`, { method: "POST" });
      showToast(res.message, 4500);
    } catch (err) {
      showToast(`Gagal buka Inkscape: ${err.message}`, 4500);
    }
  }

  async function banAndReplace(key) {
    try {
      showToast("Memblokir permanen (BANNED) di SQLite & membuat pengganti...");
      const res = await api(`/api/preview/${key}/ban_replace`, { method: "POST" });
      const idx = galleryItems.findIndex((x) => x.key === key);
      if (idx >= 0) {
        galleryItems[idx] = res.replacement;
        const oldCard = document.querySelector(`.card[data-key="${key}"]`);
        if (oldCard) {
          const newCard = buildCardElement(res.replacement, idx);
          oldCard.replaceWith(newCard);
        }
      }
      showToast(`ID ${res.banned_id} terkunci BANNED permanen & diganti otomatis.`);
      refreshRegistryStats();
    } catch (err) {
      showToast(`Gagal ban/ganti: ${err.message}`, 4500);
    }
  }

  async function generatePreviewGallery() {
    const p = collectParams();
    const btn = $("btn-gen-preview");
    btn.disabled = true;
    btn.textContent = `Menyiapkan ${p.batch_size} Pratinjau...`;
    try {
      const res = await api("/api/preview/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...p, count: p.batch_size }),
      });
      galleryItems = res.items || [];
      renderGallery();
      showToast(`${galleryItems.length} kartu pratinjau siap (lazy-load ringan aktif, ukuran ${p.agency_profile} ${p.ratio})!`);
    } catch (err) {
      showToast(`Error: ${err.message}`, 5000);
    } finally {
      btn.disabled = false;
      syncPreviewButtonWithBatchSize();
    }
  }

  async function startBatchExport(useGallery) {
    const p = collectParams();
    const payload = {
      ...p,
      use_gallery_items: useGallery,
      gallery_keys: useGallery ? galleryItems.map((i) => i.key) : [],
    };
    try {
      await api("/api/batch/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      $("batch-bar").classList.remove("hidden");
      $("btn-download-zip").classList.add("hidden");
      $("batch-errors").classList.add("hidden");
      $("batch-errors").textContent = "";
      startPollingBatch();
      showToast("Ekspor batch streaming 1-per-1 dimulai!");
    } catch (err) {
      showToast(`Gagal memulai batch: ${err.message}`, 4500);
    }
  }

  function startPollingBatch() {
    clearInterval(pollTimer);
    pollTimer = setInterval(async () => {
      try {
        const st = await api("/api/batch/status");
        const pct = st.total > 0 ? Math.round((st.completed / st.total) * 100) : 0;
        $("batch-progress").style.width = `${pct}%`;
        $("batch-title").textContent = `Batch ${st.batch_id} — Status: ${st.status.toUpperCase()}`;
        $("batch-sub").textContent = `${st.completed} / ${st.total} selesai (${st.failed} gagal) • ${st.current_item || ""}`;
        $("btn-pause").classList.toggle("hidden", st.status !== "running");
        $("btn-resume").classList.toggle("hidden", st.status !== "paused");
        const errBox = $("batch-errors");
        if (st.errors && st.errors.length > 0) {
          errBox.classList.remove("hidden");
          errBox.textContent = `Detail gagal (${st.errors.length}): ${st.errors.slice(0, 3).join(" | ")}`;
        } else {
          errBox.classList.add("hidden");
        }
        const hasZip = Boolean(st.zip_file && st.status === "completed");
        const dlBtn = $("btn-download-zip");
        dlBtn.classList.toggle("hidden", !hasZip);
        if (hasZip) {
          dlBtn.href = `/api/batch/download_zip?t=${Date.now()}`;
        }
        if (st.status === "completed" || st.status === "canceled") {
          clearInterval(pollTimer);
          showToast(hasZip ? `Batch selesai! Klik "Unduh File ZIP" atau cek ${st.output_dir}` : `Batch selesai! Output di: ${st.output_dir}`, 6000);
          refreshRegistryStats();
        }
      } catch (_) {}
    }, 650);
  }

  async function refreshRegistryStats() {
    try {
      const s = await api("/api/registry/stats");
      $("st-total").textContent = s.total_locked;
      $("st-exported").textContent = s.exported_count;
      $("st-banned").textContent = s.banned_count;
      $("st-size").textContent = `${s.db_size_kb} KB`;
      const tb = $("registry-table-body");
      tb.innerHTML = "";
      for (const r of s.recent || []) {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><code>${r.design_id}</code></td>
          <td><span class="pill">${r.status}</span></td>
          <td>${r.sub_concept}</td>
          <td>${r.style_engine}</td>
          <td>${r.palette_name}</td>
          <td><code>${r.filename_base}</code></td>
        `;
        tb.appendChild(tr);
      }
    } catch (_) {}
  }

  async function init() {
    catalog = await api("/api/catalog");
    $("concept-count-badge").textContent = catalog.concept_count;

    const pillars = Object.keys(catalog.tree);
    populateSelect($("sel-pillar"), pillars);
    populateCategoriesForPillar();

    const fSel = $("sel-fusion");
    fSel.innerHTML = '<option value="">Semua 32 Resep Fusion (Acak Merata)</option>';
    for (const f of catalog.fusions) {
      const o = document.createElement("option");
      o.value = f.id;
      o.textContent = `[${f.fusion_type}] ${f.name}`;
      fSel.appendChild(o);
    }

    const stSel = $("sel-style");
    for (const s of catalog.stylizers) {
      const o = document.createElement("option");
      o.value = s.id;
      o.textContent = s.name;
      stSel.appendChild(o);
    }
    stSel.value = "editorial_flat";

    populateSelect($("sel-pal-family"), catalog.palette_families);
    populatePalettesForFamily();

    populateSelect($("sel-profile"), catalog.profiles, (p) => p.name, (p) => p.id);
    populateSelect($("sel-ratio"), catalog.ratios);
    updateProfileAndArtboardBadge();

    for (const dl of catalog.drop_layouts) {
      const o = document.createElement("option");
      o.value = dl;
      o.textContent = dl;
      $("sel-drop").appendChild(o);
    }
    $("sel-drop").value = "Full-Drop";
    populateSelect($("sel-batchsize"), catalog.batch_sizes, (n) => `${n} Desain`, (n) => n);
    syncPreviewButtonWithBatchSize();

    $("sel-mode").addEventListener("change", updateModeVisibility);
    $("sel-pillar").addEventListener("change", populateCategoriesForPillar);
    $("sel-category").addEventListener("change", populateConceptsForCategory);
    $("sel-pal-family").addEventListener("change", populatePalettesForFamily);
    $("sel-profile").addEventListener("change", updateProfileAndArtboardBadge);
    $("sel-ratio").addEventListener("change", updateProfileAndArtboardBadge);
    $("sel-batchsize").addEventListener("change", syncPreviewButtonWithBatchSize);

    $("btn-gen-preview").addEventListener("click", generatePreviewGallery);
    $("btn-export-batch").addEventListener("click", () => startBatchExport(false));
    $("btn-export-curated").addEventListener("click", () => startBatchExport(true));

    $("btn-pause").addEventListener("click", () => api("/api/batch/pause", { method: "POST" }));
    $("btn-resume").addEventListener("click", () => api("/api/batch/resume", { method: "POST" }));
    $("btn-cancel").addEventListener("click", () => api("/api/batch/cancel", { method: "POST" }));

    $("toggle-copyspace-overlay").addEventListener("change", (e) => {
      document.body.classList.toggle("show-copyspace", e.target.checked);
    });

    $("theme-toggle").addEventListener("click", () => {
      const html = document.documentElement;
      const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
      html.setAttribute("data-theme", next);
      $("theme-toggle").textContent = next === "dark" ? "Mode Terang" : "Mode Gelap";
    });

    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        $(`tab-${btn.dataset.tab}`).classList.add("active");
        if (btn.dataset.tab === "registry") refreshRegistryStats();
      });
    });

    $("btn-modal-close").addEventListener("click", () => $("inspector-modal").classList.add("hidden"));
    $("modal-close-bg").addEventListener("click", () => $("inspector-modal").classList.add("hidden"));
    $("btn-view-single").addEventListener("click", () => renderInspectorStage("single"));
    $("btn-view-2x2").addEventListener("click", () => renderInspectorStage("2x2"));
    $("btn-view-3x3").addEventListener("click", () => renderInspectorStage("3x3"));
    $("btn-modal-inkscape").addEventListener("click", () => activeInspectItem && openInInkscape(activeInspectItem.key));

    $("btn-recover-id").addEventListener("click", async () => {
      const id = $("inp-recover-id").value.trim();
      if (!id) return showToast("Masukkan Design ID terlebih dahulu.");
      try {
        const res = await api("/api/registry/recover", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ design_id: id }),
        });
        $("recover-result").textContent = `Berhasil dipulihkan ke ${res.output_dir}: ${res.files.join(", ")}`;
        showToast(`Arsip ${id} berhasil dipulihkan!`);
      } catch (err) {
        $("recover-result").textContent = `Gagal: ${err.message}`;
      }
    });

    $("btn-db-backup").addEventListener("click", () => {
      window.location.href = "/api/registry/backup";
    });

    $("inp-db-import").addEventListener("change", async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const fd = new FormData();
      fd.append("file", file);
      try {
        const res = await api("/api/registry/import", { method: "POST", body: fd });
        $("db-tool-result").textContent = `Berhasil mengimpor ${res.imported} entri registry.`;
        refreshRegistryStats();
      } catch (err) {
        $("db-tool-result").textContent = `Gagal impor: ${err.message}`;
      }
    });

    $("btn-db-verify").addEventListener("click", async () => {
      const res = await api("/api/registry/verify");
      $("db-tool-result").textContent = res.ok ? `Integritas SQLite OK (${res.detail}).` : `Peringatan: ${res.detail}`;
    });

    $("btn-run-selftest").addEventListener("click", async () => {
      const btn = $("btn-run-selftest");
      btn.disabled = true;
      btn.textContent = "Menjalankan Audit...";
      $("selftest-output").textContent = "Sedang menguji seluruh 128 konsep, 5 stylizer, 32 fusion, ukuran 7 agensi 1:1 Inkscape, EPS vs JPG, SQLite, seamless 5 drop, Freepik, dan batch ZIP Inkscape...";
      try {
        const res = await api("/api/selftest/run", { method: "POST" });
        $("selftest-output").textContent = JSON.stringify(res, null, 2);
        showToast(res.passed ? "SEMUA SELF-TEST LULUS!" : "Ada pengujian yang gagal — cek log.");
      } catch (err) {
        $("selftest-output").textContent = `Error: ${err.message}`;
      } finally {
        btn.disabled = false;
        btn.textContent = "Jalankan Self-Test Otomatis";
      }
    });

    updateModeVisibility();
    refreshRegistryStats();
  }

  init().catch((err) => showToast(`Gagal memuat katalog: ${err.message}`, 6000));
})();
