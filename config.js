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
      code: "4R-01",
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
      code: "4R-02",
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
      code: "RAD-03",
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
      code: "4R-04",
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
      id: "naruto-sage",
      code: "4R-01",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "Naruto",
      title: "Naruto Sage — Modo Sabio",
      story: "Ilustración cruda en espalda completa inspirada en el arco de Pain.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_01_naruto_sage.jpg",
      artUrl: "./assets/artes_web/arte_05_naruto.png",
      recommendedColors: ["Negro", "Verde Militar", "Beige", "Gris Oscuro", "Tabaco"],
      defaultBase: "oversize_280"
    },
    {
      id: "obito-uchiha",
      code: "4R-02",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "Naruto",
      title: "Obito Uchiha — Eclipse",
      story: "Trazo oscuro de alto impacto con acentos carmesí en DTF mate.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_02_obito_uchiha.jpg",
      artUrl: "./assets/artes_web/arte_06_obito.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Vinotinto", "Rojo", "Beige"],
      defaultBase: "oversize_280"
    },
    {
      id: "valle-del-fin",
      code: "4R-03",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "Naruto",
      title: "Valle del Fin — Duelo",
      story: "Escena icónica entre Hashirama y Madara con textura vintage granulada.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_03_valle_del_fin.jpg",
      artUrl: "./assets/artes_web/arte_08_valle_del_fin.png",
      recommendedColors: ["Negro", "Azul Oscuro", "Gris Medio", "Blanco", "Beige"],
      defaultBase: "oversize_280"
    },
    {
      id: "rei-ayanami",
      code: "4R-04",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "Mecha / Culto",
      title: "Rei Ayanami — Unidad 00",
      story: "Estética anime noventera en rojo y blanco con tipografía kanji.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_04_rei_ayanami.jpg",
      artUrl: "./assets/artes_web/arte_24_rei_ayanami.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Rojo", "Blanco"],
      defaultBase: "oversize_280"
    },
    {
      id: "gengar-sumie",
      code: "4R-05",
      edition: "anime",
      editionLabel: "Anime",
      subcollection: "Neo Tokyo",
      title: "Gengar Sumi-e — Sombra",
      story: "Tinta japonesa sumi-e y niebla violeta diseñada para lucir en tonos claros.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_05_gengar_sumie.jpg",
      artUrl: "./assets/artes_web/arte_20_gengar_sumie.png",
      recommendedColors: ["Blanco", "Beige", "Gris Jaspe", "Lila", "Negro"],
      defaultBase: "oversize_280"
    },
    {
      id: "barras-boombox",
      code: "4R-06",
      edition: "musica",
      editionLabel: "Música / Rap",
      subcollection: "Rap / Old School",
      title: "Boombox Voltage — Estudio",
      story: "Cassettes, micrófono clásico y rayos neón para la cultura hip-hop de Cali.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_06_barras_boombox.jpg",
      artUrl: "./assets/artes_web/musica_barras_boombox.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Vinotinto", "Lila", "Blanco"],
      defaultBase: "oversize_280"
    },
    {
      id: "frecuencia-skull",
      code: "4R-07",
      edition: "musica",
      editionLabel: "Música / Rap",
      subcollection: "Rap / Beats",
      title: "Frecuencia Skull — Vinyl",
      story: "Cráneo en semitono con audífonos de estudio y ondas de vinilo violeta.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_07_frecuencia_skull.jpg",
      artUrl: "./assets/artes_web/musica_frecuencia_skull.png",
      recommendedColors: ["Negro", "Gris Medio", "Gris Oscuro", "Blanco", "Beige"],
      defaultBase: "oversize_280"
    },
    {
      id: "rad-wave",
      code: "4R-08",
      edition: "musica",
      editionLabel: "Música / Rap",
      subcollection: "Radar Minimal",
      title: "RAD Wave — Pulso Radar",
      story: "Emblema minimalista de pecho con retícula RAD4R y onda de audio.",
      tipo_estampado: "sencillo",
      placementLabel: "Sencillo · Pecho izq.",
      mockupUrl: "./assets/mockups/mockup_08_rad_wave.jpg",
      artUrl: "./assets/artes_web/sencillo_rad_wave.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Azul Oscuro", "Verde Botella", "Vinotinto"],
      defaultBase: "basica_190"
    },
    {
      id: "solo-barras",
      code: "4R-09",
      edition: "musica",
      editionLabel: "Música / Rap",
      subcollection: "Rap / Frases",
      title: "Sin Ruido, Solo Barras",
      story: "Frase limpia al pecho con ecualizador púrpura de la casa RAD4R.",
      tipo_estampado: "sencillo",
      placementLabel: "Sencillo · Frase pecho",
      mockupUrl: "./assets/mockups/mockup_09_solo_barras.jpg",
      artUrl: "./assets/artes_web/sencillo_barras_cali.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Azul Oscuro", "Verde Militar", "Tabaco"],
      defaultBase: "basica_190"
    },
    {
      id: "oni-neon",
      code: "4R-10",
      edition: "urbano",
      editionLabel: "Urbano",
      subcollection: "Calle / Japón",
      title: "Oni Neón — Distrito",
      story: "Kanji vertical iluminado con máscara Oni cibernética en magenta y cian.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_10_oni_neon.jpg",
      artUrl: "./assets/artes_web/arte_25_oni_neon.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Azul Oscuro", "Vinotinto"],
      defaultBase: "oversize_280"
    },
    {
      id: "koi-dual",
      code: "4R-11",
      edition: "urbano",
      editionLabel: "Urbano",
      subcollection: "Calle / Japón",
      title: "Koi Dual — Balance",
      story: "Pez Koi tradicional con sol carmesí y olas en contraste sobre tonos claros.",
      tipo_estampado: "full",
      placementLabel: "Espaldar Full HD",
      mockupUrl: "./assets/mockups/mockup_11_koi_dual.jpg",
      artUrl: "./assets/artes_web/arte_27_koi_espalda.png",
      recommendedColors: ["Blanco", "Beige", "Gris Jaspe", "Azul Celeste", "Negro"],
      defaultBase: "oversize_280"
    },
    {
      id: "aldous-huxley",
      code: "4R-12",
      edition: "urbano",
      editionLabel: "Urbano",
      subcollection: "Literatura / Culto",
      title: "Aldous Huxley — Frase",
      story: "Tipografía editorial minimalista con cita filosófica de culto.",
      tipo_estampado: "sencillo",
      placementLabel: "Sencillo · Frase minimal",
      mockupUrl: "./assets/mockups/mockup_12_aldous_huxley.jpg",
      artUrl: "./assets/artes_web/arte_28_aldous_huxley.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Tabaco", "Verde Botella", "Vinotinto"],
      defaultBase: "basica_190"
    },
    {
      id: "kitsune-neon",
      code: "4R-13",
      edition: "urbano",
      editionLabel: "Urbano",
      subcollection: "Cyber Urbano",
      title: "4R Kitsune Neón — Pecho",
      story: "Máscara zorro geométrica al pecho en línea blanca y violeta eléctrico.",
      tipo_estampado: "sencillo",
      placementLabel: "Sencillo · Pecho izq.",
      mockupUrl: "./assets/mockups/mockup_13_kitsune_neon.jpg",
      artUrl: "./assets/artes_web/sencillo_kitsune_neon.png",
      recommendedColors: ["Negro", "Gris Oscuro", "Vinotinto", "Verde Botella", "Azul Oscuro"],
      defaultBase: "basica_190"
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
