---
trigger: always_on
description: Reglas permanentes y arquitectura viva de ON RAD4R
---

# Reglas Permanentes — ON RAD4R

Al trabajar en este repositorio, sigue siempre [`GEMINI.md`](../../GEMINI.md) y [`DIRECCION_ARTE_ON_RAD4R.md`](../../DIRECCION_ARTE_ON_RAD4R.md):

1. **Cero proveedores en UI cliente:** nunca mostrar `Positex`, `Bocatto` ni `Catálogo WA` en tienda, historias o flat-lays.
2. **Regla estricta de marca en prenda:** NO inventar fechas/años, `CALI // LAB`, `ARCHIVE`, ni `EDITION` en la ropa. Solo usar un pequeño logo ON RAD4R (`assets/logos/isotipo_radar.png` o `logo_negro.png`/`logo_negativo.png`) en ubicación estratégica; todo lo demás pertenece 100% al universo del diseño.
3. **Coherencia Frente ↔ Espalda:** respetar `frontMain` tanto en `scripts/assemble_drop.py` como en `vitrina3d_embed.html`.
4. **Cuidado de cuota IA:** reutilizar siempre el Banco de Bases Limpias (`assets/bases/flatlay_*`) y los scripts locales (`assemble_drop.py`, `render_aux_layers.py`, `render_drop_story.py`). Máximo 1 llamada a `image-generator` por diseño nuevo (solo arte héroe).
5. **Entorno local Windows:** PowerShell 5.1 sin `&&`; Python `C:\Python315\python.exe` con Pillow puro (sin `numpy` por CPU sin `X86_V2`); nunca usar Chrome headless sobre WebGL; delegar cambios de `firestore.rules` a `firestore-rules-author`.
