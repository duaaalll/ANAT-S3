import { initializeApp } from 'https://www.gstatic.com/firebasejs/11.10.0/firebase-app.js';
import {
  getAuth,
  GoogleAuthProvider,
  onAuthStateChanged,
  signInWithPopup,
  signOut,
} from 'https://www.gstatic.com/firebasejs/11.10.0/firebase-auth.js';
import {
  doc,
  getFirestore,
  onSnapshot,
  serverTimestamp,
  setDoc,
  updateDoc,
} from 'https://www.gstatic.com/firebasejs/11.10.0/firebase-firestore.js';

const K_DONE = 'anat-done';
const K_TIME = 'anat-time';
const MAX_JSON_LEN = 4096;

const OperationType = {
  CREATE: 'create',
  UPDATE: 'update',
  DELETE: 'delete',
  LIST: 'list',
  GET: 'get',
  WRITE: 'write',
};

function readLocal(key) {
  try {
    const raw = localStorage.getItem(key);
    const parsed = raw ? JSON.parse(raw) : {};
    return parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {};
  } catch {
    return {};
  }
}

function sanitizeDone(obj) {
  const out = {};
  if (!obj || typeof obj !== 'object') return out;
  for (const [k, v] of Object.entries(obj)) {
    if (/^\d{1,4}$/.test(k) && v) out[k] = 1;
  }
  return out;
}

function sanitizeTime(obj) {
  const out = {};
  if (!obj || typeof obj !== 'object') return out;
  for (const [k, v] of Object.entries(obj)) {
    const n = Math.floor(Number(v) || 0);
    if (/^s\d{1,4}$/.test(k) && n > 0 && Number.isFinite(n)) out[k] = n;
  }
  return out;
}

function safeParseJson(str, sanitizer) {
  try {
    const parsed = JSON.parse(str || '{}');
    return sanitizer(parsed);
  } catch {
    return {};
  }
}

function mergeDone(localObj, remoteObj) {
  const out = { ...sanitizeDone(remoteObj) };
  for (const [k, v] of Object.entries(sanitizeDone(localObj))) {
    if (v) out[k] = 1;
  }
  return out;
}

function mergeTime(localObj, remoteObj) {
  const a = sanitizeTime(localObj);
  const b = sanitizeTime(remoteObj);
  const out = { ...b };
  for (const [k, v] of Object.entries(a)) {
    if (v > (out[k] || 0)) out[k] = v;
  }
  return out;
}

function serializeBounded(obj) {
  const json = JSON.stringify(obj);
  if (json.length <= MAX_JSON_LEN) return json;
  const trimmed = {};
  for (const [k, v] of Object.entries(obj)) {
    const candidate = JSON.stringify({ ...trimmed, [k]: v });
    if (candidate.length > MAX_JSON_LEN) break;
    trimmed[k] = v;
  }
  return JSON.stringify(trimmed);
}

function createBar() {
  const mn = document.querySelector('main');
  if (!mn) return null;
  const bar = document.createElement('div');
  bar.className = 'syncbar';
  bar.id = 'syncbar';
  const ic =
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.5 19a4.5 4.5 0 0 0 .9-8.9A6 6 0 0 0 6.7 8.5 4 4 0 0 0 7 19h10.5z"/><path d="M9 14l2 2 4-4"/></svg>';
  bar.innerHTML =
    '<span class="sb-t">' +
    ic +
    'Synchro tablette ↔ PC</span>' +
    '<span class="sb-st" id="sb-st">Connecte ton compte Google (1 clic) pour synchroniser tes coches et chronos</span>' +
    '<div class="sb-acts">' +
    '<button type="button" id="sb-in">Connecter Google</button>' +
    '<button type="button" id="sb-now" class="sb-sec" hidden>Synchroniser</button>' +
    '<button type="button" id="sb-out" class="sb-sec" hidden>Déconnecter</button>' +
    '</div>' +
    '<span class="sb-fb" id="sb-fb" hidden></span>';

  const offbar = document.getElementById('offbar');
  const gt = document.getElementById('gtime');
  if (offbar && offbar.parentNode === mn) offbar.insertAdjacentElement('afterend', bar);
  else if (gt && gt.parentNode === mn) gt.insertAdjacentElement('afterend', bar);
  else mn.insertBefore(bar, mn.firstChild);

  return {
    bar,
    st: document.getElementById('sb-st'),
    btnIn: document.getElementById('sb-in'),
    btnNow: document.getElementById('sb-now'),
    btnOut: document.getElementById('sb-out'),
    fb: document.getElementById('sb-fb'),
  };
}

async function initSync() {
  const ui = createBar();
  if (!ui) return;

  function setStatus(text, ok = false, err = false) {
    ui.st.textContent = text;
    ui.st.classList.toggle('ok', ok);
    ui.st.classList.toggle('err', err);
  }

  function showOpenInBrowserFallback() {
    const standaloneUrl = new URL(window.location.href);
    if (standaloneUrl.hostname === '127.0.0.1') standaloneUrl.hostname = 'localhost';
    ui.fb.hidden = false;
    ui.fb.innerHTML =
      'Popup bloqué ou aperçu intégré — <a href="' +
      standaloneUrl.toString().replace(/"/g, '&quot;') +
      '" target="_blank" rel="noopener noreferrer">Ouvrir dans le navigateur pour se connecter</a>';
  }

  let cfg;
  try {
    const resp = await fetch('./firebase-applet-config.json');
    if (!resp.ok) throw new Error('HTTP ' + resp.status);
    cfg = await resp.json();
  } catch {
    setStatus('Hors-ligne · synchro en pause (tes données restent enregistrées ici)');
    ui.btnIn.disabled = true;
    return;
  }

  const app = initializeApp(cfg);
  const db = getFirestore(app, cfg.firestoreDatabaseId);
  const auth = getAuth(app);

  function handleFirestoreError(error, operationType, path) {
    const u = auth.currentUser;
    const errInfo = {
      error: error instanceof Error ? error.message : String(error),
      operationType,
      path,
      authInfo: {
        userId: u ? u.uid : null,
        email: u ? u.email : null,
        emailVerified: u ? u.emailVerified : null,
        isAnonymous: u ? u.isAnonymous : null,
        tenantId: u ? u.tenantId : null,
        providerInfo: u && u.providerData
          ? u.providerData.map((p) => ({ providerId: p.providerId, email: p.email }))
          : [],
      },
    };
    console.error('Firestore Error: ', JSON.stringify(errInfo));
    setStatus('Erreur de synchro — recharge la page ou reconnecte-toi', false, true);
  }

  let currentUser = null;
  let unsubDoc = null;
  let hasRemoteDoc = false;
  let initialSynced = false;
  let applyingRemote = false;
  let pushTimer = null;
  let lastPushedDone = '';
  let lastPushedTime = '';

  function notifyLocalReload(key) {
    try {
      window.dispatchEvent(new StorageEvent('storage', { key }));
    } catch {
      const ev = document.createEvent('Event');
      ev.initEvent('storage', false, false);
      ev.key = key;
      window.dispatchEvent(ev);
    }
  }

  function applyLocalState(doneObj, timeObj) {
    applyingRemote = true;
    try {
      const doneStr = JSON.stringify(doneObj);
      const timeStr = JSON.stringify(timeObj);
      if (localStorage.getItem(K_DONE) !== doneStr) {
        localStorage.setItem(K_DONE, doneStr);
        notifyLocalReload(K_DONE);
      }
      if (localStorage.getItem(K_TIME) !== timeStr) {
        localStorage.setItem(K_TIME, timeStr);
        notifyLocalReload(K_TIME);
      }
    } catch {
      // ignore quota/private-mode errors
    } finally {
      applyingRemote = false;
    }
  }

  function fmtHour() {
    const d = new Date();
    return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
  }

  async function pushToCloud(force = false) {
    if (!currentUser || !initialSynced) return;
    const doneObj = sanitizeDone(readLocal(K_DONE));
    const timeObj = sanitizeTime(readLocal(K_TIME));
    const doneJson = serializeBounded(doneObj);
    const timeJson = serializeBounded(timeObj);
    if (!force && doneJson === lastPushedDone && timeJson === lastPushedTime) return;

    const path = 'syncStates/' + currentUser.uid;
    const ref = doc(db, 'syncStates', currentUser.uid);
    try {
      if (!hasRemoteDoc) {
        await setDoc(ref, {
          uid: currentUser.uid,
          doneJson,
          timeJson,
          createdAt: serverTimestamp(),
          updatedAt: serverTimestamp(),
        });
        hasRemoteDoc = true;
      } else {
        try {
          await updateDoc(ref, {
            doneJson,
            timeJson,
            updatedAt: serverTimestamp(),
          });
        } catch (uErr) {
          if (uErr && (uErr.code === 'not-found' || String(uErr.message || '').includes('No document to update'))) {
            await setDoc(ref, {
              uid: currentUser.uid,
              doneJson,
              timeJson,
              createdAt: serverTimestamp(),
              updatedAt: serverTimestamp(),
            });
            hasRemoteDoc = true;
          } else {
            throw uErr;
          }
        }
      }
      lastPushedDone = doneJson;
      lastPushedTime = timeJson;
      const label = currentUser.email || 'compte Google';
      setStatus('✓ Synchronisé (' + label + ') · ' + fmtHour(), true);
    } catch (err) {
      handleFirestoreError(err, hasRemoteDoc ? OperationType.UPDATE : OperationType.CREATE, path);
    }
  }

  function schedulePush(delayMs) {
    if (!currentUser || !initialSynced || applyingRemote) return;
    clearTimeout(pushTimer);
    pushTimer = setTimeout(() => {
      pushTimer = null;
      pushToCloud(false);
    }, delayMs);
  }

  window.addEventListener('anat-sync-local', (e) => {
    if (applyingRemote || !currentUser || !initialSynced) return;
    const key = e && e.detail ? e.detail.key : '';
    const reset = e && e.detail ? !!e.detail.reset : false;
    if (key === K_DONE || reset) schedulePush(300);
    else if (key === K_TIME) schedulePush(15000);
  });

  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden' && currentUser && initialSynced) {
      clearTimeout(pushTimer);
      pushTimer = null;
      pushToCloud(false);
    }
  });

  onAuthStateChanged(auth, (user) => {
    if (unsubDoc) {
      unsubDoc();
      unsubDoc = null;
    }
    clearTimeout(pushTimer);
    pushTimer = null;
    currentUser = user;
    hasRemoteDoc = false;
    initialSynced = false;
    lastPushedDone = '';
    lastPushedTime = '';
    ui.fb.hidden = true;

    if (!user) {
      ui.btnIn.hidden = false;
      ui.btnIn.disabled = false;
      ui.btnNow.hidden = true;
      ui.btnOut.hidden = true;
      setStatus('Connecte ton compte Google (1 clic) pour synchroniser tes coches et chronos');
      return;
    }

    ui.btnIn.hidden = true;
    ui.btnNow.hidden = false;
    ui.btnOut.hidden = false;
    setStatus('Connexion en cours…');

    const path = 'syncStates/' + user.uid;
    const ref = doc(db, 'syncStates', user.uid);
    unsubDoc = onSnapshot(
      ref,
      (snap) => {
        if (snap.metadata && snap.metadata.hasPendingWrites && initialSynced) return;

        const localDone = sanitizeDone(readLocal(K_DONE));
        const localTime = sanitizeTime(readLocal(K_TIME));

        if (!snap.exists()) {
          hasRemoteDoc = false;
          initialSynced = true;
          pushToCloud(true);
          return;
        }

        hasRemoteDoc = true;
        const data = snap.data() || {};
        const remoteDone = safeParseJson(data.doneJson, sanitizeDone);
        const remoteTime = safeParseJson(data.timeJson, sanitizeTime);

        if (!initialSynced) {
          const mergedDone = mergeDone(localDone, remoteDone);
          const mergedTime = mergeTime(localTime, remoteTime);
          applyLocalState(mergedDone, mergedTime);
          initialSynced = true;
          const rDoneStr = serializeBounded(remoteDone);
          const rTimeStr = serializeBounded(remoteTime);
          const mDoneStr = serializeBounded(mergedDone);
          const mTimeStr = serializeBounded(mergedTime);
          lastPushedDone = rDoneStr;
          lastPushedTime = rTimeStr;
          if (mDoneStr !== rDoneStr || mTimeStr !== rTimeStr) {
            pushToCloud(true);
          } else {
            const label = user.email || 'compte Google';
            setStatus('✓ Synchronisé (' + label + ') · ' + fmtHour(), true);
          }
          return;
        }

        // Subsequent live update from another device
        const nextTime =
          Object.keys(remoteTime).length === 0 ? {} : mergeTime(localTime, remoteTime);
        applyLocalState(remoteDone, nextTime);
        lastPushedDone = serializeBounded(remoteDone);
        lastPushedTime = serializeBounded(nextTime);
        const label = user.email || 'compte Google';
        setStatus('✓ Synchronisé (' + label + ') · ' + fmtHour(), true);
      },
      (err) => handleFirestoreError(err, OperationType.GET, path)
    );
  });

  ui.btnIn.addEventListener('click', async () => {
    const standaloneUrl = new URL(window.location.href);
    if (standaloneUrl.hostname === '127.0.0.1') {
      standaloneUrl.hostname = 'localhost';
      window.location.replace(standaloneUrl.toString());
      return;
    }
    if (window.self !== window.top) {
      showOpenInBrowserFallback();
      return;
    }
    ui.btnIn.disabled = true;
    ui.fb.hidden = true;
    setStatus('Ouverture de Google…');
    try {
      await signInWithPopup(auth, new GoogleAuthProvider());
    } catch (err) {
      ui.btnIn.disabled = false;
      const code = err && err.code ? err.code : '';
      if (
        code === 'auth/popup-blocked' ||
        code === 'auth/popup-closed-by-user' ||
        code === 'auth/cancelled-popup-request' ||
        code === 'auth/unauthorized-domain'
      ) {
        setStatus('Connexion interrompue ou domaine en cours d’activation.', false, true);
        showOpenInBrowserFallback();
      } else {
        setStatus('Connexion impossible (vérifie ta connexion internet).', false, true);
      }
    }
  });

  ui.btnNow.addEventListener('click', () => {
    pushToCloud(true);
  });

  ui.btnOut.addEventListener('click', async () => {
    await pushToCloud(false);
    await signOut(auth);
  });

  window.addEventListener('offline', () => {
    if (currentUser) setStatus('Hors-ligne · les modifs se synchroniseront au retour du Wi-Fi');
  });
  window.addEventListener('online', () => {
    if (currentUser && initialSynced) pushToCloud(false);
  });
}

initSync();
