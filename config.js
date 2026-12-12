// Configuración centralizada ON RAD4R — Catálogo Web MVP (Cali)
// Todo el catálogo gira alrededor de Bocatto Básicos S.A.S (2026) + Estampado DTF Mate.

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
    "Habano": "#A6825C"
  },

  GARMENTS: [
    {
      id: "piel_durazno",
      code: "01",
      name: "Piel Durazno",
      shortName: "Durazno",
      badge: "CLIMA CALI",
      fabric: "Poliéster liviano · Tacto suave",
      description: "Fresca, liviana y cómoda para el clima cálido de Cali. Estampa DTF mate de alto brillo cromático.",
      priceSencilla: 30000,
      priceFull: 35000,
      colorNote: "Paleta base editable (confirmar stock en CC Shangai)",
      cuts: [
        { id: "estandar", label: "Estándar Unisex", sizes: ["S", "M", "L", "XL", "XXL"], guideKey: "basica_hombre" }
      ],
      colors: ["Negro", "Blanco", "Beige", "Gris Medio", "Azul Rey", "Vinotinto"],
      xxlInternalCostNote: "+$2.000 costo proveedor en XXL"
    },
    {
      id: "basica_190",
      code: "02",
      name: "Básica 190 g",
      shortName: "Básica 190g",
      badge: "23 COLORES",
      fabric: "65/35 · 190 g/m²",
      description: "Equilibrio ideal entre frescura y cuerpo. Disponible en corte Hombre y Dama con 23 tonos reales.",
      priceSencilla: 36000,
      priceFull: 42000,
      colorNote: "Hasta 23 colores Bocatto disponibles (sujeto a stock)",
      cuts: [
        { id: "hombre", label: "Hombre", sizes: ["S", "M", "L", "XL", "XXL"], guideKey: "basica_hombre" },
        { id: "dama", label: "Dama (entallada)", sizes: ["S", "M", "L", "XL", "XXL"], guideKey: "basica_dama" }
      ],
      colors: [
        "Negro", "Blanco", "Beige", "Rojo", "Gris Jaspe", "Gris Medio", "Gris Oscuro",
        "Azul Celeste", "Azul Rey", "Azul Oscuro", "Verde Menta", "Verde Seco",
        "Verde Antioquia", "Verde Militar", "Palo de Rosa", "Rosa Viejo", "Lila",
        "Mostaza", "Amarillo Pastel", "Amarillo Vivo", "Vinotinto", "Tabaco", "Habano"
      ],
      xxlInternalCostNote: "+$2.000 costo proveedor en XXL"
    },
    {
      id: "oversize_280",
      code: "03",
      name: "Oversize 280 g",
      shortName: "Oversize 280g",
      badge: "★ RAD FIT CORE",
      featured: true,
      fabric: "65/35 · 280 g/m²",
      description: "Nuestra silueta urbana estrella: hombro caído, caída boxy pesada y cuello en rib grueso que no cede.",
      priceSencilla: 54000,
      priceFull: 60000,
      colorNote: "8 tonos streetwear Bocatto",
      cuts: [
        { id: "unisex", label: "Unisex Boxy", sizes: ["S", "M", "L", "XL"], guideKey: "oversize_280" }
      ],
      colors: ["Negro", "Blanco", "Beige", "Rojo", "Gris Medio", "Tabaco", "Habano", "Verde Botella"]
    },
    {
      id: "algodon_310",
      code: "04",
      name: "100% Algodón 310 g",
      shortName: "Algodón 310g",
      badge: "PREMIUM 310g",
      fabric: "100% Algodón · 310 g/m²",
      description: "Alto gramaje de colección. Tacto firme, trama densa y presencia premium con acabado DTF mate.",
      priceSencilla: 68000,
      priceFull: 75000,
      colorNote: "3 colores esenciales de alto gramaje",
      cuts: [
        { id: "hombre", label: "Hombre", sizes: ["S", "M", "L", "XL"], guideKey: "algodon_310" },
        { id: "dama", label: "Dama", sizes: ["S/M", "L/XL"], guideKey: "algodon_310" }
      ],
      colors: ["Negro", "Blanco", "Beige"]
    }
  ],

  SIZE_GUIDES: {
    basica_hombre: {
      title: "Básica Hombre (190 g) y Piel Durazno",
      subtitle: "Medidas reales en centímetros tomadas sobre prenda plana (Bocatto 2026).",
      columns: ["Talla", "Espalda", "Contorno", "Largo", "Manga"],
      rows: [
        ["S", "41 cm", "46.5 cm", "66.5 cm", "17.5 cm"],
        ["M", "43 cm", "49 cm", "68 cm", "18 cm"],
        ["L", "44 cm", "51 cm", "70 cm", "18.5 cm"],
        ["XL", "44.5 cm", "53 cm", "70.5 cm", "20.5 cm"],
        ["XXL", "47.5 cm", "58.5 cm", "75 cm", "24 cm"]
      ]
    },
    basica_dama: {
      title: "Básica Dama (190 g)",
      subtitle: "Corte femenino entallado con medida de cintura en cm (Bocatto 2026).",
      columns: ["Talla", "Espalda", "Contorno", "Largo", "Manga", "Cintura"],
      rows: [
        ["S", "32 cm", "39 cm", "56.5 cm", "12 cm", "36 cm"],
        ["M", "33 cm", "41 cm", "56 cm", "13 cm", "38 cm"],
        ["L", "33.5 cm", "43 cm", "57 cm", "14 cm", "40 cm"],
        ["XL", "36.5 cm", "46 cm", "59 cm", "14 cm", "43 cm"],
        ["XXL", "38.5 cm", "48 cm", "59 cm", "15 cm", "44 cm"]
      ]
    },
    oversize_280: {
      title: "Oversize Hombre / Unisex (280 g)",
      subtitle: "Fit boxy amplio de hombro caído en centímetros (Bocatto 2026).",
      columns: ["Talla", "Espalda", "Contorno", "Largo", "Manga"],
      rows: [
        ["S", "44 cm", "50 cm", "70 cm", "22 cm"],
        ["M", "45 cm", "53 cm", "73 cm", "23 cm"],
        ["L", "49 cm", "58 cm", "75 cm", "26 cm"],
        ["XL", "50 cm", "62 cm", "75 cm", "27 cm"]
      ]
    },
    algodon_310: {
      title: "100% Algodón Premium (310 g)",
      subtitle: "Tallaje oficial Bocatto 310 g. Si prefieres caída más suelta en Hombre, elige una talla arriba.",
      columns: ["Corte", "Tallas Disponibles", "Referencia de Fit"],
      rows: [
        ["Hombre", "S · M · L · XL", "Hormado clásico alto gramaje (aprox. +1–2 cm respecto a Básica)"],
        ["Dama", "S/M · L/XL", "Dos tallas dobles amplias de algodón pesado 310 g"]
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
      defaultBase: "basica_190"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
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
      defaultBase: "oversize_280"
    },
    {
      id: "kitsune-neon",
      code: "17",
      title: "Kitsune Neon — Pecho",
      edition: "urbano",
      editionLabel: "Urbano / Oriental",
      subcollection: "Minimal · Pecho",
      tipo_estampado: "sencillo",
      specialEdition: true,
      curatedColors: ["Negro", "Gris Oscuro", "Azul Oscuro", "Vinotinto"],
      story: "Zorro Kitsune geométrico en blanco y violeta neón al pecho. Diseño frontal minimalista.",
      mockupUrl: "./assets/mockups/mockup_13_kitsune_neon.jpg",
      modelUrl: "./assets/mockups/mockup_13_kitsune_neon.jpg",
      artUrl: "./assets/artes_web/sencillo_kitsune_neon.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Azul Oscuro"],
      defaultBase: "basica_190"
    },
    {
      id: "rad-wave",
      code: "18",
      title: "RAD Wave — Pecho",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Radar · Frecuencia",
      tipo_estampado: "sencillo",
      specialEdition: true,
      curatedColors: ["Negro", "Gris Medio", "Azul Rey", "Blanco"],
      story: "Onda de pulso ON RAD4R en escala pecho izquierda. Liviana, limpia y versátil.",
      mockupUrl: "./assets/mockups/mockup_08_rad_wave.jpg",
      modelUrl: "./assets/mockups/mockup_08_rad_wave.jpg",
      artUrl: "./assets/artes_web/sencillo_rad_wave.png",
      recommendedColors: ["Negro", "Gris Medio", "Azul Rey"],
      defaultBase: "piel_durazno"
    },
    {
      id: "solo-barras",
      code: "19",
      title: "Solo Barras — Cali",
      edition: "pop",
      editionLabel: "Cultura Pop",
      subcollection: "Rap · Frecuencia Cali",
      tipo_estampado: "sencillo",
      specialEdition: true,
      curatedColors: ["Negro", "Gris Medio", "Tabaco"],
      story: "Tipografía frontal centrada en DTF mate blanco + violeta sobre silueta Oversize.",
      mockupUrl: "./assets/mockups/mockup_09_solo_barras.jpg",
      modelUrl: "./assets/mockups/mockup_09_solo_barras.jpg",
      artUrl: "./assets/artes_web/sencillo_barras_cali.png",
      recommendedColors: ["Negro", "Gris Medio", "Tabaco"],
      defaultBase: "oversize_280"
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
      title: "01 · Piel Durazno ($30k / $35k)",
      sizeLabel: "1080 × 1920 px · Clima Cali",
      thumbUrl: "./media/thumbs/01_historia_piel_durazno.jpg",
      url: "./media/historias/01_historia_piel_durazno.png",
      filename: "01_historia_piel_durazno.png"
    },
    {
      id: "story-02",
      category: "Historia Base 02",
      title: "02 · Básica 190 g ($36k / $42k)",
      sizeLabel: "1080 × 1920 px · 23 Colores Hombre/Dama",
      thumbUrl: "./media/thumbs/02_historia_basica_190g.jpg",
      url: "./media/historias/02_historia_basica_190g.png",
      filename: "02_historia_basica_190g.png"
    },
    {
      id: "story-03",
      category: "Historia Base 03",
      title: "03 · Oversize 280 g ($54k / $60k)",
      sizeLabel: "1080 × 1920 px · Core Streetwear",
      thumbUrl: "./media/thumbs/03_historia_oversize_280g.jpg",
      url: "./media/historias/03_historia_oversize_280g.png",
      filename: "03_historia_oversize_280g.png"
    },
    {
      id: "story-04",
      category: "Historia Base 04",
      title: "04 · 100% Algodón 310 g ($68k / $75k)",
      sizeLabel: "1080 × 1920 px · Heavyweight Premium",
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
