(function () {
  const { STORE_CONFIG, COLORS_HEX, GARMENTS, SIZE_GUIDES, DESIGNS } = window.ON_RAD4R_DATA;

  let ADMIN_OVERRIDES = { disabledColorsGlobal: [], disabledSizesGlobal: [], garments: {}, designs: {} };
  let CLOUD_DESIGNS = [];
  try {
    const rawOv = localStorage.getItem("onrad4r_admin_overrides_v1");
    if (rawOv) ADMIN_OVERRIDES = Object.assign(ADMIN_OVERRIDES, JSON.parse(rawOv) || {});
    const rawCd = localStorage.getItem("onrad4r_cloud_designs_v1");
    if (rawCd) {
      const parsedCd = JSON.parse(rawCd);
      if (Array.isArray(parsedCd)) CLOUD_DESIGNS = parsedCd;
    }
  } catch (_) {}

  const LEGACY_GARMENT_TO_NEW = {
    piel_durazno: "oversize_esencial",
    basica_190: "clasica_250",
    clasica_200: "clasica_250",
    oversize_280: "oversize_250",
    algodon_310: "heavy_310"
  };

  const NEW_GARMENT_TO_3D = {
    oversize_esencial: "oversize_280",
    clasica_250: "basica_190",
    oversize_250: "oversize_280",
    boxy_250: "oversize_280",
    heavy_310: "algodon_310",
    acid_wash_250: "oversize_280"
  };

  function normalizeGarmentId(id) {
    if (!id) return "oversize_250";
    if (GARMENTS.some((g) => g.id === id)) return id;
    return LEGACY_GARMENT_TO_NEW[id] || "oversize_250";
  }

  function to3DGarmentId(id) {
    const norm = normalizeGarmentId(id);
    return NEW_GARMENT_TO_3D[norm] || "oversize_280";
  }

  function mergeOutOfStockMaps(baseMap, ovMap) {
    const out = {};
    if (baseMap && typeof baseMap === "object") {
      Object.keys(baseMap).forEach((col) => {
        if (Array.isArray(baseMap[col])) out[col] = Array.from(new Set(baseMap[col]));
      });
    }
    if (ovMap && typeof ovMap === "object") {
      Object.keys(ovMap).forEach((col) => {
        if (!Array.isArray(ovMap[col])) return;
        out[col] = Array.from(new Set([...(out[col] || []), ...ovMap[col]]));
      });
    }
    return out;
  }

  function applyGarmentOverrides(base) {
    const ov = ADMIN_OVERRIDES.garments?.[base.id];
    if (!ov) return Object.assign({}, base, { outOfStock: mergeOutOfStockMaps(base.outOfStock, null) });
    return Object.assign({}, base, ov, {
      outOfStock: mergeOutOfStockMaps(base.outOfStock, ov.outOfStock)
    });
  }

  function getActiveGarments() {
    return GARMENTS.map(applyGarmentOverrides).filter((g) => g.active !== false);
  }

  function getOutOfStockSizes(garment, colorName) {
    const set = new Set();
    const gMap = garment?.outOfStock?.[colorName];
    if (Array.isArray(gMap)) gMap.forEach((s) => set.add(s));
    const ov = ADMIN_OVERRIDES.garments?.[garment?.id];
    const ovCol = ov?.outOfStock?.[colorName];
    if (Array.isArray(ovCol)) ovCol.forEach((s) => set.add(s));
    if (Array.isArray(ov?.disabledSizes)) ov.disabledSizes.forEach((s) => set.add(s));
    if (Array.isArray(ADMIN_OVERRIDES.disabledSizesGlobal)) {
      ADMIN_OVERRIDES.disabledSizesGlobal.forEach((s) => set.add(s));
    }
    return set;
  }

  function isSizeOutOfStock(garment, colorName, size) {
    if (!colorName || !size) return false;
    return getOutOfStockSizes(garment, colorName).has(size);
  }

  function getAllDesignsMerged() {
    const map = new Map();
    DESIGNS.forEach((d) => map.set(d.id, d));
    CLOUD_DESIGNS.forEach((d) => {
      if (d && d.id) map.set(d.id, d);
    });
    return Array.from(map.values());
  }

  function getActiveDesigns() {
    return getAllDesignsMerged().filter((d) => !(ADMIN_OVERRIDES.designs?.[d.id]?.paused)).map((d) => {
      const ov = ADMIN_OVERRIDES.designs?.[d.id];
      return ov ? Object.assign({}, d, ov) : d;
    });
  }

  function updateEditionFilterCounts() {
    const active = getActiveDesigns();
    const counts = {
      all: active.length,
      anime: active.filter((d) => d.edition === "anime").length,
      urbano: active.filter((d) => d.edition === "urbano").length,
      pop: active.filter((d) => d.edition === "pop").length,
      musica: active.filter((d) => d.edition === "musica").length,
      minimalista: active.filter((d) => d.edition === "minimalista").length
    };
    const labels = {
      all: `Todas (${counts.all})`,
      anime: `Anime & Manga (${counts.anime})`,
      urbano: `Urbano / Oriental & Cyber (${counts.urbano})`,
      pop: `Cultura Pop & Retro (${counts.pop})`,
      musica: `Música, Hip-Hop & Calle (${counts.musica})`,
      minimalista: `Minimalista, Culto & Frases (${counts.minimalista})`
    };
    Object.keys(labels).forEach((key) => {
      const btn = document.querySelector(`#edition-filters [data-edition="${key}"]`);
      if (btn) btn.textContent = labels[key];
    });
  }

  const state = {
    view: "catalog",
    editionFilter: "all",
    stampFilter: "all",
    selectedBaseId: null,
    expandedSections: { anime: true, urbano: false, pop: false, musica: false, minimalista: false },
    cart: [],
    activeDesignId: null,
    cfg: {
      garmentId: "oversize_250",
      cutId: "unisex",
      size: "M",
      color: "Negro",
      showAllColors: false,
      previewMode: "mockup" // "mockup" | "color"
    },
    activeGuideKey: "oversize_250",
    whatsappNumber: ""
  };

  // Load saved WhatsApp number & cart from localStorage safely
  try {
    const savedWa = localStorage.getItem("onrad4r_wa_number");
    state.whatsappNumber = savedWa !== null ? savedWa : STORE_CONFIG.whatsappNumber;
    const savedCart = localStorage.getItem("onrad4r_cart_v1");
    if (savedCart) {
      const parsed = JSON.parse(savedCart);
      if (Array.isArray(parsed)) state.cart = parsed;
    }
  } catch (_) {
    state.whatsappNumber = STORE_CONFIG.whatsappNumber;
  }

  function saveCart() {
    try {
      localStorage.setItem("onrad4r_cart_v1", JSON.stringify(state.cart));
    } catch (_) {}
  }

  function formatCOP(amount) {
    return "$" + Number(amount).toLocaleString("es-CO");
  }

  function getGarment(id) {
    const normId = normalizeGarmentId(id);
    const active = getActiveGarments();
    const base = active.find((g) => g.id === normId) || active[0] || GARMENTS[0];
    return applyGarmentOverrides(base);
  }

  function getDesign(id) {
    const list = getActiveDesigns();
    return list.find((d) => d.id === id) || list[0] || DESIGNS[0];
  }

  function isSpecialDesign(design) {
    if (!design) return false;
    if (design.specialEdition || design.edicion_especial || design.special) return true;
    const id = String(design.id || "").toLowerCase();
    const title = String(design.title || design.name || "").toLowerCase();
    return id.includes("360") || title.includes("edición especial") || title.includes("edicion especial");
  }

  function getDesignPrice(design, garment) {
    if (design && design.precios && typeof design.precios === "object" && Number(design.precios[garment.id]) > 0) {
      return Number(design.precios[garment.id]);
    }
    if (isSpecialDesign(design)) {
      if (garment.id === "boxy_250") return 100000;
      if (garment.id === "heavy_310") return 125000;
    }
    const stampType = String(design && design.tipo_estampado || "").trim().toLowerCase();
    return stampType === "sencillo" || stampType === "sencilla" ? garment.priceSencilla : garment.priceFull;
  }

  function getAllowedGarmentsForDesign(design) {
    const active = getActiveGarments();
    if (design && Array.isArray(design.basesPermitidas) && design.basesPermitidas.length) {
      const allowed = new Set(design.basesPermitidas);
      const filtered = active.filter((g) => allowed.has(g.id));
      if (filtered.length) return filtered;
    }
    if (isSpecialDesign(design)) {
      const specialAllowed = new Set(["boxy_250", "heavy_310"]);
      const filtered = active.filter((g) => specialAllowed.has(g.id));
      if (filtered.length) return filtered;
    }
    return active;
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove("show"), 2200);
  }

  // Color shading helpers for realistic SVG garment preview
  function shadeHex(hex, delta) {
    const clean = (hex || "#111116").replace("#", "");
    const num = parseInt(clean, 16);
    const r = Math.max(0, Math.min(255, ((num >> 16) & 255) + delta));
    const g = Math.max(0, Math.min(255, ((num >> 8) & 255) + delta));
    const b = Math.max(0, Math.min(255, (num & 255) + delta));
    return `rgb(${r}, ${g}, ${b})`;
  }

  function isLightColor(hex) {
    const clean = (hex || "#111116").replace("#", "");
    const num = parseInt(clean, 16);
    const r = (num >> 16) & 255;
    const g = (num >> 8) & 255;
    const b = num & 255;
    return (0.299 * r + 0.587 * g + 0.114 * b) > 175;
  }

  function renderTeeSimulator(design, garment, colorName) {
    const baseHex = COLORS_HEX[colorName] || "#111116";
    const darkFold = shadeHex(baseHex, isLightColor(baseHex) ? -22 : -10);
    const seamStroke = isLightColor(baseHex) ? "rgba(15, 23, 42, 0.18)" : "rgba(255, 255, 255, 0.14)";
    const isOversize = ["oversize_esencial", "oversize_250", "boxy_250", "heavy_310", "acid_wash_250"].includes(garment.id);
    const isDama = state.cfg.cutId === "dama";

    // Distinct silhouette paths: Boxy Oversize vs Classic vs Fitted Dama
    let bodyPath;
    let collarPath;
    if (isOversize) {
      bodyPath = "M68,26 L98,20 Q120,33 142,20 L172,26 L224,78 L198,112 L180,96 L180,234 L60,234 L60,96 L42,112 L16,78 Z";
      collarPath = "M96,20 Q120,38 144,20 L147,26 Q120,46 93,26 Z";
    } else if (isDama) {
      bodyPath = "M76,28 L100,22 Q120,37 140,22 L164,28 L206,68 L188,96 L172,84 L167,154 L173,230 L67,230 L73,154 L68,84 L52,96 L34,68 Z";
      collarPath = "M98,22 Q120,41 142,22 L144,27 Q120,47 96,27 Z";
    } else {
      bodyPath = "M74,26 L100,20 Q120,34 140,20 L166,26 L212,72 L191,102 L174,88 L174,232 L66,232 L66,88 L49,102 L28,72 Z";
      collarPath = "M98,20 Q120,37 142,20 L144,25 Q120,43 96,25 Z";
    }

    let artClass = "is-full";
    if (design.tipo_estampado === "sencillo") {
      artClass = (design.id === "aldous-huxley" || design.id === "solo-barras")
        ? "is-sencillo-center"
        : "is-sencillo-chest";
    }

    return `
      <div class="tee-sim">
        <svg class="tee-svg" viewBox="0 0 240 250" aria-label="Vista previa prenda color ${colorName}">
          <defs>
            <linearGradient id="teeGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="${baseHex}" />
              <stop offset="68%" stop-color="${baseHex}" />
              <stop offset="100%" stop-color="${darkFold}" />
            </linearGradient>
          </defs>
          <path d="${bodyPath}" fill="url(#teeGrad)" stroke="${seamStroke}" stroke-width="1.5" stroke-linejoin="round" />
          <path d="${collarPath}" fill="${darkFold}" stroke="${seamStroke}" stroke-width="1.2" />
          <path d="M66,225 L174,225" stroke="${seamStroke}" stroke-width="1" stroke-dasharray="3 2" opacity="0.7" />
        </svg>
        <img class="tee-sim-art ${artClass}" src="${design.artUrl}" alt="${design.title}" />
      </div>
    `;
  }

  // Render Top Bases Strip (optional dynamic price/fit filter)
  function renderBasesStrip() {
    const container = document.getElementById("bases-strip");
    const hookMap = {
      oversize_esencial: "Mejor precio",
      clasica_250: "100% Peruano",
      oversize_250: "★ Más pedida",
      boxy_250: "Corte Boxy",
      heavy_310: "Edición Pro"
    };
    container.innerHTML = getActiveGarments().map((g) => {
      const sel = state.selectedBaseId === g.id;
      return `
        <button class="base-chip ${g.featured ? "featured" : ""} ${sel ? "is-selected" : ""}" data-base-id="${g.id}" type="button" aria-pressed="${sel}">
          <div class="base-chip-name">${g.shortName}</div>
          <div class="num base-chip-price">${formatCOP(g.priceSencilla)}</div>
          <div class="base-chip-hook">${hookMap[g.id] || ""}</div>
        </button>
      `;
    }).join("");

    container.querySelectorAll("[data-base-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.baseId;
        state.selectedBaseId = state.selectedBaseId === id ? null : id;
        renderBasesStrip();
        renderFeatured();
        renderCatalog();
        if (state.selectedBaseId) {
          const g = getGarment(state.selectedBaseId);
          showToast(`Precios actualizados: ${g.shortName}`);
        } else {
          showToast("Mostrando todas las telas");
        }
      });
    });
  }

  function renderDesignCard(d) {
    const allowedBases = getAllowedGarmentsForDesign(d);
    const fallbackBase = allowedBases[0] || getActiveGarments()[0] || GARMENTS[0];
    const pickedId = state.selectedBaseId && allowedBases.some((g) => g.id === state.selectedBaseId)
      ? state.selectedBaseId
      : fallbackBase.id;
    const activeBase = getGarment(pickedId);
    const price = getDesignPrice(d, activeBase);
    const pricePrefix = state.selectedBaseId ? "" : "<span>Desde </span>";
    const stampBadge = d.specialEdition
      ? (d.tipo_estampado === "sencillo" || d.tipo_estampado === "sencilla" ? "★ SENCILLO" : "★ ESPECIAL")
      : (d.tipo_estampado === "sencillo" || d.tipo_estampado === "sencilla" ? "SENCILLO" : (d.frontMain ? "FULL FRENTE" : "FULL ESPALDA"));
    const stampClass = d.specialEdition || d.tipo_estampado === "sencillo" || d.tipo_estampado === "sencilla" ? "is-sencillo" : "";
    const metaLine = state.selectedBaseId ? `${activeBase.shortName} · ${d.subcollection}` : d.subcollection;

    return `
      <button class="product-card" data-design-id="${d.id}" type="button">
        <div class="card-media">
          <img src="${d.mockupUrl}" alt="${d.title}" loading="lazy" />
          <span class="mono card-badge-top">${d.code}</span>
          <span class="mono card-badge-stamp ${stampClass}">${stampBadge}</span>
        </div>
        <div class="card-body">
          <div class="card-meta">${metaLine}</div>
          <div class="card-title">${d.title}</div>
          <div class="card-footer">
            <div class="num card-price">${pricePrefix}${formatCOP(price)}</div>
            <span class="mono card-cta">ARMAR →</span>
          </div>
        </div>
      </button>
    `;
  }

  function wireDesignCards(container) {
    container.querySelectorAll("[data-design-id]").forEach((card) => {
      card.addEventListener("click", () => openConfigurator(card.dataset.designId));
    });
  }

  function buildEmptyCatalogHtml() {
    const cleanNum = (state.whatsappNumber || "").replace(/\D/g, "");
    const msg = encodeURIComponent("Hola ON RAD4R, tengo una idea / imagen para estampar en una camiseta.");
    const waHref = cleanNum ? `https://wa.me/${cleanNum}?text=${msg}` : `https://wa.me/?text=${msg}`;
    return `
      <div class="guide-card" style="text-align:center;padding:34px 22px;display:flex;flex-direction:column;align-items:center;gap:12px;">
        <div class="mono" style="font-size:11px;letter-spacing:0.14em;color:var(--lavender);">CATÁLOGO EN CURADURÍA · CALI</div>
        <div style="font-size:18px;font-weight:700;color:var(--ink);">Estamos preparando el nuevo drop</div>
        <p style="margin:0;max-width:440px;color:var(--muted);font-size:14px;line-height:1.5;">
          ¿Tienes una idea? Mándanos tu imagen y te la montamos sobre algodón peruano con estampado DTF mate.
        </p>
        <a class="primary-btn" href="${waHref}" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;justify-content:center;text-decoration:none;margin-top:6px;">
          ¿Tienes una idea? Mándanos tu imagen y te la montamos
        </a>
      </div>
    `;
  }

  function renderFeatured() {
    const featContainer = document.getElementById("featured-grid");
    if (!featContainer) return;
    const activeList = getActiveDesigns();
    if (!activeList.length) {
      featContainer.innerHTML = "";
      return;
    }
    let featured;
    const customFavs = activeList.filter((d) => d.featured);
    if (state.selectedBaseId) {
      const pool = customFavs.length >= 1 ? customFavs : activeList;
      const matching = pool.filter((d) => d.defaultBase === state.selectedBaseId || (Array.isArray(d.basesPermitidas) && d.basesPermitidas.includes(state.selectedBaseId)));
      const rest = activeList.filter((d) => !matching.some((m) => m.id === d.id));
      featured = matching.length ? matching : rest.slice(0, 4);
    } else if (customFavs.length >= 1) {
      featured = customFavs;
    } else {
      const featuredIds = ["valle-del-fin", "rei-ayanami", "luffy-gear5", "koi-dual"];
      featured = featuredIds.map((id) => activeList.find((d) => d.id === id)).filter(Boolean);
      if (featured.length < 4) featured = activeList.slice(0, 4);
    }
    featContainer.innerHTML = featured.map(renderDesignCard).join("");
    wireDesignCards(featContainer);
  }

  // Render Expandable Catalog Sections (at bottom, below Destacados)
  function renderCatalog() {
    const activeAll = getActiveDesigns();
    const filtered = activeAll.filter((d) => {
      const matchEd = state.editionFilter === "all" || d.edition === state.editionFilter;
      const matchSt = state.stampFilter === "all" || d.tipo_estampado === state.stampFilter;
      return matchEd && matchSt;
    });

    document.getElementById("results-count").textContent =
      `${filtered.length} ${filtered.length === 1 ? "diseño" : "diseños"}`;

    const groups = [
      { id: "anime", label: "Anime & Manga" },
      { id: "urbano", label: "Urbano / Oriental & Cyber" },
      { id: "pop", label: "Cultura Pop & Retro" },
      { id: "musica", label: "Música, Hip-Hop & Calle" },
      { id: "minimalista", label: "Minimalista, Culto & Frases" }
    ].filter((g) => state.editionFilter === "all" || state.editionFilter === g.id);

    const grid = document.getElementById("catalog-grid");
    if (!activeAll.length) {
      grid.innerHTML = buildEmptyCatalogHtml();
    } else {
      grid.innerHTML = groups.map((g) => {
        const items = filtered.filter((d) => d.edition === g.id);
        if (!items.length) return "";
        const isOpen = state.editionFilter !== "all" || !!state.expandedSections[g.id];
        return `
          <div class="cat-accordion ${isOpen ? "is-open" : ""}" data-cat-group="${g.id}">
            <button class="cat-acc-head" data-toggle-cat="${g.id}" type="button" aria-expanded="${isOpen}">
              <span class="cat-acc-left">
                <span class="cat-acc-title">${g.label}</span>
                <span class="mono cat-acc-count">${items.length}</span>
              </span>
              <span class="cat-acc-arrow">▾</span>
            </button>
            <div class="cat-acc-body">
              <div class="catalog-grid">
                ${items.map(renderDesignCard).join("")}
              </div>
            </div>
          </div>
        `;
      }).join("") || `<div class="guide-card" style="text-align:center;color:var(--muted);">No hay diseños con ese filtro.</div>`;
    }

    wireDesignCards(grid);

    grid.querySelectorAll("[data-toggle-cat]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.toggleCat;
        state.expandedSections[id] = !state.expandedSections[id];
        renderCatalog();
      });
    });

    const toggleAllBtn = document.getElementById("toggle-all-sections-btn");
    if (toggleAllBtn) {
      const allOpen = groups.every((g) => state.editionFilter !== "all" || state.expandedSections[g.id]);
      toggleAllBtn.textContent = allOpen ? "Contraer todo" : "Desplegar todo";
    }
  }

  // Render Price Card View
  function renderPricesView() {
    const container = document.getElementById("price-cards-stack");
    container.innerHTML = getActiveGarments().map((g, idx) => {
      return `
        <div class="price-tier-card ${g.featured ? "featured" : ""}">
          <div class="pt-top">
            <div class="pt-name"><span class="mono" style="color:var(--lavender);">0${idx + 1} · </span>${g.name}</div>
            <span class="mono pt-badge">${g.badge}</span>
          </div>
          <div class="pt-desc">${g.fabric} — ${g.description}</div>
          <div class="pt-grid">
            <div class="pt-box">
              <div class="mono pt-lbl">SENCILLA · LOGO / PECHO</div>
              <div class="num pt-val">${formatCOP(g.priceSencilla)}</div>
              <div class="pt-hook">Separas con ${formatCOP(Math.round(g.priceSencilla / 2))} (50%)</div>
            </div>
            <div class="pt-box full">
              <div class="mono pt-lbl">FULL · ESPALDA / GRANDE</div>
              <div class="num pt-val">${formatCOP(g.priceFull)}</div>
              <div class="pt-hook">Separas con ${formatCOP(Math.round(g.priceFull / 2))} (50%)</div>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }

  // Switch active view (pure customer storefront)
  function switchView(viewName) {
    state.view = viewName;
    document.querySelectorAll(".view-panel").forEach((el) => {
      el.classList.toggle("active", el.id === `view-${viewName}`);
    });
    document.querySelectorAll(".nav-tab").forEach((tab) => {
      tab.classList.toggle("active", tab.dataset.view === viewName);
    });
    window.scrollTo({ top: 0, behavior: "instant" });
    if (viewName === "studio") {
      const sf = document.getElementById("studio-frame");
      const loader = document.getElementById("studio-loading");
      if (sf && !sf.getAttribute("src") && sf.dataset.src) {
        if (loader) loader.style.display = "block";
        const curTheme = document.documentElement.getAttribute("data-theme") || "light";
        sf.addEventListener("load", () => {
          if (loader) loader.style.display = "none";
          const t = document.documentElement.getAttribute("data-theme") || "light";
          if (sf.contentWindow) sf.contentWindow.postMessage({ type: "set-theme", theme: t }, "*");
        }, { once: true });
        sf.src = sf.dataset.src + (sf.dataset.src.includes("?") ? "&" : "?") + "theme=" + curTheme;
      }
    }
  }

  function getAllowedColors(design, garment) {
    const blockedGlobal = new Set(ADMIN_OVERRIDES.disabledColorsGlobal || []);
    const blockedGarment = new Set(ADMIN_OVERRIDES.garments?.[garment.id]?.disabledColors || []);
    const blockedDesign = new Set(ADMIN_OVERRIDES.designs?.[design.id]?.disabledColors || []);
    const avail = garment.colors.filter((c) => !blockedGlobal.has(c) && !blockedGarment.has(c) && !blockedDesign.has(c));
    if (!avail.length) return [];
    if (design.specialEdition && Array.isArray(design.curatedColors) && design.curatedColors.length) {
      const valid = design.curatedColors.filter((c) => avail.includes(c));
      if (valid.length) return valid;
    }
    return avail;
  }

  // Configurator logic (Capa 2)
  function syncSelectionsForGarment(design, garment, opts) {
    const preferRecommendedColor = Boolean(opts && opts.preferRecommendedColor);
    // Cut
    if (!garment.cuts.some((c) => c.id === state.cfg.cutId)) {
      state.cfg.cutId = garment.cuts[0].id;
    }
    const activeCut = garment.cuts.find((c) => c.id === state.cfg.cutId) || garment.cuts[0];
    // Color (respecting Special Edition curated colors & supplier availability)
    const allowedColors = getAllowedColors(design, garment);
    if (!allowedColors.includes(state.cfg.color)) {
      if (preferRecommendedColor && allowedColors.length) {
        const pref = design.defaultColor && allowedColors.includes(design.defaultColor)
          ? design.defaultColor
          : design.recommendedColors.find((c) => allowedColors.includes(c));
        state.cfg.color = pref || allowedColors[0];
      } else {
        state.cfg.color = allowedColors[0] || "";
      }
    }
    // Size: keep current size if valid for this cut (even if outOfStock, so UI shows "Agotado" and blocks CTA)
    if (!activeCut.sizes.includes(state.cfg.size)) {
      const oosSet = getOutOfStockSizes(garment, state.cfg.color);
      if (activeCut.sizes.includes("M") && !oosSet.has("M")) {
        state.cfg.size = "M";
      } else {
        state.cfg.size = activeCut.sizes.find((s) => !oosSet.has(s)) || activeCut.sizes[0];
      }
    }
  }

  function openConfigurator(designId) {
    const design = getDesign(designId);
    if (!design) return;
    state.activeDesignId = design.id;
    const allowedGarments = getAllowedGarmentsForDesign(design);
    const preferredGarmentId = normalizeGarmentId(state.selectedBaseId || design.defaultBase || "oversize_250");
    state.cfg.garmentId = allowedGarments.some((g) => g.id === preferredGarmentId)
      ? preferredGarmentId
      : (allowedGarments.some((g) => g.id === design.defaultBase) ? design.defaultBase : allowedGarments[0].id);
    state.cfg.showAllColors = false;
    state.cfg.previewMode = "mockup";
    state.cfg.customLayers = [];
    const garment = getGarment(state.cfg.garmentId);
    state.cfg.cutId = garment.cuts[0].id;
    state.cfg.color = "";
    state.cfg.size = "";
    syncSelectionsForGarment(design, garment, { preferRecommendedColor: true });

    renderConfigurator();
    document.getElementById("config-modal").classList.add("open");
  }

  function renderConfigurator() {
    const design = getDesign(state.activeDesignId);
    const garment = getGarment(state.cfg.garmentId);
    syncSelectionsForGarment(design, garment);

    const activeCut = garment.cuts.find((c) => c.id === state.cfg.cutId) || garment.cuts[0];
    const price = getDesignPrice(design, garment);

    document.getElementById("cfg-kicker").textContent = `${design.code} · ${design.editionLabel.toUpperCase()} · ${design.subcollection.toUpperCase()}`;
    document.getElementById("cfg-title").textContent = design.title;
    document.getElementById("cfg-live-price").innerHTML = `${formatCOP(price)} <span class="live-half">· Separa con ${formatCOP(Math.round(price/2))}</span>`;
    document.getElementById("cfg-stamp-badge").textContent =
      (state.cfg.customLayers && state.cfg.customLayers.length > 1)
        ? `${state.cfg.customLayers.length} ESTAMPADOS 3D`
        : (design.tipo_estampado === "sencillo" || design.tipo_estampado === "sencilla" ? "SENCILLO · PECHO" : (design.frontMain ? "FULL · FRENTE" : "FULL · ESPALDA"));
    document.getElementById("cfg-design-story").textContent = design.story;

    // Preview stage: Prenda (Flat-lay) vs En Modelo vs Vista 3D
    const is3D = state.cfg.previewMode === "3d" || state.cfg.previewMode === "color";
    const isModel = state.cfg.previewMode === "model";
    document.getElementById("preview-btn-mockup").classList.toggle("active", !is3D && !isModel);
    const modelBtn = document.getElementById("preview-btn-model");
    if (modelBtn) modelBtn.classList.toggle("active", isModel);
    document.getElementById("preview-btn-color").classList.toggle("active", is3D);
    const previewVisual = document.getElementById("cfg-preview-visual");
    previewVisual.classList.toggle("mode-3d", is3D);
    previewVisual.classList.toggle("mode-model", !is3D && isModel);
    previewVisual.classList.toggle("mode-flatlay", !is3D && !isModel);
    if (!is3D) {
      const imgSrc = (isModel && design.modelUrl) ? design.modelUrl : design.mockupUrl;
      previewVisual.innerHTML = `<img class="mockup-img" src="${imgSrc}" alt="${design.title}" />`;
    } else {
      let frame = document.getElementById("cfg-studio-iframe");
      if (frame && frame.dataset.designId === design.id) {
        if (frame.contentWindow) {
          frame.contentWindow.postMessage({
            type: "sync",
            designId: design.id,
            garmentId: to3DGarmentId(garment.id),
            color: state.cfg.color
          }, "*");
        }
      } else {
        const qs = new URLSearchParams({
          embed: "1",
          design: design.id,
          garment: to3DGarmentId(garment.id),
          color: state.cfg.color
        }).toString();
        previewVisual.innerHTML = `<iframe id="cfg-studio-iframe" data-design-id="${design.id}" src="./studio3d.html?${qs}" title="Vista 3D ${design.title}" allow="accelerometer; gyroscope; magnetometer" style="width:100%;height:100%;border:0;border-radius:10px;background:#141518;"></iframe>`;
      }
    }

    // 1. Garments
    const garmentGrid = document.getElementById("cfg-garment-grid");
    garmentGrid.innerHTML = getAllowedGarmentsForDesign(design).map((g) => {
      const gp = getDesignPrice(design, g);
      const isActive = g.id === garment.id;
      return `
        <button class="garment-opt ${isActive ? "active" : ""}" data-garment-id="${g.id}" type="button">
          <div class="g-opt-top">
            <span class="g-opt-name">${g.name}</span>
            <span class="mono g-opt-badge">${g.badge}</span>
          </div>
          <div class="g-opt-spec">${g.fabric}</div>
          <div class="num g-opt-price">${formatCOP(gp)}</div>
        </button>
      `;
    }).join("");

    garmentGrid.querySelectorAll("[data-garment-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.cfg.garmentId = btn.dataset.garmentId;
        state.cfg.showAllColors = false;
        renderConfigurator();
      });
    });

    // 2. Cuts
    const cutBlock = document.getElementById("cfg-cut-block");
    const cutRow = document.getElementById("cfg-cut-row");
    if (garment.cuts.length > 1) {
      cutBlock.style.display = "flex";
      cutRow.innerHTML = garment.cuts.map((c) => `
        <button class="choice-chip ${c.id === activeCut.id ? "active" : ""}" data-cut-id="${c.id}" type="button">
          ${c.label}
        </button>
      `).join("");
      cutRow.querySelectorAll("[data-cut-id]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.cfg.cutId = btn.dataset.cutId;
          renderConfigurator();
        });
      });
    } else {
      cutBlock.style.display = "none";
    }

    // 3. Sizes
    const sizeRow = document.getElementById("cfg-size-row");
    sizeRow.innerHTML = activeCut.sizes.map((s) => {
      const oos = isSizeOutOfStock(garment, state.cfg.color, s);
      if (oos) {
        return `
          <button class="choice-chip is-oos ${s === state.cfg.size ? "is-selected-oos" : ""}" data-size="${s}" type="button" disabled aria-disabled="true">
            <span class="chip-size-txt">${s}</span>
            <span class="chip-oos-tag">Agotado</span>
          </button>
        `;
      }
      return `
        <button class="choice-chip ${s === state.cfg.size ? "active" : ""}" data-size="${s}" type="button">
          ${s}
        </button>
      `;
    }).join("");
    sizeRow.querySelectorAll("[data-size]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (btn.disabled || isSizeOutOfStock(garment, state.cfg.color, btn.dataset.size)) return;
        state.cfg.size = btn.dataset.size;
        renderConfigurator();
      });
    });

    const xxlNote = document.getElementById("cfg-xxl-internal-note");
    if (xxlNote) xxlNote.style.display = "none";

    // 4. Colors
    const allowedColors = getAllowedColors(design, garment);
    document.getElementById("cfg-color-name").textContent = state.cfg.color || "Sin stock";
    document.getElementById("cfg-color-note").textContent = !allowedColors.length
      ? "Temporalmente sin colores disponibles para esta base."
      : (design.specialEdition
        ? "★ Diseño Especial ON RAD4R: curado exclusivamente en colores que maximizan este arte."
        : garment.colorNote);

    const toggleAllBtn = document.getElementById("toggle-all-colors-btn");
    const recInGarment = design.recommendedColors.filter((c) => allowedColors.includes(c));
    const hasMoreColors = !design.specialEdition && allowedColors.length > 8;
    let visibleColors;
    if (hasMoreColors && !state.cfg.showAllColors) {
      // Recommended + guarantee active color is shown
      const baseList = recInGarment.length ? [...recInGarment] : allowedColors.slice(0, 6);
      if (state.cfg.color && !baseList.includes(state.cfg.color)) baseList.unshift(state.cfg.color);
      visibleColors = Array.from(new Set(baseList));
      toggleAllBtn.style.display = "inline-flex";
      toggleAllBtn.textContent = `Ver los ${allowedColors.length} colores`;
    } else if (hasMoreColors && state.cfg.showAllColors) {
      visibleColors = allowedColors;
      toggleAllBtn.style.display = "inline-flex";
      toggleAllBtn.textContent = "Ver solo recomendados";
    } else {
      visibleColors = allowedColors;
      toggleAllBtn.style.display = "none";
    }

    const swatchBox = document.getElementById("cfg-color-swatches");
    if (!allowedColors.length) {
      swatchBox.innerHTML = `<div style="font-size:12px; color:var(--muted);">Sin colores disponibles hoy para esta base.</div>`;
    } else {
      swatchBox.innerHTML = visibleColors.map((cName) => {
        const hex = COLORS_HEX[cName] || "#111116";
        const isRec = recInGarment.includes(cName);
        return `
          <button class="swatch-btn ${cName === state.cfg.color ? "active" : ""}" data-color-name="${cName}" type="button">
            <span class="swatch-dot" style="background:${hex};"></span>
            <span>${cName}${isRec && hasMoreColors && state.cfg.showAllColors ? " ★" : ""}</span>
          </button>
        `;
      }).join("");

      swatchBox.querySelectorAll("[data-color-name]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.cfg.color = btn.dataset.colorName;
          state.cfg.previewMode = "color";
          renderConfigurator();
        });
      });
    }

    // CTA
    const addBtn = document.getElementById("add-to-cart-btn");
    const comboOos = !allowedColors.length || !state.cfg.color || isSizeOutOfStock(garment, state.cfg.color, state.cfg.size);
    addBtn.disabled = comboOos;
    if (comboOos) {
      addBtn.textContent = !allowedColors.length
        ? "Sin colores disponibles hoy"
        : `Agotado (${state.cfg.color} · Talla ${state.cfg.size})`;
    } else {
      addBtn.textContent = `Agregar al carrito — ${formatCOP(price)}`;
    }
  }

  // Size Guide Modal
  function openSizeGuide(initialGuideKey) {
    state.activeGuideKey = initialGuideKey || "oversize_250";
    renderSizeGuideModal();
    document.getElementById("guide-modal").classList.add("open");
  }

  function renderSizeGuideModal() {
    const keys = [
      { key: "oversize_esencial", label: "Oversize Esencial" },
      { key: "clasica_hombre", label: "Clásica 250g Hombre" },
      { key: "clasica_dama", label: "Clásica 250g Dama" },
      { key: "oversize_250", label: "Oversize 250g" },
      { key: "boxy_250", label: "Boxy Fit 250g" },
      { key: "heavy_310", label: "Heavyweight 310g" }
    ];
    const tabsEl = document.getElementById("guide-tabs");
    tabsEl.innerHTML = keys.map((k) => `
      <button class="pill-btn ${k.key === state.activeGuideKey ? "active" : ""}" data-guide-key="${k.key}" type="button">
        ${k.label}
      </button>
    `).join("");

    tabsEl.querySelectorAll("[data-guide-key]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeGuideKey = btn.dataset.guideKey;
        renderSizeGuideModal();
      });
    });

    const guide = SIZE_GUIDES[state.activeGuideKey] || SIZE_GUIDES.oversize_250;
    const headHtml = guide.columns.map((c) => `<th>${c}</th>`).join("");
    const rowsHtml = guide.rows.map((r) => `<tr>${r.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("");

    document.getElementById("guide-content").innerHTML = `
      <div class="guide-card">
        <div style="font-size:15px; font-weight:900; margin-bottom:4px;">${guide.title}</div>
        <div class="guide-sub">${guide.subtitle}</div>
        <div class="table-scroll">
          <table class="size-table">
            <thead><tr>${headHtml}</tr></thead>
            <tbody>${rowsHtml}</tbody>
          </table>
        </div>
      </div>
    `;
  }

  // Cart & WhatsApp Order Text
  function getCartTotals() {
    const qty = state.cart.reduce((acc, item) => acc + item.qty, 0);
    const subtotal = state.cart.reduce((acc, item) => acc + item.unitPrice * item.qty, 0);
    const freeShipping = qty >= STORE_CONFIG.freeShippingMinQty;
    return { qty, subtotal, freeShipping };
  }

  function buildWhatsAppMessage(orderCode) {
    const { qty, subtotal, freeShipping } = getCartTotals();
    const lines = [
      orderCode
        ? `Hola ON RAD4R, quiero confirmar mi pedido #${orderCode} en Cali:`
        : "Hola ON RAD4R, quiero confirmar este pedido en Cali:",
      ""
    ];
    state.cart.forEach((item, idx) => {
      lines.push(
        `${idx + 1}. ${item.designCode} · ${item.designTitle} (${item.editionLabel})`,
        `   - Estampado: ${item.stampLabel}`,
        item.cmSpecs ? `   - Medidas DTF (cm): ${item.cmSpecs}` : null,
        `   - Prenda base: ${item.garmentName} | Corte: ${item.cutLabel}`,
        `   - Talla: ${item.size} | Color: ${item.color} | Cant: ${item.qty} | Total ítem: ${formatCOP(item.unitPrice * item.qty)}`
      );
    });
    const custName = (document.getElementById("cart-customer-name")?.value || "").trim();
    const custContact = (document.getElementById("cart-customer-contact")?.value || "").trim();
    const custAddr = (document.getElementById("cart-customer-address")?.value || "").trim();
    lines.push(
      "",
      orderCode ? `Código de pedido: #${orderCode}` : null,
      `Prendas totales: ${qty}`,
      `Subtotal: ${formatCOP(subtotal)}`,
      freeShipping
        ? "Envío en Cali: ¡Envío GRATIS en Cali desbloqueado! (2+ prendas)"
        : `Envío en Cali: A cargo del cliente (${STORE_CONFIG.shippingSingleRange})`,
      custName ? `Nombre: ${custName}` : null,
      custContact ? `WhatsApp / Tel: ${custContact}` : null,
      custAddr ? `Entrega / Barrio: ${custAddr}` : null,
      "Medio de pago preferido: Transferencia (Bancolombia / Nequi / Bre-B)"
    );
    return lines.filter((l) => l !== null).join("\n");
  }

  function buildWhatsAppUrl(orderCode) {
    const cleanNum = (state.whatsappNumber || "").replace(/\D/g, "");
    const encoded = encodeURIComponent(buildWhatsAppMessage(orderCode));
    return cleanNum ? `https://wa.me/${cleanNum}?text=${encoded}` : `https://wa.me/?text=${encoded}`;
  }

  function updateCartBadge() {
    const { qty } = getCartTotals();
    document.getElementById("cart-count-badge").textContent = String(qty);
  }

  function renderCartModal() {
    const { qty, subtotal, freeShipping } = getCartTotals();
    updateCartBadge();

    const shipBox = document.getElementById("cart-shipping-box");
    const shipTitle = document.getElementById("cart-ship-title");
    const shipSub = document.getElementById("cart-ship-sub");
    const shipFill = document.getElementById("cart-ship-fill");
    const listEl = document.getElementById("cart-items-list");
    const footEl = document.getElementById("cart-foot");

    shipBox.classList.toggle("unlocked", freeShipping);
    if (qty === 0) {
      shipTitle.textContent = "Tu carrito está vacío";
      shipSub.textContent = "Agrega 2 o más prendas para desbloquear ENVÍO GRATIS en Cali.";
      shipFill.style.width = "0%";
      listEl.innerHTML = `
        <div class="guide-card" style="text-align:center; padding:24px 14px;">
          <div style="font-weight:800; margin-bottom:6px;">Todavía no has armado ninguna prenda</div>
          <div style="font-size:13px; color:var(--muted);">Elige un diseño del catálogo y selecciona tu silueta y gramaje.</div>
        </div>
      `;
      footEl.style.display = "none";
      return;
    }

    if (qty === 1) {
      shipTitle.textContent = "Envío a cargo del cliente ($10.000 – $15.000 en Cali)";
      shipSub.textContent = "Agrega 1 prenda más y lleva ENVÍO GRATIS en Cali.";
      shipFill.style.width = "50%";
    } else {
      shipTitle.textContent = "¡Envío GRATIS en Cali desbloqueado!";
      shipSub.textContent = `Llevas ${qty} prendas: el domicilio en Cali corre por cuenta de ON RAD4R.`;
      shipFill.style.width = "100%";
    }

    listEl.innerHTML = state.cart.map((item, idx) => `
      <div class="cart-item">
        <img class="cart-item-img" src="${item.mockupUrl}" alt="${item.designTitle}" />
        <div class="cart-item-info">
          <div class="cart-item-title">${item.designTitle}</div>
          <div class="cart-item-meta">
            ${item.garmentName} · ${item.cutLabel} · Talla ${item.size} · ${item.color} · ${item.stampLabel}
          </div>
          <div class="cart-item-row">
            <div class="qty-ctrl">
              <button class="qty-btn" data-cart-dec="${idx}" type="button" aria-label="Disminuir cantidad">−</button>
              <span class="mono num qty-val">${item.qty}</span>
              <button class="qty-btn" data-cart-inc="${idx}" type="button" aria-label="Aumentar cantidad">+</button>
            </div>
            <div class="num cart-item-price">${formatCOP(item.unitPrice * item.qty)}</div>
          </div>
        </div>
      </div>
    `).join("");

    listEl.querySelectorAll("[data-cart-dec]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const i = Number(btn.dataset.cartDec);
        if (state.cart[i].qty > 1) {
          state.cart[i].qty -= 1;
        } else {
          state.cart.splice(i, 1);
        }
        saveCart();
        renderCartModal();
      });
    });

    listEl.querySelectorAll("[data-cart-inc]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const i = Number(btn.dataset.cartInc);
        state.cart[i].qty += 1;
        saveCart();
        renderCartModal();
      });
    });

    footEl.style.display = "block";
    document.getElementById("cart-qty-total").textContent = String(qty);
    document.getElementById("cart-ship-summary").textContent = freeShipping
      ? "GRATIS ($0)"
      : `Cliente (${STORE_CONFIG.shippingSingleRange})`;
    document.getElementById("cart-ship-summary").style.color = freeShipping ? "var(--success)" : "var(--text-soft)";
    document.getElementById("cart-subtotal-val").textContent = formatCOP(subtotal);
    document.getElementById("wa-checkout-btn").setAttribute("href", buildWhatsAppUrl());
  }

  // Wire Event Listeners
  function bindEvents() {
    document.querySelectorAll(".nav-tab").forEach((tab) => {
      tab.addEventListener("click", () => switchView(tab.dataset.view));
    });

    document.getElementById("hero-open-prices").addEventListener("click", () => switchView("prices"));

    document.getElementById("prices-open-guides").addEventListener("click", () => openSizeGuide("oversize_250"));

    document.getElementById("edition-filters").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-edition]");
      if (!btn) return;
      state.editionFilter = btn.dataset.edition;
      if (state.editionFilter !== "all") {
        state.expandedSections[state.editionFilter] = true;
      }
      document.querySelectorAll("#edition-filters .pill-btn").forEach((b) =>
        b.classList.toggle("active", b === btn)
      );
      renderCatalog();
    });

    const toggleAllBtn = document.getElementById("toggle-all-sections-btn");
    if (toggleAllBtn) {
      toggleAllBtn.addEventListener("click", () => {
        const keys = ["anime", "urbano", "pop", "musica", "minimalista"];
        const allOpen = keys.every((k) => state.expandedSections[k]);
        keys.forEach((k) => { state.expandedSections[k] = !allOpen; });
        renderCatalog();
      });
    }

    const shareBtn = document.getElementById("share-store-btn");
    if (shareBtn) {
      shareBtn.addEventListener("click", async () => {
        const url = window.location.href.split("#")[0];
        if (navigator.share) {
          try {
            await navigator.share({
              title: "ON RAD4R · Tienda DTF Cali",
              text: "Mira el catálogo oficial de camisetas DTF mate ON RAD4R en Cali:",
              url
            });
            return;
          } catch (_) {}
        }
        try { await navigator.clipboard.writeText(url); } catch (_) {}
        showToast("Link de la tienda copiado");
      });
    }

    document.getElementById("stamp-filters").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-stamp]");
      if (!btn) return;
      state.stampFilter = btn.dataset.stamp;
      document.querySelectorAll("#stamp-filters .mini-pill").forEach((b) =>
        b.classList.toggle("active", b === btn)
      );
      renderCatalog();
    });

    // Configurator controls
    document.getElementById("close-config-btn").addEventListener("click", () => {
      document.getElementById("config-modal").classList.remove("open");
    });
    document.getElementById("config-modal").addEventListener("click", (e) => {
      if (e.target.id === "config-modal") e.target.classList.remove("open");
    });

    document.getElementById("preview-btn-mockup").addEventListener("click", () => {
      state.cfg.previewMode = "mockup";
      renderConfigurator();
    });
    const previewModelBtn = document.getElementById("preview-btn-model");
    if (previewModelBtn) {
      previewModelBtn.addEventListener("click", () => {
        state.cfg.previewMode = "model";
        renderConfigurator();
      });
    }
    document.getElementById("preview-btn-color").addEventListener("click", () => {
      state.cfg.previewMode = "3d";
      renderConfigurator();
    });

    window.addEventListener("message", (ev) => {
      if (!ev.data) return;
      if (ev.data.type === "toggleStudioFullscreen") {
        const vs = document.getElementById("view-studio");
        if (vs) vs.classList.toggle("is-fullscreen", Boolean(ev.data.active));
        return;
      }
      if (ev.data.type === "set-theme" && (ev.data.theme === "light" || ev.data.theme === "dark")) {
        applyTheme(ev.data.theme, false);
        try { localStorage.setItem("onrad4r_theme", ev.data.theme); } catch (_) {}
        return;
      }
      if (ev.data.type !== "studioLayers" || !Array.isArray(ev.data.layers)) return;
      state.cfg.customLayers = ev.data.layers;
      const badge = document.getElementById("cfg-stamp-badge");
      if (badge && state.cfg.customLayers.length > 1) {
        badge.textContent = `${state.cfg.customLayers.length} ESTAMPADOS 3D`;
      }
    });

    document.getElementById("toggle-all-colors-btn").addEventListener("click", () => {
      state.cfg.showAllColors = !state.cfg.showAllColors;
      renderConfigurator();
    });

    document.getElementById("open-size-guide-btn").addEventListener("click", () => {
      const garment = getGarment(state.cfg.garmentId);
      const cut = garment.cuts.find((c) => c.id === state.cfg.cutId) || garment.cuts[0];
      openSizeGuide(cut.guideKey);
    });

    document.getElementById("add-to-cart-btn").addEventListener("click", () => {
      const design = getDesign(state.activeDesignId);
      const garment = getGarment(state.cfg.garmentId);
      const allowedColors = getAllowedColors(design, garment);
      if (!allowedColors.length || !state.cfg.color || isSizeOutOfStock(garment, state.cfg.color, state.cfg.size)) {
        return;
      }
      const cut = garment.cuts.find((c) => c.id === state.cfg.cutId) || garment.cuts[0];
      const unitPrice = getDesignPrice(design, garment);
      let stampLabel = design.tipo_estampado === "sencillo" || design.tipo_estampado === "sencilla" ? "Sencillo (Pecho)" : (design.frontMain ? "Full (Frente)" : "Full (Espalda)");
      let cmSpecs = "";
      if (state.cfg.customLayers && state.cfg.customLayers.length >= 1) {
        const sideMap = { front: "Frente", back: "Espalda", left: "Costado Izq", right: "Costado Der" };
        stampLabel = state.cfg.customLayers
          .map((l) => `${sideMap[l.side] || l.side}: ${l.name}`)
          .join(" + ");
        cmSpecs = state.cfg.customLayers
          .map((l) => l.wCm
            ? `${sideMap[l.side] || l.side} (${l.name}): ${l.wCm}×${l.hCm} cm · a ${l.fromCollarCm} cm del cuello, ${l.horiz}`
            : `${sideMap[l.side] || l.side}: ${l.name} (${l.scale || 90}%)`)
          .join(" | ");
      }

      const key = `${design.id}__${garment.id}__${cut.id}__${state.cfg.size}__${state.cfg.color}__${stampLabel}__${cmSpecs}`;
      const existing = state.cart.find((item) => item.key === key);
      if (existing) {
        existing.qty += 1;
      } else {
        state.cart.push({
          key,
          designId: design.id,
          designCode: design.code,
          designTitle: design.title,
          editionLabel: design.editionLabel,
          stampLabel,
          cmSpecs,
          garmentId: garment.id,
          garmentName: garment.name,
          cutLabel: cut.label,
          size: state.cfg.size,
          color: state.cfg.color,
          unitPrice,
          mockupUrl: design.mockupUrl,
          qty: 1
        });
      }
      saveCart();
      updateCartBadge();
      document.getElementById("config-modal").classList.remove("open");
      showToast("Agregado al carrito");
      renderCartModal();
      document.getElementById("cart-modal").classList.add("open");
    });

    // Guide modal
    document.getElementById("close-guide-btn").addEventListener("click", () => {
      document.getElementById("guide-modal").classList.remove("open");
    });
    document.getElementById("guide-modal").addEventListener("click", (e) => {
      if (e.target.id === "guide-modal") e.target.classList.remove("open");
    });

    // Cart modal
    document.getElementById("open-cart-btn").addEventListener("click", () => {
      renderCartModal();
      document.getElementById("cart-modal").classList.add("open");
    });
    document.getElementById("close-cart-btn").addEventListener("click", () => {
      document.getElementById("cart-modal").classList.remove("open");
    });
    document.getElementById("cart-modal").addEventListener("click", (e) => {
      if (e.target.id === "cart-modal") e.target.classList.remove("open");
    });

    document.getElementById("copy-order-btn").addEventListener("click", async () => {
      const txt = buildWhatsAppMessage();
      try {
        await navigator.clipboard.writeText(txt);
        showToast("Pedido copiado al portapapeles");
      } catch (_) {
        const ta = document.createElement("textarea");
        ta.value = txt;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
        showToast("Pedido copiado al portapapeles");
      }
    });

    const themeBtn = document.getElementById("toggle-theme-btn");
    if (themeBtn) {
      themeBtn.addEventListener("click", () => {
        const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(next);
        try {
          localStorage.setItem("onrad4r_theme", next);
        } catch (_) {}
        showToast(next === "dark" ? "Modo oscuro activado" : "Modo claro activado");
      });
    }
  }

  function applyTheme(mode, notifyIframe = true) {
    const isDark = mode === "dark";
    document.documentElement.setAttribute("data-theme", isDark ? "dark" : "light");
    const btn = document.getElementById("toggle-theme-btn");
    if (btn) btn.textContent = isDark ? "☀" : "☾";
    const logo = document.getElementById("brand-logo");
    if (logo) logo.src = isDark ? "./assets/logos/logo_negativo.png" : "./assets/logos/logo_negro.png";
    if (notifyIframe) {
      const sf = document.getElementById("studio-frame");
      if (sf && sf.contentWindow) {
        sf.contentWindow.postMessage({ type: "set-theme", theme: isDark ? "dark" : "light" }, "*");
      }
    }
  }


  // ==================== STICKY CURTAIN HERO + ADAPTIVE SCROLL RECENTERING ====================
  function initNgHero() {
    const hero = document.getElementById("ng-hero");
    const sheet = document.getElementById("ng-store-sheet");
    const dock = document.getElementById("store-dock");
    if (!hero) return;

    const canvas = document.getElementById("ng-radar-bg");
    const ctx = canvas ? canvas.getContext("2d") : null;
    const rig = document.getElementById("ng-crystal-rig");
    const heroCenter = document.getElementById("ng-hero-center");
    const heroSubmeta = document.getElementById("ng-hero-submeta");
    const heroTop = document.getElementById("ng-hero-top");
    const axisH = document.getElementById("ng-axis-h");
    const logoWrap = document.getElementById("ng-giant-logo-wrap");
    const brandLogo = document.getElementById("brand-logo");

    let rafId = null;
    let isRunning = false;
    let W = 0, H = 0, t = 0;
    let scrollP = 0; // 0 = full hero visible, 1 = catalog sheet completely covers hero
    const mouse = { x: 0.5, y: 0.5, tx: 0.5, ty: 0.5 };
    const pulses = [];
    const dots = Array.from({ length: 34 }, (_, i) => ({
      x: Math.random(),
      y: Math.random(),
      vy: -0.00018 - Math.random() * 0.00028,
      r: 0.7 + Math.random() * 1.1,
      col: i % 9 === 0 ? "rgba(168,85,247,0.62)" : (i % 13 === 0 ? "rgba(34,211,238,0.58)" : "rgba(255,255,255,0.2)")
    }));

    function resize() {
      if (!canvas || !ctx) return;
      const rect = hero.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = Math.max(1, rect.width);
      H = Math.max(1, rect.height);
      canvas.width = W * dpr;
      canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function triggerBurst(nx, ny) {
      pulses.push({ x: nx * W, y: ny * H, r: 10, maxR: Math.max(W, H) * 0.72, alpha: 0.65 });
      const gs = hero.querySelector(".ng-glitch-slot");
      if (gs) {
        gs.classList.add("tap-burst");
        setTimeout(() => gs.classList.remove("tap-burst"), 240);
      }
    }

    function applyScrollCurtain() {
      const heroH = Math.max(1, hero.offsetHeight - 20);
      const y = Math.max(0, window.scrollY || window.pageYOffset || 0);
      const p = Math.min(1, y / heroH);
      scrollP = p;

      // Exact vertical shift to stay centered inside the shrinking visible window above the rising catalog sheet
      const centerShiftY = -(y * 0.5);

      // Smoothly shrink title from 1.0 -> 0.50 as the window compresses, then fade cleanly at the very end (p > 0.82)
      const titleScale = 1 - p * 0.50;
      const titleOpacity = p < 0.80 ? 1 : Math.max(0, 1 - (p - 0.80) / 0.18);
      if (heroCenter) {
        heroCenter.style.transform = `translate3d(0, ${centerShiftY.toFixed(1)}px, 0) scale(${titleScale.toFixed(3)})`;
        heroCenter.style.opacity = titleOpacity.toFixed(3);
      }

      // Fade out slogan + subclaim early (p: 0.18 -> 0.48) so only the compact title + tiny background remain in the narrow strip
      const subOpacity = Math.max(0, 1 - Math.max(0, p - 0.14) / 0.34);
      if (heroSubmeta) {
        heroSubmeta.style.opacity = subOpacity.toFixed(3);
        heroSubmeta.style.transform = `translate3d(0, ${(p * -12).toFixed(1)}px, 0)`;
      }

      // Gently fade the top coord bar when window gets very tight (p: 0.55 -> 0.82)
      const topOpacity = Math.max(0, 1 - Math.max(0, p - 0.52) / 0.30);
      if (heroTop) {
        heroTop.style.opacity = topOpacity.toFixed(3);
      }

      // Re-center horizontal crosshair line with the shrinking window
      if (axisH) {
        axisH.style.transform = `translate3d(0, ${centerShiftY.toFixed(1)}px, 0)`;
        axisH.style.opacity = titleOpacity.toFixed(3);
      }

      // Toggle flat sticky topbar corners once the sheet reaches the top
      if (dock) {
        dock.classList.toggle("is-stuck", p >= 0.96);
      }

      // Auto-pause canvas animation once hero is completely covered (0% GPU while browsing catalog/3D!)
      if (p >= 1) {
        stopLoop();
      } else {
        startLoop();
      }
    }

    function draw() {
      if (!isRunning) return;
      rafId = requestAnimationFrame(draw);
      t += 0.0075;
      mouse.x += (mouse.tx - mouse.x) * 0.065;
      mouse.y += (mouse.ty - mouse.y) * 0.065;

      const dx = mouse.x - 0.5;
      const dy = mouse.y - 0.5;
      const p = scrollP;
      const y = Math.min(H, Math.max(0, window.scrollY || window.pageYOffset || 0));
      const centerShiftY = -(y * 0.5);

      if (rig) {
        const tiltDamp = 1 - p * 0.65;
        const ry = (dx * 26 + Math.sin(t * 1.15) * 9.0) * tiltDamp;
        const rx = (-dy * 16 + Math.cos(t * 0.9) * 4.2) * tiltDamp;
        rig.style.transform = `rotateY(${ry.toFixed(2)}deg) rotateX(${rx.toFixed(2)}deg)`;
      }

      // Background isotipo shrinks (1.0 -> 0.40) and re-centers inside the shrinking slice!
      if (logoWrap) {
        const logoScale = 1 - p * 0.60;
        const logoOpacity = p < 0.78 ? 1 : Math.max(0, 1 - (p - 0.78) / 0.20);
        logoWrap.style.transform = `translate3d(${(dx * 20 * (1 - p)).toFixed(1)}px, ${(centerShiftY + dy * 14 * (1 - p)).toFixed(1)}px, 0) scale(${logoScale.toFixed(3)})`;
        logoWrap.style.opacity = logoOpacity.toFixed(3);
      }
      if (!ctx) return;

      ctx.fillStyle = "#05050A";
      ctx.fillRect(0, 0, W, H);

      const cx = W * 0.5 + dx * 18 * (1 - p);
      const cy = Math.max(24, H * 0.5 + centerShiftY + dy * 12 * (1 - p));
      const ringScale = 1 - p * 0.56;

      const gx = mouse.x * W, gy = Math.max(24, mouse.y * H + centerShiftY * 0.6);
      const grad = ctx.createRadialGradient(gx, gy, 8, gx, gy, Math.max(W, H) * 0.52 * ringScale);
      grad.addColorStop(0, "rgba(168, 85, 247, 0.16)");
      grad.addColorStop(0.45, "rgba(34, 211, 238, 0.045)");
      grad.addColorStop(1, "rgba(5, 5, 10, 0)");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, W, H);

      const baseR = Math.min(W, H) * 0.30 * ringScale;
      for (let i = 1; i <= 4; i++) {
        const rad = baseR * i * 0.84 + Math.sin(t + i) * 2.5;
        ctx.beginPath();
        ctx.arc(cx, cy, Math.max(4, rad), 0, Math.PI * 2);
        ctx.strokeStyle = i === 2 ? "rgba(168, 85, 247, 0.17)" : "rgba(255, 255, 255, 0.045)";
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(t * 0.55);
      const sweep = ctx.createLinearGradient(0, 0, baseR * 3.1, 0);
      sweep.addColorStop(0, "rgba(34, 211, 238, 0.22)");
      sweep.addColorStop(1, "rgba(34, 211, 238, 0)");
      ctx.strokeStyle = sweep;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(baseR * 3.1, 0);
      ctx.stroke();
      ctx.restore();

      for (let i = pulses.length - 1; i >= 0; i--) {
        const pt = pulses[i];
        pt.r += (pt.maxR - pt.r) * 0.055;
        pt.alpha *= 0.94;
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(34, 211, 238, ${pt.alpha.toFixed(3)})`;
        ctx.lineWidth = 1.5;
        ctx.stroke();
        if (pt.alpha < 0.015) pulses.splice(i, 1);
      }

      dots.forEach((d) => {
        d.y += d.vy;
        if (d.y < 0) { d.y = 1; d.x = Math.random(); }
        ctx.fillStyle = d.col;
        ctx.beginPath();
        ctx.arc(d.x * W, d.y * H, d.r, 0, Math.PI * 2);
        ctx.fill();
      });
    }

    function startLoop() {
      if (isRunning) return;
      isRunning = true;
      resize();
      draw();
    }

    function stopLoop() {
      isRunning = false;
      if (rafId) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
    }

    window.addEventListener("scroll", applyScrollCurtain, { passive: true });
    window.addEventListener("resize", () => {
      if (isRunning) resize();
      applyScrollCurtain();
    });
    hero.addEventListener("mousemove", (e) => {
      const r = hero.getBoundingClientRect();
      mouse.tx = (e.clientX - r.left) / Math.max(1, r.width);
      mouse.ty = (e.clientY - r.top) / Math.max(1, r.height);
    });
    hero.addEventListener("touchmove", (e) => {
      if (!e.touches[0]) return;
      const r = hero.getBoundingClientRect();
      mouse.tx = (e.touches[0].clientX - r.left) / Math.max(1, r.width);
      mouse.ty = (e.touches[0].clientY - r.top) / Math.max(1, r.height);
    }, { passive: true });
    hero.addEventListener("click", (e) => {
      if (e.target.closest("button")) return;
      const r = hero.getBoundingClientRect();
      triggerBurst((e.clientX - r.left) / Math.max(1, r.width), (e.clientY - r.top) / Math.max(1, r.height));
    });

    function scrollToStore() {
      if (!sheet) return;
      window.scrollTo({ top: Math.max(0, hero.offsetHeight - 20), behavior: "smooth" });
    }

    if (brandLogo) {
      brandLogo.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    // Tapping Catálogo / Vitrina 3D / Carta de Precios while on the hero smoothly glides the catalog sheet over the cover!
    document.querySelectorAll(".nav-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        const targetY = Math.max(0, hero.offsetHeight - 20);
        if (window.scrollY < targetY - 24) {
          scrollToStore();
        }
      });
    });

    applyScrollCurtain();
  }

  // Init (Obsidian Dark Mode by default)
  let savedTheme = "dark";
  try {
    savedTheme = localStorage.getItem("onrad4r_theme") || "dark";
  } catch (_) {}
  applyTheme(savedTheme);
  function initCloudSync() {
    let attached = false;
    function attach(cloud) {
      if (attached || !cloud || !cloud.isConfigured) return;
      attached = true;
      cloud.subscribeOverrides((clean) => {
        ADMIN_OVERRIDES = Object.assign(
          { disabledColorsGlobal: [], disabledSizesGlobal: [], garments: {}, designs: {} },
          clean
        );
        if (clean.whatsappNumber) state.whatsappNumber = clean.whatsappNumber;
        renderBasesStrip();
        renderFeatured();
        renderCatalog();
        updateEditionFilterCounts();
        renderPricesView();
        if (document.getElementById("config-modal")?.classList.contains("open") && state.activeDesignId) {
          renderConfigurator();
        }
      });
      cloud.subscribeCatalogDesigns((list) => {
        CLOUD_DESIGNS = Array.isArray(list) ? list : [];
        renderFeatured();
        renderCatalog();
        updateEditionFilterCounts();
      });
    }
    if (window.ON_RAD4R_CLOUD) {
      attach(window.ON_RAD4R_CLOUD);
    } else {
      window.addEventListener("onrad4r-cloud-ready", (ev) => attach(ev.detail || window.ON_RAD4R_CLOUD), { once: true });
    }
  }

  renderBasesStrip();
  renderFeatured();
  renderCatalog();
  updateEditionFilterCounts();
  renderPricesView();
  updateCartBadge();
  bindEvents();
  initNgHero();
  initCloudSync();
})();
