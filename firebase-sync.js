// ON RAD4R — Sincronización en tiempo real con Firebase (Firestore + Google Auth Admin)
// Usado por index.html (tienda pública) y admin.html (portal privado de negocio).

import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-app.js";
import {
  getAuth,
  GoogleAuthProvider,
  setPersistence,
  browserLocalPersistence,
  signInWithPopup,
  signInWithRedirect,
  signOut as fbSignOut,
  onAuthStateChanged
} from "https://www.gstatic.com/firebasejs/11.6.1/firebase-auth.js";
import {
  getFirestore,
  doc,
  collection,
  addDoc,
  setDoc,
  updateDoc,
  deleteDoc,
  onSnapshot,
  query,
  orderBy,
  serverTimestamp
} from "https://www.gstatic.com/firebasejs/11.6.1/firebase-firestore.js";

const ADMIN_EMAIL = "beymarjhosrtcarrasquilla@gmail.com";

const FIREBASE_CONFIG = {
  apiKey: "AIzaSyD2Y-W34gQVllfPJTr84oG6s6hxxdVfoJU",
  authDomain: "onrad4r-tienda-cali.firebaseapp.com",
  projectId: "onrad4r-tienda-cali",
  storageBucket: "onrad4r-tienda-cali.firebasestorage.app",
  messagingSenderId: "228779956527",
  appId: "1:228779956527:web:3cbca0aef74f8c875aa9da"
};

const isConfigured = Boolean(FIREBASE_CONFIG.apiKey && FIREBASE_CONFIG.projectId);

let app = null;
let auth = null;
let db = null;

if (isConfigured) {
  app = initializeApp(FIREBASE_CONFIG);
  auth = getAuth(app);
  setPersistence(auth, browserLocalPersistence).catch(() => {});
  db = getFirestore(app);
}

function makeOrderCode() {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  let suffix = "";
  for (let i = 0; i < 4; i++) {
    suffix += chars[Math.floor(Math.random() * chars.length)];
  }
  return `4R-${suffix}`;
}

function sanitizeStr(val, maxLen) {
  return String(val || "").trim().slice(0, maxLen);
}

const cloudApi = {
  isConfigured,
  adminEmail: ADMIN_EMAIL,

  subscribeOverrides(callback) {
    if (!db) return () => {};
    const ref = doc(db, "store_state", "overrides");
    return onSnapshot(
      ref,
      (snap) => {
        if (!snap.exists()) return;
        const data = snap.data() || {};
        const clean = {
          disabledColorsGlobal: Array.isArray(data.disabledColorsGlobal) ? data.disabledColorsGlobal : [],
          disabledSizesGlobal: Array.isArray(data.disabledSizesGlobal) ? data.disabledSizesGlobal : [],
          garments: data.garments && typeof data.garments === "object" ? data.garments : {},
          designs: data.designs && typeof data.designs === "object" ? data.designs : {},
          whatsappNumber: typeof data.whatsappNumber === "string" ? data.whatsappNumber : "",
          siteConfig: data.siteConfig && typeof data.siteConfig === "object" ? data.siteConfig : {}
        };
        try {
          localStorage.setItem("onrad4r_admin_overrides_v1", JSON.stringify(clean));
          if (clean.whatsappNumber) {
            localStorage.setItem("onrad4r_wa_number", clean.whatsappNumber);
          }
        } catch (_) {}
        callback(clean);
      },
      (err) => {
        console.warn("[ON RAD4R Cloud] overrides listener:", err?.message || err);
      }
    );
  },

  subscribeCatalogDesigns(callback) {
    if (!db) return () => {};
    const colRef = collection(db, "catalog_designs");
    return onSnapshot(
      colRef,
      (snap) => {
        const list = [];
        snap.forEach((d) => {
          const val = d.data();
          if (val && val.id) list.push(val);
        });
        list.sort((a, b) => String(a.code || "99").localeCompare(String(b.code || "99")));
        try {
          localStorage.setItem("onrad4r_cloud_designs_v1", JSON.stringify(list));
        } catch (_) {}
        callback(list);
      },
      (err) => {
        console.warn("[ON RAD4R Cloud] catalog_designs listener:", err?.message || err);
      }
    );
  },

  async submitOrder(payload) {
    const orderCode = sanitizeStr(payload.orderCode || makeOrderCode(), 32);
    const items = Array.isArray(payload.items) ? payload.items.slice(0, 30).map((it) => ({
      designId: sanitizeStr(it.designId, 64),
      designCode: sanitizeStr(it.designCode, 20),
      designTitle: sanitizeStr(it.designTitle, 100),
      garmentId: sanitizeStr(it.garmentId, 40),
      garmentName: sanitizeStr(it.garmentName, 60),
      cutLabel: sanitizeStr(it.cutLabel, 40),
      size: sanitizeStr(it.size, 12),
      color: sanitizeStr(it.color, 40),
      stampLabel: sanitizeStr(it.stampLabel, 140),
      cmSpecs: sanitizeStr(it.cmSpecs, 240),
      qty: Math.max(1, Math.min(50, Math.round(Number(it.qty) || 1))),
      unitPrice: Math.max(0, Math.round(Number(it.unitPrice) || 0))
    })) : [];

    const subtotal = Math.max(10000, Math.min(50000000, Math.round(Number(payload.subtotal) || 0)));
    const deposit = Math.max(0, Math.min(subtotal, Math.round(Number(payload.deposit ?? Math.round(subtotal * 0.5)))));
    const balance = Math.max(0, Math.min(subtotal, subtotal - deposit));
    const qty = Math.max(1, Math.min(100, Math.round(Number(payload.qty) || items.reduce((a, b) => a + b.qty, 0) || 1)));

    const docData = {
      orderCode,
      createdAt: serverTimestamp(),
      status: "pendiente",
      customerName: sanitizeStr(payload.customerName || "Cliente Web", 100),
      customerContact: sanitizeStr(payload.customerContact || "", 60),
      customerAddress: sanitizeStr(payload.customerAddress || "", 160),
      items,
      qty,
      subtotal,
      deposit,
      balance,
      freeShipping: Boolean(payload.freeShipping),
      shippingNote: sanitizeStr(payload.shippingNote || "", 120),
      source: sanitizeStr(payload.source || "web_store", 40)
    };

    if (!db) {
      return { id: null, orderCode, offline: true };
    }
    const ref = await addDoc(collection(db, "orders"), docData);
    return { id: ref.id, orderCode, offline: false };
  },

  admin: {
    onAuthChange(cb) {
      if (!auth) {
        cb({ user: null, isAdmin: false, configured: false });
        return () => {};
      }
      return onAuthStateChanged(auth, (user) => {
        const isAdmin = Boolean(
          user &&
          user.email &&
          user.email.toLowerCase() === ADMIN_EMAIL.toLowerCase() &&
          user.emailVerified
        );
        cb({ user, isAdmin, configured: true });
      });
    },

    async signInWithGoogle() {
      if (!auth) throw new Error("Firebase no está configurado todavía.");
      const provider = new GoogleAuthProvider();
      await setPersistence(auth, browserLocalPersistence).catch(() => {});
      try {
        return await signInWithPopup(auth, provider);
      } catch (err) {
        if (err && (err.code === "auth/popup-blocked" || err.code === "auth/operation-not-supported-in-this-environment")) {
          return signInWithRedirect(auth, provider);
        }
        throw err;
      }
    },

    async signOut() {
      if (!auth) return;
      return fbSignOut(auth);
    },

    async saveOverrides(overridesObj) {
      if (!db) return false;
      const clean = {
        disabledColorsGlobal: Array.isArray(overridesObj.disabledColorsGlobal) ? overridesObj.disabledColorsGlobal : [],
        disabledSizesGlobal: Array.isArray(overridesObj.disabledSizesGlobal) ? overridesObj.disabledSizesGlobal : [],
        garments: overridesObj.garments && typeof overridesObj.garments === "object" ? overridesObj.garments : {},
        designs: overridesObj.designs && typeof overridesObj.designs === "object" ? overridesObj.designs : {},
        whatsappNumber: typeof overridesObj.whatsappNumber === "string" ? overridesObj.whatsappNumber : "",
        siteConfig: overridesObj.siteConfig && typeof overridesObj.siteConfig === "object" ? overridesObj.siteConfig : {},
        updatedAt: serverTimestamp()
      };
      await setDoc(doc(db, "store_state", "overrides"), clean);
      return true;
    },

    subscribeOrders(cb) {
      if (!db) return () => {};
      const q = query(collection(db, "orders"), orderBy("createdAt", "desc"));
      return onSnapshot(
        q,
        (snap) => {
          const list = [];
          snap.forEach((d) => {
            const val = d.data() || {};
            const ts = val.createdAt && typeof val.createdAt.toDate === "function"
              ? val.createdAt.toDate().toISOString()
              : (val.createdAt || "");
            list.push(Object.assign({ id: d.id }, val, { createdAtIso: ts }));
          });
          cb(list);
        },
        (err) => {
          console.warn("[ON RAD4R Cloud] orders listener:", err?.message || err);
        }
      );
    },

    async createManualOrder(payload) {
      return cloudApi.submitOrder(Object.assign({}, payload, { source: "admin_manual" }));
    },

    async updateOrderStatus(orderId, nextStatus) {
      if (!db || !orderId) return false;
      await updateDoc(doc(db, "orders", orderId), {
        status: nextStatus,
        updatedAt: serverTimestamp()
      });
      return true;
    },

    async deleteOrder(orderId) {
      if (!db || !orderId) return false;
      await deleteDoc(doc(db, "orders", orderId));
      return true;
    },

    async publishDesign(designObj) {
      if (!db || !designObj || !designObj.id) return false;
      await setDoc(doc(db, "catalog_designs", designObj.id), Object.assign({}, designObj, {
        publishedAt: serverTimestamp()
      }));
      return true;
    },

    async unpublishDesign(designId) {
      if (!db || !designId) return false;
      await deleteDoc(doc(db, "catalog_designs", designId));
      return true;
    },

    subscribeProposalDecisions(cb) {
      if (!db) return () => {};
      return onSnapshot(
        collection(db, "proposals"),
        (snap) => {
          const map = {};
          snap.forEach((d) => {
            const val = d.data();
            if (val && val.decision) map[d.id] = val.decision;
          });
          cb(map);
        },
        (err) => {
          console.warn("[ON RAD4R Cloud] proposals listener:", err?.message || err);
        }
      );
    },

    async setProposalDecision(proposalId, decision) {
      if (!db || !proposalId) return false;
      if (!decision) {
        await deleteDoc(doc(db, "proposals", proposalId));
      } else {
        await setDoc(doc(db, "proposals", proposalId), {
          decision,
          updatedAt: serverTimestamp()
        });
      }
      return true;
    },

    subscribeProposalEdits(cb) {
      if (!db) {
        try {
          const cached = localStorage.getItem("onrad4r_proposal_edits_v1");
          if (cached) {
            const parsed = JSON.parse(cached);
            if (parsed && typeof parsed.edits === "object") cb({ edits: parsed.edits });
          }
        } catch (_) {}
        return () => {};
      }
      return onSnapshot(
        doc(db, "store_state", "proposal_edits"),
        (snap) => {
          const data = snap.exists() ? (snap.data() || {}) : {};
          const clean = {
            edits: data.edits && typeof data.edits === "object" ? data.edits : {}
          };
          try {
            localStorage.setItem("onrad4r_proposal_edits_v1", JSON.stringify(clean));
          } catch (_) {}
          cb(clean);
        },
        (err) => {
          console.warn("[ON RAD4R Cloud] proposal_edits listener:", err?.message || err);
        }
      );
    },

    async saveProposalEdits(editsObj) {
      const clean = {
        edits: editsObj && editsObj.edits && typeof editsObj.edits === "object" ? editsObj.edits : {}
      };
      try {
        localStorage.setItem("onrad4r_proposal_edits_v1", JSON.stringify(clean));
      } catch (_) {}
      if (!db) return false;
      await setDoc(doc(db, "store_state", "proposal_edits"), Object.assign({}, clean, {
        updatedAt: serverTimestamp()
      }));
      return true;
    },

    subscribeCustomers(cb) {
      if (!db) return () => {};
      return onSnapshot(
        collection(db, "customers"),
        (snap) => {
          const map = {};
          snap.forEach((d) => {
            map[d.id] = Object.assign({ id: d.id }, d.data() || {});
          });
          cb(map);
        },
        (err) => {
          console.warn("[ON RAD4R Cloud] customers listener:", err?.message || err);
        }
      );
    },

    async saveCustomerProfile(customerKey, profileObj) {
      if (!db || !customerKey) return false;
      const clean = {
        key: sanitizeStr(customerKey, 80),
        name: sanitizeStr(profileObj.name, 100),
        contact: sanitizeStr(profileObj.contact, 60),
        address: sanitizeStr(profileObj.address, 160),
        tag: sanitizeStr(profileObj.tag || "Regular", 32),
        notes: sanitizeStr(profileObj.notes, 500),
        updatedAt: serverTimestamp()
      };
      await setDoc(doc(db, "customers", customerKey), clean, { merge: true });
      return true;
    },

    async deleteCustomerProfile(customerKey) {
      if (!db || !customerKey) return false;
      await deleteDoc(doc(db, "customers", customerKey));
      return true;
    }
  }
};

window.ON_RAD4R_CLOUD = cloudApi;
window.dispatchEvent(new CustomEvent("onrad4r-cloud-ready", { detail: cloudApi }));
