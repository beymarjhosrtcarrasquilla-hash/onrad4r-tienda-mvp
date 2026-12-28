// Datos internos exclusivos del Portal Admin ON RAD4R (nunca cargar en index.html público).
(function () {
  const data = window.ON_RAD4R_DATA;
  if (!data) return;

  const INTERNAL_GARMENTS_META = {
    oversize_esencial: {
      supplierInternal: "Positex 801191",
      supplierKey: "positex",
      cost: 22220,
      moq: 6,
      fallback: "Aritex 804310"
    },
    clasica_250: {
      supplierInternal: "Aritex 804462 / Bocatto Dama",
      supplierKey: "aritex",
      cost: 27900,
      moq: 6,
      fallback: "Positex 801323 / Peruano Dama"
    },
    oversize_250: {
      supplierInternal: "Aritex 804310 (230g 100% Algodon)",
      supplierKey: "aritex",
      cost: 27600,
      moq: 6,
      fallback: "Urbantex Qatar 250g"
    },
    boxy_250: {
      supplierInternal: "Urbantex Boxy 250g",
      supplierKey: "urbantex",
      cost: 38000,
      moq: 4,
      fallback: "Urbantex Qatar 250g"
    },
    heavy_310: {
      supplierInternal: "Urbantex 310g",
      supplierKey: "urbantex",
      cost: 48000,
      moq: 4,
      fallback: null
    },
    acid_wash_250: {
      supplierInternal: "Urbantex Acid Wash 250g",
      supplierKey: "urbantex",
      cost: 56000,
      moq: 4,
      fallback: null
    }
  };

  if (Array.isArray(data.GARMENTS)) {
    data.GARMENTS = data.GARMENTS.map((g) => Object.assign({}, g, INTERNAL_GARMENTS_META[g.id] || {}));
  }

  data.SUPPLIERS_DIRECTORY = {
    urbantex: {
      id: "urbantex",
      name: "Urbantex",
      whatsapp: "+573228592239",
      web: "https://urbantex.shop",
      moq: 4
    },
    aritex: {
      id: "aritex",
      name: "Aritex",
      whatsapp: "+573105088489",
      web: "https://aritex.com.co",
      moq: 6
    },
    positex: {
      id: "positex",
      name: "Positex",
      whatsapp: "+573206188573",
      web: "https://positex.co",
      moq: 6
    },
    bocatto: {
      id: "bocatto",
      name: "Bocatto",
      web: "https://www.bocattobasicos.com",
      linktree: "https://linktr.ee/bocattoo"
    }
  };
})();
