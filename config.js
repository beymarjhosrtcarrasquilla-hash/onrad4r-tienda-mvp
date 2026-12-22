// Configuración centralizada ON RAD4R — Catálogo Web MVP (Cali) · Bases 100% Algodón Peruano + Estampado DTF Mate.

window.ON_RAD4R_DATA = {
  STORE_CONFIG: {
    brandName: "ON RAD4R",
    brandVariants: ["ON RAD4R", "RAD4R", "RAD", "4R"],
    // WhatsApp comercial activo (+57 321 626 1452).
    // También editable en vivo desde la pestaña interna "Kit & Config".
    whatsappNumber: "573216261452",
    city: "Cali, Valle del Cauca",
    shippingSingleRange: "$10.000 – $15.000",
    freeShippingMinQty: 2,
    deliveryEta: "1–3 días hábiles en Cali",
    paymentNote: "Transferencia Bancolombia / Nequi / Bre-B sin recargos",
    privatePreviewMode: true
  },

  COLORS_HEX: {
    "Negro": "#111116",
    "Blanco": "#F5F5F4",
    "Beige": "#E2D5BE",
    "Rojo": "#C81E2B",
    "Gris Jaspe": "#A8ADB5",
    "Gris Medio": "#787D86",
    "Gris Oscuro": "#383B42",
    "Azul Celeste": "#67B7E1",
    "Azul Rey": "#1D4ED8",
    "Azul Oscuro": "#172554",
    "Verde Menta": "#6EE7B7",
    "Verde Seco": "#6E856B",
    "Verde Antioquia": "#15803D",
    "Verde Militar": "#4B5939",
    "Verde Botella": "#1B4332",
    "Palo de Rosa": "#D8A1A6",
    "Rosa Viejo": "#B36A78",
    "Lila": "#C4B5FD",
    "Mostaza": "#D49B1A",
    "Amarillo Pastel": "#FDE68A",
    "Amarillo Vivo": "#FACC15",
    "Vinotinto": "#5E1B28",
    "Tabaco": "#5C4033",
    "Habano": "#A6825C",
    "Hueso": "#EFECE6",
    "Arena": "#D6C5A9",
    "Terracota": "#B85A3F",
    "Acid Carbón": "#2D2E33",
    "Acid Arena": "#C4B094"
  },

  GARMENTS: [
    {
      id: "oversize_esencial",
      code: "01",
      active: true,
      name: "Oversize Esencial",
      shortName: "Oversize Esencial",
      badge: "★ FRESCA & LIVIANA",
      fabric: "100% Algodón · Suelta clásica y fresca",
      description: "100% algodón cómodo de uso diario en Cali con acabado DTF mate.",
      supplierInternal: "Positex 801191",
      supplierKey: "positex",
      cost: 22220,
      moq: 6,
      fallback: "Aritex 804310",
      priceSencilla: 55000,
      priceFull: 65000,
      colorNote: "14 tonos disponibles según stock diario",
      cuts: [
        { id: "unisex", label: "Hombre / Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_esencial" },
        { id: "dama", label: "Dama (Horma suave)", sizes: ["S", "M", "L", "XL"], guideKey: "clasica_dama" }
      ],
      colors: [
        "Negro", "Blanco", "Hueso", "Beige", "Arena", "Gris Jaspe", "Gris Medio",
        "Gris Oscuro", "Tabaco", "Terracota", "Azul Celeste", "Azul Oscuro",
        "Verde Militar", "Vinotinto"
      ],
      outOfStock: {}
    },
    {
      id: "clasica_250",
      code: "02",
      active: true,
      name: "Clásica Regular",
      shortName: "Clásica Regular",
      badge: "★★ CLÁSICA PERUANA",
      fabric: "100% Algodón Peruano · Corte recto tradicional",
      description: "Algodón peruano fresco y suave al tacto. Disponible en corte Hombre Clásica y Dama Especial.",
      supplierInternal: "Aritex 804462 / Bocatto Dama",
      supplierKey: "aritex",
      cost: 27900,
      moq: 6,
      fallback: "Positex 801323 / Peruano Dama",
      priceSencilla: 60000,
      priceFull: 70000,
      colorNote: "12 tonos en 100% Algodón Peruano 250g y corte Dama",
      cuts: [
        { id: "hombre", label: "Hombre Clásica", sizes: ["S", "M", "L", "XL"], guideKey: "clasica_hombre" },
        { id: "dama", label: "Dama Especial", sizes: ["S", "M", "L", "XL"], guideKey: "clasica_dama" }
      ],
      colors: [
        "Negro", "Blanco", "Hueso", "Beige", "Gris Jaspe", "Gris Oscuro",
        "Rojo", "Vinotinto", "Palo de Rosa", "Azul Celeste", "Verde Seco", "Terracota"
      ],
      outOfStock: {}
    },
    {
      id: "oversize_250",
      code: "03",
      active: true,
      featured: true,
      name: "Oversize 250g",
      shortName: "Oversize 250g",
      badge: "★★★ RECOMENDADA",
      fabric: "100% Algodón 250g · Cuello firme streetwear",
      description: "Nuestra oversize más pedida: 100% algodón grueso, cuello ancho firme y caída streetwear.",
      supplierInternal: "Urbantex Qatar 250g",
      supplierKey: "urbantex",
      cost: 30000,
      moq: 4,
      fallback: "Aritex 804477 / Aritex 804310",
      priceSencilla: 70000,
      priceFull: 80000,
      colorNote: "7 tonos streetwear",
      cuts: [
        { id: "unisex", label: "Hombre / Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_250" },
        { id: "dama", label: "Dama (Oversize)", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_250" }
      ],
      colors: ["Negro", "Blanco", "Hueso", "Beige", "Gris Oscuro", "Verde Botella", "Azul Oscuro"],
      outOfStock: {}
    },
    {
      id: "boxy_250",
      code: "04",
      active: true,
      name: "Boxy Fit 250g",
      shortName: "Boxy Fit 250g",
      badge: "★★★ STREETWEAR",
      fabric: "100% Algodón Peruano 250g · Ancha y corta",
      description: "Corte cuadrado contemporáneo más ancho y ligeramente más corto en algodón peruano.",
      supplierInternal: "Urbantex Boxy 250g",
      supplierKey: "urbantex",
      cost: 38000,
      moq: 4,
      fallback: "Urbantex Qatar 250g",
      priceSencilla: 85000,
      priceFull: 95000,
      colorNote: "5 tonos esenciales en corte Boxy",
      cuts: [
        { id: "boxy", label: "Hombre / Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "boxy_250" },
        { id: "dama", label: "Dama (Boxy Fit)", sizes: ["S", "M", "L", "XL"], guideKey: "boxy_250" }
      ],
      colors: ["Negro", "Blanco", "Beige", "Gris Oscuro", "Tabaco"],
      outOfStock: {}
    },
    {
      id: "heavy_310",
      code: "05",
      active: true,
      name: "Heavyweight 310g",
      shortName: "Heavy 310g",
      badge: "★★★★ TOP PREMIUM",
      fabric: "100% Algodón Peruano 310g · Edición Pro",
      description: "Nuestro máximo grosor de colección en 100% algodón peruano: estructura firme y presencia premium.",
      supplierInternal: "Urbantex 310g",
      supplierKey: "urbantex",
      cost: 48000,
      moq: 4,
      fallback: null,
      priceSencilla: 95000,
      priceFull: 105000,
      colorNote: "4 tonos esenciales de colección Heavyweight",
      cuts: [
        { id: "unisex", label: "Hombre / Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "heavy_310" },
        { id: "dama", label: "Dama (Oversize Pro)", sizes: ["S", "M", "L", "XL"], guideKey: "heavy_310" }
      ],
      colors: ["Negro", "Blanco", "Hueso", "Tabaco"],
      outOfStock: {}
    },
    {
      id: "acid_wash_250",
      code: "06",
      active: false,
      name: "Acid Wash 250g",
      shortName: "Acid Wash 250g",
      badge: "DROP ESPECIAL",
      fabric: "100% Algodón Peruano 250 g/m² · Lavado Acid Wash",
      description: "Edición limitada para drops especiales con efecto vintage acid wash sobre 100% algodón peruano de 250 g/m².",
      supplierInternal: "Urbantex Acid Wash 250g",
      supplierKey: "urbantex",
      cost: 56000,
      moq: 4,
      fallback: null,
      priceSencilla: 95000,
      priceFull: 105000,
      colorNote: "Disponible únicamente en drops especiales",
      cuts: [
        { id: "unisex", label: "Oversize Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_250" }
      ],
      colors: ["Acid Carbón", "Acid Arena"],
      outOfStock: {}
    }
  ],

  // Uso exclusivo de admin.html (nunca exponer en UI de cliente)
  SUPPLIERS_DIRECTORY: {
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
  },

  SIZE_GUIDES: {
    oversize_esencial: {
      title: "Oversize Esencial (Unisex)",
      subtitle: "Referencia de medidas en centímetros sobre prenda plana (tolerancia ±1.5 cm).",
      columns: ["Talla", "Ancho", "Largo", "Hombro"],
      rows: [
        ["S", "52 cm", "70 cm", "48 cm"],
        ["M", "55 cm", "72 cm", "50 cm"],
        ["L", "58 cm", "74 cm", "52 cm"],
        ["XL", "61 cm", "76 cm", "54 cm"]
      ]
    },
    clasica_hombre: {
      title: "Clásica 250g · Hombre",
      subtitle: "100% Algodón Peruano 250 g/m² de corte regular clásico. Medidas aproximadas en cm.",
      columns: ["Talla", "Ancho", "Largo", "Hombro"],
      rows: [
        ["S", "48 cm", "68 cm", "42 cm"],
        ["M", "51 cm", "70 cm", "44 cm"],
        ["L", "54 cm", "72 cm", "46 cm"],
        ["XL", "57 cm", "74 cm", "48 cm"]
      ]
    },
    clasica_dama: {
      title: "Clásica 250g · Dama Especial",
      subtitle: "Corte femenino entallado y siluetas especiales Dama. Medidas aproximadas en cm.",
      columns: ["Talla", "Busto", "Cintura", "Largo"],
      rows: [
        ["S", "40 cm", "37 cm", "58 cm"],
        ["M", "42 cm", "39 cm", "60 cm"],
        ["L", "45 cm", "42 cm", "62 cm"],
        ["XL", "48 cm", "45 cm", "64 cm"]
      ]
    },
    oversize_250: {
      title: "Oversize 250g (Cuello RIB 2.5 cm)",
      subtitle: "Alto gramaje 250 g/m² · Costura a 4 hilos · Fit amplio de hombro caído.",
      columns: ["Talla", "Ancho", "Largo", "Hombro"],
      rows: [
        ["S", "54 cm", "71 cm", "50 cm"],
        ["M", "57 cm", "73 cm", "52 cm"],
        ["L", "60 cm", "75 cm", "55 cm"],
        ["XL", "63 cm", "77 cm", "57 cm"]
      ]
    },
    boxy_250: {
      title: "Boxy Fit 250g (100% Algodón Peruano)",
      subtitle: "Corte cuadrado streetwear: más ancho de pecho y ligeramente más corto.",
      columns: ["Talla", "Ancho", "Largo", "Hombro"],
      rows: [
        ["S", "55 cm", "65 cm", "52 cm"],
        ["M", "58 cm", "67 cm", "54 cm"],
        ["L", "61 cm", "69 cm", "56 cm"],
        ["XL", "64 cm", "71 cm", "58 cm"]
      ]
    },
    heavy_310: {
      title: "Heavyweight 310g (Extra Pesada)",
      subtitle: "100% Algodón Peruano 310 g/m² con estructura firme. Medidas aproximadas en cm.",
      columns: ["Talla", "Ancho", "Largo", "Hombro"],
      rows: [
        ["S", "56 cm", "71 cm", "52 cm"],
        ["M", "59 cm", "73 cm", "54 cm"],
        ["L", "62 cm", "75 cm", "57 cm"],
        ["XL", "65 cm", "77 cm", "59 cm"]
      ]
    }
  },

  CATEGORIES: [
    { id: "anime", label: "Anime & Manga" },
    { id: "urbano", label: "Urbano / Oriental & Cyber" },
    { id: "pop", label: "Cultura Pop & Retro" },
    { id: "musica", label: "Música, Hip-Hop & Calle" },
    { id: "minimalista", label: "Minimalista, Culto & Frases" }
  ],

  DESIGNS: [],

  MEDIA_KIT: [
    {
      id: "carta-story",
      category: "Carta de Precios",
      title: "Carta de Precios · Story (9:16)",
      sizeLabel: "1080 × 1920 px · Estados WhatsApp / IG",
      thumbUrl: "./media/thumbs/carta_precios_on_rad4r_story.jpg",
      url: "./media/carta_precios/carta_precios_on_rad4r_story.png",
      filename: "carta_precios_on_rad4r_story.png"
    },
    {
      id: "carta-feed",
      category: "Carta de Precios",
      title: "Carta de Precios · Feed (4:5)",
      sizeLabel: "1080 × 1350 px · Post / Chat Directo",
      thumbUrl: "./media/thumbs/carta_precios_on_rad4r_feed.jpg",
      url: "./media/carta_precios/carta_precios_on_rad4r_feed.png",
      filename: "carta_precios_on_rad4r_feed.png"
    },
    {
      id: "story-01",
      category: "Historia Base 01",
      title: "01 · Oversize Esencial ($55k / $65k)",
      sizeLabel: "1080 × 1920 px · Mejor Precio",
      thumbUrl: "./media/thumbs/01_historia_piel_durazno.jpg",
      url: "./media/historias/01_historia_piel_durazno.png",
      filename: "01_historia_piel_durazno.png"
    },
    {
      id: "story-02",
      category: "Historia Base 02",
      title: "02 · Clásica 250g / Dama ($60k / $70k)",
      sizeLabel: "1080 × 1920 px · 100% Algodón Peruano",
      thumbUrl: "./media/thumbs/02_historia_basica_190g.jpg",
      url: "./media/historias/02_historia_basica_190g.png",
      filename: "02_historia_basica_190g.png"
    },
    {
      id: "story-03",
      category: "Historia Base 03",
      title: "03 · Oversize 250g ($70k / $80k)",
      sizeLabel: "1080 × 1920 px · Más Pedida · RIB 2.5 cm",
      thumbUrl: "./media/thumbs/03_historia_oversize_280g.jpg",
      url: "./media/historias/03_historia_oversize_280g.png",
      filename: "03_historia_oversize_280g.png"
    },
    {
      id: "story-04",
      category: "Historia Base 04",
      title: "04 · Boxy Fit 250g ($85k / $95k) & Heavy 310g ($95k / $105k)",
      sizeLabel: "1080 × 1920 px · Streetwear & Edición Pro",
      thumbUrl: "./media/thumbs/04_historia_algodon_310g.jpg",
      url: "./media/historias/04_historia_algodon_310g.png",
      filename: "04_historia_algodon_310g.png"
    },
    {
      id: "story-05",
      category: "Historia Guía",
      title: "05 · Cómo Pedir + Envío Gratis",
      sizeLabel: "1080 × 1920 px · Cierre de Secuencia",
      thumbUrl: "./media/thumbs/05_historia_como_pedir_envio_gratis.jpg",
      url: "./media/historias/05_historia_como_pedir_envio_gratis.png",
      filename: "05_historia_como_pedir_envio_gratis.png"
    }
  ]
};
