// Configuración centralizada ON RAD4R — Catálogo Web MVP (Cali) · Bases 100% Algodón Peruano + Estampado DTF Mate.

window.ON_RAD4R_DATA = {
  STORE_CONFIG: {
    brandName: "ON RAD4R",
    brandVariants: ["ON RAD4R", "RAD4R", "RAD", "4R"],
    // Dejar vacío hasta activar SIM/eSIM comercial (+573XXXXXXXXX).
    // También editable en vivo desde la pestaña interna "Kit & Config".
    whatsappNumber: "",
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
      badge: "MEJOR PRECIO",
      fabric: "Algodón · Corte Oversize Unisex",
      description: "Silueta oversize unisex de caída relajada y tacto suave, ideal para uso diario en Cali con acabado DTF mate.",
      supplierInternal: "Positex 801191",
      priceSencilla: 55000,
      priceFull: 65000,
      colorNote: "14 tonos disponibles según stock diario",
      cuts: [
        { id: "unisex", label: "Oversize Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_esencial" }
      ],
      colors: [
        "Negro", "Blanco", "Hueso", "Beige", "Arena", "Gris Jaspe", "Gris Medio",
        "Gris Oscuro", "Tabaco", "Terracota", "Azul Celeste", "Azul Oscuro",
        "Verde Militar", "Vinotinto"
      ],
      outOfStock: {}
    },
    {
      id: "clasica_200",
      code: "02",
      active: true,
      name: "Clásica 200g",
      shortName: "Clásica 200g",
      badge: "100% PERUANO",
      fabric: "100% Algodón Peruano 200 g/m² (y cortes especiales Dama)",
      description: "Algodón peruano peinado de 200 g/m²: fresco, estructurado y suave al tacto. Disponible en corte Hombre Clásica y Dama Especial.",
      supplierInternal: "Positex 801323 / Bocatto Dama",
      priceSencilla: 60000,
      priceFull: 70000,
      colorNote: "12 tonos en 100% Algodón Peruano 200g y corte Dama",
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
      badge: "MÁS PEDIDA",
      fabric: "Alto gramaje 250 g/m² · Cuello RIB 2.5 cm · 4 hilos",
      description: "Nuestra silueta streetwear más pedida: cuerpo grueso de 250 g/m², cuello en RIB de 2.5 cm que no cede y costura reforzada a 4 hilos.",
      supplierInternal: "CatalogoWA Qatar 250g",
      priceSencilla: 70000,
      priceFull: 80000,
      colorNote: "7 tonos streetwear de alto gramaje 250g",
      cuts: [
        { id: "unisex", label: "Oversize Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_250" }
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
      badge: "STREETWEAR",
      fabric: "100% Algodón Peruano 250 g/m² · Corte Boxy",
      description: "Corte cuadrado contemporáneo más ancho y ligeramente más corto, confeccionado en 100% algodón peruano de 250 g/m².",
      supplierInternal: "CatalogoWA Boxy 250g",
      priceSencilla: 85000,
      priceFull: 95000,
      colorNote: "5 tonos esenciales en corte Boxy Fit 250g",
      cuts: [
        { id: "boxy", label: "Boxy Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "boxy_250" }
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
      badge: "EDICIÓN PRO",
      fabric: "100% Algodón Peruano 310 g/m² · Extra pesada",
      description: "Nuestro máximo gramaje de colección: 310 g/m² en 100% algodón peruano con trama densa, estructura firme y presencia premium.",
      supplierInternal: "CatalogoWA Oversize 310g",
      priceSencilla: 105000,
      priceFull: 115000,
      colorNote: "4 tonos esenciales de colección Heavyweight 310g",
      cuts: [
        { id: "unisex", label: "Heavyweight Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "heavy_310" }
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
      supplierInternal: "CatalogoWA Acid Wash 250g",
      priceSencilla: 130000,
      priceFull: 130000,
      colorNote: "Disponible únicamente en drops especiales",
      cuts: [
        { id: "unisex", label: "Oversize Unisex", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_250" }
      ],
      colors: ["Acid Carbón", "Acid Arena"],
      outOfStock: {}
    }
  ],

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
      title: "Clásica 200g · Hombre",
      subtitle: "100% Algodón Peruano 200 g/m² de corte regular clásico. Medidas aproximadas en cm.",
      columns: ["Talla", "Ancho", "Largo", "Hombro"],
      rows: [
        ["S", "48 cm", "68 cm", "42 cm"],
        ["M", "51 cm", "70 cm", "44 cm"],
        ["L", "54 cm", "72 cm", "46 cm"],
        ["XL", "57 cm", "74 cm", "48 cm"]
      ]
    },
    clasica_dama: {
      title: "Clásica 200g · Dama Especial",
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

  DESIGNS: [
    {
      id: "valle-del-fin",
      code: "01",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "Naruto · Edición Especial",
      title: "Valle del Fin — Duelo",
      story: "Escena icónica entre Hashirama y Madara en paisaje azul vintage. Edición Especial curada en Azul Celeste y tonos claros para máximo contraste.",
      specialEdition: true,
      curatedColors: ["Azul Celeste", "Blanco", "Beige"],
      defaultColor: "Azul Celeste",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_01_valle_del_fin.jpg",
      modelUrl: "./assets/mockups/top_01_valle_del_fin.jpg",
      artUrl: "./assets/artes_web/arte_08_valle_del_fin.png",
      recommendedColors: ["Azul Celeste", "Blanco", "Beige"],
      defaultBase: "clasica_200"
    },
    {
      id: "rei-ayanami",
      code: "02",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "Evangelion",
      title: "Rei Ayanami — Unidad 00",
      story: "Estética anime noventera en carmesí y blanco con tipografía kanji en espalda completa.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_02_rei_ayanami.jpg",
      modelUrl: "./assets/mockups/top_02_rei_ayanami.jpg",
      artUrl: "./assets/artes_web/arte_24_rei_ayanami.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Rojo", "Blanco"],
      defaultBase: "oversize_250"
    },
    {
      id: "luffy-gear5",
      code: "03",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "One Piece",
      title: "Luffy Gear 5 — Nika",
      story: "Ilustración de alto impacto en espalda completa con contraste dorado y blanco mate.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_03_luffy_gear5.jpg",
      modelUrl: "./assets/mockups/top_03_luffy_gear5.jpg",
      artUrl: "./assets/artes_web/arte_21_luffy_gear5.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Tabaco", "Beige"],
      defaultBase: "oversize_250"
    },
    {
      id: "koi-dual",
      code: "04",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Japón / Sumi-e",
      title: "Koi Dual — Balance",
      story: "Pez Koi tradicional con sol carmesí y olas en alto contraste sobre tonos claros.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_04_koi_dual.jpg",
      modelUrl: "./assets/mockups/top_04_koi_dual.jpg",
      artUrl: "./assets/artes_web/arte_27_koi_espalda.png",
      defaultColor: "Blanco",
      recommendedColors: ["Blanco", "Beige", "Gris Jaspe", "Negro"],
      defaultBase: "oversize_250"
    },
    {
      id: "dragon-oriental",
      code: "05",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Japón / Calle",
      title: "Dragón Oriental — Carmesí",
      story: "Dragón tradicional rojo y negro entrelazado con caligrafía blanca de alto impacto.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_05_dragon_oriental.jpg",
      modelUrl: "./assets/mockups/top_05_dragon_oriental.jpg",
      artUrl: "./assets/artes_web/arte_22_dragon_oriental.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Vinotinto", "Beige"],
      defaultBase: "oversize_250"
    },
    {
      id: "yakuza-samurai",
      code: "06",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Japón / Dark",
      title: "Yakuza Samurai — Honor",
      story: "Yelmo samurái y dragón en tinta oscura con pétalos carmesí y tipografía streetwear.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_06_yakuza_samurai.jpg",
      modelUrl: "./assets/mockups/top_06_yakuza_samurai.jpg",
      artUrl: "./assets/artes_web/arte_23_yakuza_samurai.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Vinotinto", "Tabaco"],
      defaultBase: "oversize_250"
    },
    {
      id: "sakura-flores",
      code: "07",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Japón / Editorial",
      title: "Sakura — Flor de Cerezo",
      story: "Composición editorial en paneles con flores de cerezo y kanji sobre base clara.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_07_sakura_flores.jpg",
      modelUrl: "./assets/mockups/top_07_sakura_flores.jpg",
      artUrl: "./assets/artes_web/arte_26_sakura_flores.png",
      recommendedColors: ["Beige", "Blanco", "Negro", "Palo de Rosa"],
      defaultBase: "oversize_250"
    },
    {
      id: "tokyo-grulla",
      code: "08",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Tokyo Street",
      title: "Tokyo Grulla — Ola Fuji",
      story: "Grulla japonesa sobre ola tradicional con nubes fucsia y tipografía Tokyo Japan.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_08_tokyo_grulla.jpg",
      modelUrl: "./assets/mockups/top_08_tokyo_grulla.jpg",
      artUrl: "./assets/artes_web/arte_10_tokyo_grulla.png",
      recommendedColors: ["Beige", "Blanco", "Negro", "Gris Jaspe"],
      defaultBase: "oversize_250"
    },
    {
      id: "bonsai-neon",
      code: "09",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Cyber Tokyo",
      title: "Bonsái Neón — Eclipse",
      story: "Bonsái en paleta psicodélica púrpura y lima con katakana neón sobre base oscura.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_09_bonsai_neon.jpg",
      modelUrl: "./assets/mockups/top_09_bonsai_neon.jpg",
      artUrl: "./assets/artes_web/arte_11_bonsai_neon.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Azul Oscuro", "Verde Botella"],
      defaultBase: "oversize_250"
    },
    {
      id: "valid-rave",
      code: "10",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Acid / Rave",
      title: "Valid Rave — Acid Club",
      story: "Gráfica underground rave en fucsia y violeta eléctrico con estética acid street.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_10_valid_rave.jpg",
      modelUrl: "./assets/mockups/top_10_valid_rave.jpg",
      artUrl: "./assets/artes_web/arte_19_valid_rave.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Lila", "Blanco"],
      defaultBase: "oversize_250"
    },
    {
      id: "snoopy-samurai",
      code: "11",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Tokyo Ronin",
      title: "Snoopy Samurai — Tokyo Ronin",
      story: "Clásico intervenido en estética ronin japonesa con sol carmesí y kanji vertical.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_11_snoopy_samurai.jpg",
      modelUrl: "./assets/mockups/top_11_snoopy_samurai.jpg",
      artUrl: "./assets/artes_web/arte_16_snoopy_samurai.png",
      recommendedColors: ["Negro", "Beige", "Blanco", "Verde Botella"],
      defaultBase: "oversize_250"
    },
    {
      id: "south-park-pop",
      code: "12",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Retro Pop",
      title: "South Park — Pop Quad",
      story: "Cuadrícula pop art en colores primarios vibrantes con tipografía retro de alto contraste.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_12_south_park_pop.jpg",
      modelUrl: "./assets/mockups/top_12_south_park_pop.jpg",
      artUrl: "./assets/artes_web/arte_15_south_park_pop.png",
      recommendedColors: ["Negro", "Blanco", "Gris Oscuro", "Beige"],
      defaultBase: "oversize_250"
    },
    {
      id: "coraje-maradona",
      code: "13",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Culto / Fútbol",
      title: "Coraje — Te Lo Juro Por Maradona",
      story: "Póster vintage latinoamericano de culto con acabado DTF mate de textura editorial.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_13_coraje_maradona.jpg",
      modelUrl: "./assets/mockups/top_13_coraje_maradona.jpg",
      artUrl: "./assets/artes_web/arte_12_coraje_maradona.png",
      recommendedColors: ["Negro", "Blanco", "Beige", "Azul Oscuro"],
      defaultBase: "oversize_250"
    },
    {
      id: "mr-sparkle",
      code: "14",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Retro / Japón",
      title: "Mr. Sparkle — Power Clean",
      story: "Ícono pop japonés noventero en rosa y cian con contraste perfecto sobre tonos hueso.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_14_mr_sparkle.jpg",
      modelUrl: "./assets/mockups/top_14_mr_sparkle.jpg",
      artUrl: "./assets/artes_web/arte_13_mr_sparkle.png",
      recommendedColors: ["Beige", "Blanco", "Negro", "Azul Celeste"],
      defaultBase: "oversize_250"
    },
    {
      id: "homer-isotopes",
      code: "15",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Vintage 92",
      title: "Homer Isotopes — Vintage 92",
      story: "Gráfica deportiva retro de béisbol 1992 con efecto desgastado sobre algodón claro.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_15_homer_isotopes.jpg",
      modelUrl: "./assets/mockups/top_15_homer_isotopes.jpg",
      artUrl: "./assets/artes_web/arte_14_homer_isotopes.png",
      recommendedColors: ["Beige", "Blanco", "Gris Jaspe", "Negro"],
      defaultBase: "oversize_250"
    },
    {
      id: "kirby-star",
      code: "16",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Retro Gaming",
      title: "Kirby Star — Warp Edition",
      story: "Estética arcade japonesa noventera en colores vivos con acabado mate suave.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/flatlays/flat_16_kirby_star.jpg",
      modelUrl: "./assets/mockups/top_16_kirby_star.jpg",
      artUrl: "./assets/artes_web/arte_17_kirby_star.png",
      recommendedColors: ["Negro", "Beige", "Blanco", "Lila"],
      defaultBase: "oversize_250"
    }
  ],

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
      title: "02 · Clásica 200g ($60k / $70k)",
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
      title: "04 · Boxy Fit 250g ($85k / $95k) & Heavy 310g ($105k / $115k)",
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
