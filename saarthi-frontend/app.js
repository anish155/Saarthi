const API = 'http://localhost:8000';
let allMerchants = [];
let currentStep = 1;

let currentUser = null;
let currentUserMerchant = null; // the merchant profile belonging to the logged-in user

const protectedPages = ['merchants', 'vouch', 'evaluate', 'voice', 'dashboard'];

// ── TRANSLATIONS ─────────────────────────────────────────────────────────────
const translations = {
  english: {
    brand_tag: 'Trust Beyond Collateral',
    nav_dashboard: 'Dashboard',
    nav_merchants: 'Merchants',
    nav_vouch: 'Community Vouch',
    nav_evaluate: 'My Eligibility',
    nav_voice: 'Voice Interview',
    language_label: 'Language',
    nav_login: 'Login',
    nav_logout: 'Logout',
    nav_logged_in_as: 'Logged in as',

    hero_eyebrow: 'JunctionX Kathmandu 2026',
    hero_title: 'Welcome back.',
    hero_sub: 'Your trust profile is live. View your score, submit a vouch, or start a voice interview below.',
    hero_title_guest: 'Your Years of Work Deserve Recognition.',
    hero_sub_guest: 'Seven years running a tea shop. Paid your supplier every week. Never missed a utility bill. Saarthi formalizes your proven creditworthiness so banks finally see what your community already knows.',
    button_view_merchants: 'View All Merchants',
    button_login_to_start: 'Login to Get Started',
    stat_merchants: 'Total Merchants',
    stat_trust_layers: 'Trust Layers',
    stat_consent: 'Consent-Based',
    stat_collateral: 'Collateral Required',
    section_trust: 'How Saarthi Builds Trust',
    pillar_history: 'Business History Recognition',
    pillar_history_desc: 'Years of operation, consistent supplier relationships, transaction volume, and payment discipline.',
    pillar_relationship: 'Relationship Depth',
    pillar_relationship_desc: 'Supplier relationships spanning months or years, landlord reliability, cooperative participation.',
    pillar_digital: 'Digital Patterns',
    pillar_digital_desc: 'QR payment activity, utility bill consistency, mobile wallet usage.',

    account_title: 'eSewa Merchant Account',
    account_sub: 'Login or sign up with your eSewa merchant identity.',
    login_heading: 'Login',
    signup_heading: 'New eSewa Merchant Signup',
    label_esewa_login: 'eSewa ID',
    label_esewa_id: 'eSewa ID',
    label_password: 'Password',
    button_login: 'Login with eSewa',
    button_signup: 'Create eSewa Account',
    placeholder_esewa_id: 'eSewa ID',
    placeholder_name: 'Your name',
    placeholder_password: 'Password',
    no_account_prompt: "Don't have an account?",
    link_signup: ' Sign up here',
    have_account_prompt: 'Already have an account?',
    link_login: ' Login here',

    merchants_title: 'Merchant Directory',
    button_refresh: '↻ Refresh',
    placeholder_search: 'Search by name or business…',
    loading_merchants: 'Loading merchants…',
    no_merchants_yet: 'No merchants registered yet.',
    could_not_load: 'Could not load merchants. Is the backend running?',

    vouch_title: 'Community Vouch Portal',
    vouch_sub: 'Vouch for another merchant in the Saarthi network.',
    label_vouch_merchant_id: 'Merchant ID to Vouch For',
    placeholder_merchant_id: 'e.g., M003',
    vouch_hint: 'Find this on the Merchants page. You cannot vouch for yourself.',
    label_reviewer_name: 'Your Business Name',
    placeholder_reviewer_name: 'Kathmandu Wholesale Traders',
    label_relationship_type: 'Relationship Type',
    label_trust_rating: 'Trust Rating (1–5)',
    label_relationship_years: 'Years of Business Relationship',
    label_vouch_comment: 'Vouch / Feedback Comment',
    placeholder_vouch_comment: 'This merchant has paid every invoice on time for 2 years...',
    button_submit_vouch: 'Submit Community Vouch →',

    evaluate_title: 'My Loan Eligibility',
    evaluate_sub: 'Your trust score and loan eligibility based on your profile.',
    evaluate_heading: 'My Evaluation',
    button_check_eligibility: 'Refresh My Eligibility',
    eval_placeholder: 'Loading your evaluation…',

    voice_title: 'Voice Interview',
    voice_sub: 'Psychometric trust assessment — answers are scored and added to your merchant profile.',
    label_language: 'Language',
    button_start_voice: 'Start Interview',
    voice_placeholder: 'Start the interview to begin your assessment.',
  },

  nepali: {
    brand_tag: 'धरौटीभन्दा परको विश्वास',
    nav_dashboard: 'ड्यासबोर्ड',
    nav_merchants: 'व्यापारीहरू',
    nav_vouch: 'सामुदायिक ग्यारेन्टी',
    nav_evaluate: 'मेरो पात्रता',
    nav_voice: 'भ्वाइस अन्तर्वार्ता',
    language_label: 'भाषा',
    nav_login: 'लगइन',
    nav_logout: 'लगआउट',
    nav_logged_in_as: 'लगइन गरिएको:',

    hero_eyebrow: 'जंक्शनएक्स काठमाडौं २०२६',
    hero_title: 'फेरि स्वागत छ।',
    hero_sub: 'तपाइँको ट्रस्ट प्रोफाइल सक्रिय छ। आफ्नो स्कोर हेर्नुहोस्, ग्यारेन्टी दिनुहोस् वा भ्वाइस अन्तर्वार्ता सुरु गर्नुहोस्।',
    hero_title_guest: 'तपाइँको वर्षौंको मेहनतले सम्मान पाउन योग्य छ।',
    hero_sub_guest: 'सात वर्षदेखि चिया पसल चलाउँदै। हरेक हप्ता आपूर्तिकर्तालाई तिरेको। सारथीले तपाइँको सिद्ध क्रेडिटयोग्यतालाई औपचारिक बनाउँछ।',
    button_view_merchants: 'सबै व्यापारीहरू हेर्नुहोस्',
    button_login_to_start: 'सुरु गर्न लगइन गर्नुहोस्',
    stat_merchants: 'कुल व्यापारीहरू',
    stat_trust_layers: 'विश्वास तहरू',
    stat_consent: 'सहमतिमा आधारित',
    stat_collateral: 'धरौटी आवश्यक',
    section_trust: 'सारथीले कसरी विश्वास बनाउँछ',
    pillar_history: 'व्यापार इतिहास पहिचान',
    pillar_history_desc: 'सञ्चालनका वर्षहरू, नियमित आपूर्तिकर्ता सम्बन्ध, कारोबार मात्रा र भुक्तानी अनुशासन।',
    pillar_relationship: 'सम्बन्धको गहिराइ',
    pillar_relationship_desc: 'महिनौं वा वर्षौंसम्मको आपूर्तिकर्ता सम्बन्ध, घरधनीको विश्वासनीयता, सहकारी सहभागिता।',
    pillar_digital: 'डिजिटल ढाँचाहरू',
    pillar_digital_desc: 'क्युआर भुक्तानी गतिविधि, उपयोगिता बिल नियमितता, मोबाइल वालेट प्रयोग।',

    account_title: 'ईसेवा व्यापारी खाता',
    account_sub: 'आफ्नो ईसेवा व्यापारी पहिचानले लगइन वा दर्ता गर्नुहोस्।',
    login_heading: 'लगइन',
    signup_heading: 'नयाँ ईसेवा व्यापारी दर्ता',
    label_esewa_login: 'ईसेवा आईडी',
    label_esewa_id: 'ईसेवा आईडी',
    label_password: 'पासवर्ड',
    button_login: 'ईसेवाबाट लगइन गर्नुहोस्',
    button_signup: 'ईसेवा खाता बनाउनुहोस्',
    placeholder_esewa_id: 'ईसेवा आईडी',
    placeholder_name: 'तपाइँको नाम',
    placeholder_password: 'पासवर्ड',
    no_account_prompt: 'खाता छैन?',
    link_signup: ' यहाँ दर्ता गर्नुहोस्',
    have_account_prompt: 'पहिले नै खाता छ?',
    link_login: ' यहाँ लगइन गर्नुहोस्',

    merchants_title: 'व्यापारी निर्देशिका',
    button_refresh: '↻ ताजा गर्नुहोस्',
    placeholder_search: 'नाम वा व्यापार खोज्नुहोस्…',
    loading_merchants: 'व्यापारीहरू लोड हुँदैछ…',
    no_merchants_yet: 'अहिले सम्म कोही व्यापारी दर्ता भएको छैन।',
    could_not_load: 'व्यापारीहरू लोड गर्न सकिएन।',

    vouch_title: 'सामुदायिक ग्यारेन्टी पोर्टल',
    vouch_sub: 'सारथी नेटवर्कमा अर्को व्यापारीलाई ग्यारेन्टी दिनुहोस्।',
    label_vouch_merchant_id: 'ग्यारेन्टी दिनु पर्ने व्यापारी आईडी',
    placeholder_merchant_id: 'उदाहरण: M003',
    vouch_hint: 'व्यापारी पृष्ठमा भेट्नुहुनेछ। आफैलाई ग्यारेन्टी दिन सकिँदैन।',
    label_reviewer_name: 'तपाइँको व्यापार नाम',
    placeholder_reviewer_name: 'काठमाडौं थोक व्यापारी',
    label_relationship_type: 'सम्बन्धको प्रकार',
    label_trust_rating: 'विश्वास मूल्याङ्कन (१–५)',
    label_relationship_years: 'व्यापार सम्बन्धका वर्षहरू',
    label_vouch_comment: 'ग्यारेन्टी / प्रतिक्रिया टिप्पणी',
    placeholder_vouch_comment: 'यस व्यापारीले २ वर्षमा हरेक इनभ्वाइस समयमा तिरेको छ…',
    button_submit_vouch: 'सामुदायिक ग्यारेन्टी पेश गर्नुहोस् →',

    evaluate_title: 'मेरो ऋण पात्रता',
    evaluate_sub: 'तपाइँको प्रोफाइलमा आधारित ट्रस्ट स्कोर र ऋण पात्रता।',
    evaluate_heading: 'मेरो मूल्याङ्कन',
    button_check_eligibility: 'पुनः जाँच गर्नुहोस्',
    eval_placeholder: 'तपाइँको मूल्याङ्कन लोड हुँदैछ…',

    voice_title: 'भ्वाइस अन्तर्वार्ता',
    voice_sub: 'मनोवैज्ञानिक ट्रस्ट मूल्याङ्कन — उत्तरहरू स्कोर भई तपाइँको प्रोफाइलमा थपिन्छन्।',
    label_language: 'भाषा',
    button_start_voice: 'अन्तर्वार्ता सुरु गर्नुहोस्',
    voice_placeholder: 'मूल्याङ्कन सुरु गर्न अन्तर्वार्ता सुरु गर्नुहोस्।',
  }
};

// ── I18N ─────────────────────────────────────────────────────────────────────
function getLang() {
  return document.getElementById('globalLang')?.value || localStorage.getItem('appLanguage') || 'english';
}

function applyTranslations(root = document) {
  const lang = getLang();
  const map = translations[lang] || translations.english;
  root.querySelectorAll('[data-translate]').forEach(el => {
    const key = el.dataset.translate;
    if (key && map[key] !== undefined) el.textContent = map[key];
  });
  root.querySelectorAll('[data-placeholder]').forEach(el => {
    const key = el.dataset.placeholder;
    if (key && map[key] !== undefined) el.placeholder = map[key];
  });
}

function setGlobalLanguage(lang) {
  const select = document.getElementById('globalLang');
  if (select) select.value = lang;
  localStorage.setItem('appLanguage', lang);
  applyTranslations(document);
  updateNavAuthUI();
  renderDashboard();
}

// ── AUTH UI ───────────────────────────────────────────────────────────────────
function updateNavAuthUI() {
  const area = document.getElementById('navAuthArea');
  if (!area) return;
  const lang = getLang();
  const map = translations[lang] || translations.english;

  if (currentUser) {
    area.innerHTML = `
      <div class="nav-user-info" style="position:relative;">
        <button class="btn btn-secondary btn-sm" onclick="toggleUserMenu()" style="display:flex;align-items:center;gap:0.4rem;">
          <strong>${currentUser.name || currentUser.esewa_id}</strong>
        </button>
        <div id="userDropdown" style="display:none;position:absolute;right:0;top:110%;background:var(--card);border:1px solid var(--border2);border-radius:var(--radius-sm);min-width:180px;z-index:500;box-shadow:var(--shadow-lg);overflow:hidden;">
          <div style="padding:0.65rem 1rem;font-size:0.75rem;color:var(--ink-dim);border-bottom:1px solid var(--border);">
            ${currentUser.esewa_id}
          </div>
          <button onclick="logoutUser()" style="width:100%;text-align:left;padding:0.65rem 1rem;background:none;border:none;color:var(--red);cursor:pointer;font-size:0.85rem;font-family:inherit;transition:background 0.15s;" onmouseover="this.style.background='rgba(217,95,95,0.08)'" onmouseout="this.style.background='none'">
            🚪 ${map.nav_logout}
          </button>
        </div>
      </div>`;
  } else {
    area.innerHTML = `<button class="btn btn-primary btn-sm" onclick="goTo('account')" data-translate="nav_login">${map.nav_login}</button>`;
  }
}

function toggleUserMenu() {
  const d = document.getElementById('userDropdown');
  if (d) d.style.display = d.style.display === 'none' ? 'block' : 'none';
}

document.addEventListener('click', (e) => {
  if (!e.target.closest('.nav-user-info')) {
    const d = document.getElementById('userDropdown');
    if (d) d.style.display = 'none';
  }
});

// ── LOGIN / SIGNUP TOGGLE ─────────────────────────────────────────────────────
function showSignup() {
  document.getElementById('loginCard').style.display = 'none';
  document.getElementById('signupCard').style.display = 'block';
}
function showLogin() {
  document.getElementById('signupCard').style.display = 'none';
  document.getElementById('loginCard').style.display = 'block';
}

// ── PERSISTENCE ───────────────────────────────────────────────────────────────
function loadSavedUser() {
  const saved = localStorage.getItem('esewaCurrentUser');
  if (saved) {
    try { currentUser = JSON.parse(saved); } catch { currentUser = null; }
  }
  updateNavAuthUI();
}

function logoutUser() {
  currentUser = null;
  currentUserMerchant = null;
  localStorage.removeItem('esewaCurrentUser');
  const d = document.getElementById('userDropdown');
  if (d) d.style.display = 'none';
  updateNavAuthUI();
  renderDashboard();
  goTo('dashboard');
  showToast('Logged out of your eSewa account.');
}

// ── LOGIN / SIGNUP ────────────────────────────────────────────────────────────
async function loginUser() {
  const esewaId  = document.getElementById('loginId')?.value.trim();
  const password = document.getElementById('loginPassword')?.value;
  if (!esewaId || !password) { showToast('Fill in all fields.'); return; }

  try {
    const res = await fetch(`${API}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ esewa_id: esewaId, password })
    });
    if (!res.ok) { showToast('Invalid eSewa ID or password.'); return; }
    const user = await res.json();
    currentUser = user;
    localStorage.setItem('esewaCurrentUser', JSON.stringify(user));
    updateNavAuthUI();
    await fetchCurrentUserMerchant();
    goTo('dashboard');
  } catch {
    showToast('Could not reach server. Is the backend running?');
  }
}

async function signupUser() {
  const esewaId  = document.getElementById('signupId')?.value.trim();
  const name     = document.getElementById('signupName')?.value.trim();
  const phone    = document.getElementById('signupPhone')?.value.trim();
  const password = document.getElementById('signupPassword')?.value;
  if (!esewaId || !name || !phone || !password) { showToast('Fill in all signup fields.'); return; }

  try {
    const res = await fetch(`${API}/api/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ esewa_id: esewaId, name, phone, password })
    });
    if (!res.ok) { showToast('eSewa ID already registered.'); return; }
    const user = await res.json();
    currentUser = user;
    localStorage.setItem('esewaCurrentUser', JSON.stringify(user));
    updateNavAuthUI();
    await fetchCurrentUserMerchant();
    goTo('dashboard');
    showToast('Account created.');
  } catch {
    showToast('Could not reach server. Is the backend running?');
  }
}

// ── FETCH CURRENT USER'S MERCHANT PROFILE ────────────────────────────────────
async function fetchCurrentUserMerchant() {
  if (!currentUser) { currentUserMerchant = null; return; }

  // merchant_id is already in the session payload returned by login/signup
  const mid = currentUser.merchant_id;
  if (!mid) { currentUserMerchant = null; return; }

  try {
    const res = await fetch(`${API}/api/merchants/${mid}`);
    if (!res.ok) { currentUserMerchant = null; return; }
    const data = await res.json();
    currentUserMerchant = data.merchant || data;
  } catch { currentUserMerchant = null; }
}

// ── API HEALTH CHECK ──────────────────────────────────────────────────────────
async function checkHealth() {
  const dot  = document.getElementById('apiStatusDot');
  const text = document.getElementById('apiStatusText');
  try {
    const res = await fetch(`${API}/health`, { signal: AbortSignal.timeout(3000) });
    if (res.ok) {
      if (dot)  dot.className    = 'status-dot online';
      if (text) text.textContent = 'API Connected';
    } else throw new Error();
  } catch {
    if (dot)  dot.className    = 'status-dot offline';
    if (text) text.textContent = 'API Offline';
  }
}

// ── NAVIGATION ────────────────────────────────────────────────────────────────
function goTo(page) {
  if (protectedPages.includes(page) && !currentUser) {
    showPageModal('You must login with eSewa to access this page.', 3000);
    page = 'account';
  }

  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
  const targetPage = document.getElementById(`page-${page}`);
  if (targetPage) targetPage.classList.add('active');
  document.querySelector(`[data-page="${page}"]`)?.classList.add('active');

  if (page === 'dashboard') renderDashboard();
  if (page === 'merchants') loadMerchants();
  if (page === 'evaluate')  runMyEvaluation();
  if (page === 'voice')     setupVoicePage();
  if (page === 'account') {
    showLogin();
  }
}

document.querySelectorAll('.nav-link').forEach(link => {
  link.addEventListener('click', e => {
    e.preventDefault();
    goTo(link.dataset.page);
  });
});

// ── DASHBOARD ────────────────────────────────────────────────────────────────
function renderDashboard() {
  const lang = getLang();
  const map  = translations[lang] || translations.english;
  const hero = document.getElementById('dashboardHero');
  if (!hero) return;

  if (!currentUser) {
    // Guest view
    hero.innerHTML = `
      <div class="hero">
        <div class="hero-text">
          <p class="hero-eyebrow" data-translate="hero_eyebrow">${map.hero_eyebrow}</p>
          <h1 class="hero-title">${map.hero_title_guest}</h1>
          <p class="hero-sub">${map.hero_sub_guest}</p>
          <div class="hero-actions">
            <button class="btn btn-primary" onclick="goTo('account')">${map.button_login_to_start}</button>
            <button class="btn btn-ghost" onclick="goTo('merchants')">${map.button_view_merchants}</button>
          </div>
        </div>
        <div class="hero-card">
          <div class="trust-card">
            <div class="trust-card-header">
              <span class="tc-label">Sample Profile</span>
              <span class="tc-badge">7 Years Operating</span>
            </div>
            <div class="tc-name">Ram Dai</div>
            <div class="tc-sub">Tea Shop · Thamel, Kathmandu</div>
            <div class="tc-score-ring">
              <svg viewBox="0 0 120 120" class="ring-svg" width="140" height="140">
                <circle cx="60" cy="60" r="50" fill="none" stroke="#3d3630" stroke-width="8"/>
                <circle cx="60" cy="60" r="50" id="sampleRing" fill="none" stroke="#e87c3e" stroke-width="8" stroke-dasharray="314" stroke-dashoffset="75"/>
              </svg>
              <div class="ring-label">
                <span class="ring-num">76</span>
                <span class="ring-unit">/ 100</span>
              </div>
            </div>
            <div class="tc-tags">
              <span class="tag green">4 Regular Suppliers</span>
              <span class="tag green">Established Business</span>
            </div>
          </div>
        </div>
      </div>`;
    setTimeout(() => {
      const ring = document.getElementById('sampleRing');
      if (ring) ring.style.strokeDashoffset = '75';
    }, 600);
  } else {
    // Logged-in user view
    const m = currentUserMerchant;
    const score = m?.trust_score?.value ?? m?.trust_score ?? m?.score ?? null;
    const scoreColor = score !== null
      ? (score >= 70 ? 'var(--green)' : score >= 50 ? 'var(--yellow)' : 'var(--red)')
      : 'var(--ink-dim)';
    const dashOffset = score !== null ? Math.round(314 - (score / 100) * 314) : 314;
    const ringColor  = score !== null ? scoreColor : 'var(--border2)';
    const conf = m?.trust_score?.confidence_label || m?.confidence_level || '';
    const tags = (m?.trust_tags || m?.tags || []).map(t =>
      `<span class="tag ${tagColor(t)}">${t}</span>`).join('');

    hero.innerHTML = `
      <div class="hero">
        <div class="hero-text">
          <p class="hero-eyebrow">${map.hero_eyebrow}</p>
          <h1 class="hero-title">${map.hero_title} ${currentUser.name || currentUser.esewa_id}.</h1>
          <p class="hero-sub">${map.hero_sub}</p>
          <div class="hero-actions">
            <button class="btn btn-primary" onclick="goTo('evaluate')">${map.button_check_eligibility || 'Check My Eligibility'}</button>
            <button class="btn btn-ghost" onclick="goTo('voice')">${map.button_start_voice || 'Voice Interview'}</button>
          </div>
          ${m ? `<div style="margin-top:1rem;font-size:0.82rem;color:var(--ink-dim)">Merchant ID: <strong style="color:var(--accent)">${m.id || m.merchant_id || '—'}</strong></div>` : '<div style="margin-top:1rem;font-size:0.82rem;color:var(--ink-dim)">No merchant profile linked yet. Contact an admin to register your business.</div>'}
        </div>
        <div class="hero-card">
          <div class="trust-card">
            <div class="trust-card-header">
              <span class="tc-label">${m ? 'My Trust Profile' : 'Trust Profile'}</span>
              ${m ? `<span class="tc-badge">${(m.years_of_operation || 0)} Yrs Operating</span>` : ''}
            </div>
            <div class="tc-name">${currentUser.name || currentUser.esewa_id}</div>
            <div class="tc-sub">${m ? `${m.business_name || m.business_category || ''} · ${m.location || 'Nepal'}` : 'eSewa Account'}</div>
            <div class="tc-score-ring">
              <svg viewBox="0 0 120 120" class="ring-svg" width="140" height="140">
                <circle cx="60" cy="60" r="50" fill="none" stroke="#3d3630" stroke-width="8"/>
                <circle cx="60" cy="60" r="50" id="userScoreRing" fill="none" stroke="${ringColor}" stroke-width="8" stroke-dasharray="314" stroke-dashoffset="${dashOffset}"/>
              </svg>
              <div class="ring-label">
                <span class="ring-num" style="color:${scoreColor}">${score !== null ? score : '—'}</span>
                <span class="ring-unit">/ 100</span>
              </div>
            </div>
            ${conf ? `<div class="tc-confidence">Confidence: <strong>${conf}</strong></div>` : ''}
            <div class="tc-tags">${tags || (m ? '' : '<span class="tag orange">No profile linked</span>')}</div>
          </div>
        </div>
      </div>`;
  }
}

// ── LOAD MERCHANTS ────────────────────────────────────────────────────────────
async function loadMerchants() {
  const grid = document.getElementById('merchantGrid');
  const lang = getLang();
  const map  = translations[lang] || translations.english;
  grid.innerHTML = `<div class="empty-state">${map.loading_merchants}</div>`;
  try {
    const res = await fetch(`${API}/api/merchants`);
    if (!res.ok) throw new Error();
    const data = await res.json();
    allMerchants = Array.isArray(data) ? data : (data.merchants || data.data || []);
    const statEl = document.querySelector('#stat-merchants .stat-num');
    if (statEl) statEl.textContent = allMerchants.length;
    renderMerchants(allMerchants);
  } catch {
    grid.innerHTML = `<div class="empty-state">${map.could_not_load}</div>`;
  }
}

function renderMerchants(list) {
  const grid = document.getElementById('merchantGrid');
  const lang = getLang();
  const map  = translations[lang] || translations.english;
  if (!list.length) {
    grid.innerHTML = `<div class="empty-state">${map.no_merchants_yet}</div>`;
    return;
  }

  grid.innerHTML = list.map(m => {
    const score      = m.trust_score?.value ?? m.trust_score ?? m.score ?? '—';
    const confidence = m.trust_score?.confidence_label || m.confidence_level || '';
    const tags       = (m.trust_tags || m.tags || []).map(t =>
      `<span class="tag ${tagColor(t)}">${t}</span>`).join('');
    const scoreColor = typeof score === 'number'
      ? (score >= 70 ? 'var(--green)' : score >= 50 ? 'var(--yellow)' : 'var(--red)')
      : 'var(--ink-dim)';
    const myId = currentUserMerchant?.id || currentUserMerchant?.merchant_id;
    const isMe = myId && (m.id === myId || m.merchant_id === myId);

    return `
      <div class="merchant-card${isMe ? ' my-card' : ''}">
        ${isMe ? '<div style="font-size:0.68rem;color:var(--accent);font-weight:700;margin-bottom:0.4rem;text-transform:uppercase;letter-spacing:0.06em">● You</div>' : ''}
        <div class="mc-header">
          <div>
            <div class="mc-name">${m.name || 'Unknown'}</div>
            <div class="mc-biz">${m.business_name || m.business_category || ''}</div>
          </div>
          <div class="mc-score">
            <div class="mc-score-num" style="color:${scoreColor}">${score}</div>
            <div class="mc-score-label">Trust Score</div>
          </div>
        </div>
        ${confidence ? `<div style="font-size:0.75rem;color:var(--ink-dim)">Confidence: ${confidence}</div>` : ''}
        <div class="mc-location">📍 ${m.location || m.district || 'Nepal'}</div>
        <div class="mc-tags">${tags}</div>
        <div style="margin-top:0.6rem;font-size:0.72rem;color:var(--ink-faint)">ID: ${m.id || m.merchant_id || '—'}</div>
      </div>`;
  }).join('');
}

function filterMerchants() {
  const q = document.getElementById('searchInput')?.value.toLowerCase().trim() || '';
  renderMerchants(allMerchants.filter(m =>
    (m.name || '').toLowerCase().includes(q) ||
    (m.business_name || '').toLowerCase().includes(q) ||
    (m.business_category || '').toLowerCase().includes(q) ||
    (m.location || '').toLowerCase().includes(q)
  ));
}

function clearMerchantSearch() {
  const input = document.getElementById('searchInput');
  if (!input) return;
  input.value = '';
  filterMerchants();
  input.focus();
}

function tagColor(t) {
  t = t.toLowerCase();
  if (t.includes('verified') || t.includes('stable') || t.includes('consistent')) return 'green';
  if (t.includes('seasonal') || t.includes('moderate') || t.includes('partial'))  return 'yellow';
  if (t.includes('risk') || t.includes('flag') || t.includes('suspicious'))       return 'red';
  return 'orange';
}

// ── MY EVALUATION (auto-loads logged-in user's merchant) ─────────────────────
async function runMyEvaluation() {
  if (!currentUser) { showToast('Login to check your eligibility.'); return; }

  const result = document.getElementById('evalResult');
  result.innerHTML = '<div class="eval-placeholder"><span class="placeholder-icon">◈</span><p>Loading your evaluation…</p></div>';

  // Ensure we have the merchant
  if (!currentUserMerchant) await fetchCurrentUserMerchant();

  const mid = currentUserMerchant?.id || currentUserMerchant?.merchant_id;
  if (!mid) {
    result.innerHTML = `<div class="eval-placeholder" style="color:var(--ink-dim)">
      <span>◈</span><p>No merchant profile linked to your eSewa account yet.<br>Contact an admin to register your business.</p>
    </div>`;
    return;
  }

  try {
    const res = await fetch(`${API}/api/trust/evaluate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ merchant_id: mid })
    });
    if (!res.ok) throw new Error(await res.text());
    const d = await res.json();
    renderTrustResult(d, result);
  } catch (e) {
    result.innerHTML = `<div class="eval-placeholder" style="color:var(--red)">
      <span>⚠</span><p>Evaluation failed. ${e.message || 'Check connection'}</p>
    </div>`;
  }
}

function renderTrustResult(d, container) {
  const score           = d.trust_score?.value ?? d.trust_score ?? 0;
  const confidenceValue = d.trust_score?.confidence_value ?? d.confidence_value ?? 0;
  const conf            = d.trust_score?.confidence_label || d.confidence_level || 'Unknown';
  const name            = d.merchant_name || d.name || currentUser?.name || 'You';
  const breakdown       = d.component_scores || d.score_breakdown || {};
  const tags            = d.trust_tags || d.tags || [];
  const risks           = d.risk_indicators || d.risks || [];
  const review          = d.manual_review_recommended ?? (d.review_recommendation?.includes('Manual'));
  const eligible        = score >= 55 && confidenceValue >= 55;
  const eligibilityMessage = eligible ? 'Eligible for loan' : 'Not eligible for loan yet';
  const eligibilityColor   = eligible ? 'var(--green)' : 'var(--red)';
  const scoreColor         = score >= 70 ? 'var(--green)' : score >= 50 ? 'var(--yellow)' : 'var(--red)';

  const breakdownRows = Object.entries(breakdown).map(([k, v]) => {
    const label = k.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    const pct   = typeof v === 'number' ? Math.min(100, Math.round(v)) : 0;
    return `
      <div class="breakdown-item">
        <div class="breakdown-label">${label}</div>
        <div class="breakdown-bar"><div class="breakdown-bar-fill" style="width:${pct}%"></div></div>
        <div class="breakdown-value">${pct}</div>
      </div>`;
  }).join('');

  const riskRows = risks.map(r =>
    `<div class="risk-item"><span class="risk-icon">⚠</span><span>${r}</span></div>`
  ).join('');

  const tagHTML = tags.map(t => `<span class="tag ${tagColor(t)}">${t}</span>`).join('');

  container.innerHTML = `
    <div class="score-display">
      <div class="score-big" style="color:${scoreColor}">${score}</div>
      <div class="score-meta">
        <div class="score-label">Your Trust Score</div>
        <div class="score-merchant">${name}</div>
        <div class="score-confidence">Confidence: <strong>${conf}</strong></div>
        <div class="score-tags">${tagHTML}</div>
      </div>
    </div>
    <div style="margin-top:1rem;padding:0.9rem 1rem;background:${eligible ? 'rgba(90,173,122,0.12)' : 'rgba(217,95,95,0.12)'};border-radius:10px;border:1px solid ${eligible ? 'rgba(90,173,122,0.2)' : 'rgba(217,95,95,0.2)'};color:${eligibilityColor};font-weight:700;">
      ${eligibilityMessage}
      <div style="margin-top:0.35rem;color:var(--ink-faint);font-size:0.86rem;">
        Based on eSewa payment behavior, community trust, and document confidence.
      </div>
    </div>
    ${breakdownRows ? `<div class="breakdown-title">Score Breakdown</div>${breakdownRows}` : ''}
    ${riskRows ? `<div class="risk-section"><div class="breakdown-title">Risk Indicators</div>${riskRows}</div>` : ''}
    ${review ? `<div style="margin-top:1.5rem;padding:0.75rem 1rem;background:rgba(227,176,75,0.1);border:1px solid rgba(227,176,75,0.3);border-radius:8px;font-size:0.82rem;color:var(--yellow)">⚠ <strong>Manual Review Recommended</strong></div>` : ''}
    <div style="margin-top:1.5rem;padding:0.75rem;background:var(--surface);border-radius:8px;font-size:0.75rem;color:var(--ink-faint)">
      Saarthi is a trust engine for community recognition.
    </div>`;

  setTimeout(() => {
    container.querySelectorAll('.breakdown-bar-fill').forEach(el => {
      const w = el.style.width; el.style.width = '0';
      setTimeout(() => el.style.width = w, 50);
    });
  }, 50);
}

// ── COMMUNITY VOUCH ───────────────────────────────────────────────────────────
async function submitVouch() {
  if (!currentUser) { showToast('Login with your eSewa account to submit a vouch.'); return; }

  const mid = document.getElementById('v-merchant-id').value.trim();
  if (!mid) { showToast('⚠ Please enter a Merchant ID.'); return; }

  // Prevent self-vouching
  const myId = currentUserMerchant?.id || currentUserMerchant?.merchant_id;
  if (myId && mid === myId) {
    showToast('⚠ You cannot vouch for yourself.');
    return;
  }

  // Also check by esewa_id match in the loaded merchant list
  const target = allMerchants.find(m => m.id === mid || m.merchant_id === mid);
  if (target && (target.esewa_user_id === currentUser.esewa_id || target.esewa_id === currentUser.esewa_id)) {
    showToast('⚠ You cannot vouch for yourself.');
    return;
  }

  const rating = parseInt(document.getElementById('v-rating').value);
  if (isNaN(rating) || rating < 4) { showToast('Only trustworthy vouches with rating 4 or 5 are accepted.'); return; }

  const payload = {
    merchant_id:   mid,
    reviewer_name: document.getElementById('v-name').value || currentUser.name || currentUser.esewa_id,
    reviewer_type: document.getElementById('v-type').value,
    rating,
    comment:       document.getElementById('v-comment').value,
    years_known:   parseFloat(document.getElementById('v-years').value) || 1
  };

  try {
    const res = await fetch(`${API}/api/merchants/${mid}/review`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload)
    });
    if (res.ok) {
      showToast('✓ Vouch submitted! Merchant score will update.');
      document.getElementById('v-comment').value = '';
      document.getElementById('v-merchant-id').value = '';
    } else {
      const err = await res.json().catch(() => ({}));
      showToast(`⚠ Failed: ${err.detail || res.statusText}`);
    }
  } catch {
    showToast('Failed to submit vouch. Is the backend running?');
  }
}

// ── VOICE INTERVIEW (auto-uses logged-in user's merchant ID) ─────────────────
function setupVoicePage() {
  // Nothing to pre-fill now — the merchant ID is injected at interview time
}

let recognition;
let isListening = false;
let currentVoiceSessionId = null;

async function startVoiceInterview() {
  if (!currentUser) { showToast('Please login first.'); return; }

  const lang = document.getElementById('voiceLang').value;

  // Ensure merchant is loaded
  if (!currentUserMerchant) await fetchCurrentUserMerchant();
  const mid = currentUserMerchant?.id || currentUserMerchant?.merchant_id || null;

  currentVoiceSessionId = null;

  const result = document.getElementById('voiceResult');
  result.innerHTML = `
    <div class="voice-empty">
      <div class="voice-orb thinking" aria-hidden="true"><span></span><span></span><span></span></div>
      <p>Preparing interview...</p>
    </div>`;

  try {
    const res = await fetch(`${API}/api/voice/questions`, { method: 'GET', headers: { 'Content-Type': 'application/json' } });
    if (!res.ok) throw new Error(await res.text());
    const d = await res.json();
    renderVoiceUI(d, result, mid, lang);
  } catch (e) {
    result.innerHTML = `<div class="voice-empty voice-error">
      <div class="voice-orb idle" aria-hidden="true"><span></span><span></span><span></span></div>
      <p>Failed to start. ${e.message || 'Check connection'}</p>
    </div>`;
  }
}

function renderVoiceUI(d, container, mid, lang) {
  const questions = d.questions || [];
  if (!questions.length) {
    container.innerHTML = '<div class="voice-empty"><p>No questions found.</p></div>';
    return;
  }

  // Store merchant id in a data attr so submitVoiceResponse can read it
  container.dataset.merchantId = mid || '';

  container.innerHTML = `
    <div class="voice-session">
      <div class="voice-session-main">
        <div class="voice-orb idle" id="voiceOrb" aria-hidden="true">
          <span></span><span></span><span></span>
        </div>
        <p id="micStatus" class="voice-status">Saarthi is greeting you...</p>
        <button id="micBtn" class="voice-mic-btn" onclick="toggleMic()" aria-label="Start or stop listening">
          <span class="voice-mic-dot"></span>
        </button>
        <div id="transcriptPreview" class="voice-transcript"></div>
        <div id="voiceAudioContainer" class="voice-response"></div>
        ${mid ? `<div style="margin-top:0.75rem;font-size:0.72rem;color:var(--ink-faint)">Recording for Merchant ID: <strong>${mid}</strong></div>` : '<div style="margin-top:0.75rem;font-size:0.72rem;color:var(--yellow)">⚠ No merchant profile linked — scores will not be saved.</div>'}
      </div>
    </div>`;

  submitVoiceResponse("namaste");
}

function toggleMic() {
  const micBtn            = document.getElementById('micBtn');
  const micStatus         = document.getElementById('micStatus');
  const transcriptPreview = document.getElementById('transcriptPreview');
  const voiceOrb          = document.getElementById('voiceOrb');
  const lang              = document.getElementById('voiceLang').value;

  if (!recognition) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) { micStatus.textContent = 'Speech recognition not supported. Use Chrome or Edge.'; return; }
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;

    recognition.onstart  = () => {
      micStatus.textContent = 'Listening...';
      micBtn.classList.add('listening');
      voiceOrb?.classList.remove('idle', 'thinking');
      voiceOrb?.classList.add('listening');
    };
    recognition.onresult = (event) => {
      let transcript = '';
      for (let i = event.resultIndex; i < event.results.length; i++) transcript += event.results[i][0].transcript;
      if (event.results[event.results.length - 1].isFinal) {
        transcriptPreview.textContent = `You said: "${transcript}"`;
        submitVoiceResponse(transcript);
      } else {
        transcriptPreview.textContent = `Listening: "${transcript}"`;
      }
    };
    recognition.onend  = () => {
      isListening = false;
      micBtn.classList.remove('listening');
      voiceOrb?.classList.remove('listening');
      voiceOrb?.classList.add('idle');
    };
    recognition.onerror = (event) => {
      const msgs = { 'network': 'Network error.', 'no-speech': 'No speech detected.', 'audio-capture': 'Microphone not available.', 'not-allowed': 'Microphone access denied.' };
      micStatus.textContent = msgs[event.error] || `Error: ${event.error}`;
      isListening = false;
      micBtn.classList.remove('listening');
      voiceOrb?.classList.remove('listening');
      voiceOrb?.classList.add('idle');
    };
  }

  if (isListening) {
    recognition.stop();
    micBtn.classList.remove('listening');
    voiceOrb?.classList.remove('listening');
    voiceOrb?.classList.add('thinking');
    micStatus.textContent = 'Processing answer...';
  } else {
    recognition.lang = (lang === 'nepali') ? 'ne-NP' : 'en-US';
    try { recognition.start(); isListening = true; }
    catch (e) { console.log('Recognition already active:', e); }
  }
}

async function submitVoiceResponse(text) {
  const aud       = document.getElementById('voiceAudioContainer');
  const micStatus = document.getElementById('micStatus');
  const voiceOrb  = document.getElementById('voiceOrb');
  const lang      = document.getElementById('voiceLang')?.value || 'nepali';

  // Get merchant ID from the container's data attribute (set at interview start)
  const merchantId = document.getElementById('voiceResult')?.dataset.merchantId ||
                     currentUserMerchant?.id || currentUserMerchant?.merchant_id || null;

  micStatus.textContent = 'Saarthi is thinking...';
  voiceOrb?.classList.remove('idle', 'listening');
  voiceOrb?.classList.add('thinking');
  aud.innerHTML = '<div class="voice-thinking">AI is thinking...</div>';

  try {
    const res = await fetch(`${API}/api/voice/interview`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        answer: text,
        language: lang,
        merchant_id: merchantId,
        session_id: currentVoiceSessionId
      })
    });
    if (!res.ok) throw new Error(`API error: ${res.status}`);
    const d = await res.json();
    if (d.session_id) currentVoiceSessionId = d.session_id;
    micStatus.textContent = 'Response ready';
    voiceOrb?.classList.remove('thinking');
    voiceOrb?.classList.add('idle');

    const audioSrc = d.voice_url?.startsWith('data:')
      ? d.voice_url
      : (d.voice_url ? `${API}${d.voice_url}?t=${Date.now()}` : '');
    const audioHtml = audioSrc ? `<audio id="voiceReplyAudio" controls autoplay><source src="${audioSrc}" type="audio/mpeg"></audio>` : '';
    const scoreHtml = typeof d.interview_score === 'number'
      ? `<div style="margin-top:0.55rem;font-size:0.78rem;color:var(--ink-faint)">Interview score: ${d.interview_score}/100${d.completed ? ' · saved to your profile' : ''}</div>`
      : '';

    aud.innerHTML = `
      <div class="voice-answer">
        <strong>Saarthi</strong>
        <p>${d.assistant_text}</p>
        ${scoreHtml}
        ${audioHtml}
      </div>`;
    document.getElementById('voiceReplyAudio')?.play().catch(() => {});

    // If interview just completed, refresh the user's merchant data so dashboard score updates
    if (d.completed) {
      await fetchCurrentUserMerchant();
    }
  } catch (e) {
    micStatus.textContent = 'Error: ' + e.message;
    voiceOrb?.classList.remove('thinking', 'listening');
    voiceOrb?.classList.add('idle');
    aud.innerHTML = `<div class="voice-error">Failed to get AI response.</div>`;
  }
}

// ── UTILITIES ─────────────────────────────────────────────────────────────────
function showMsg(id, type, msg) {
  const el = document.getElementById(id);
  if (!el) return;
  el.className = `submit-msg ${type}`;
  el.textContent = msg;
  el.classList.remove('hidden');
  clearTimeout(el._hideTimer);
  el._hideTimer = setTimeout(() => {
    el.classList.add('hidden');
    el.textContent = '';
  }, 3000);
}

let toastTimer;
function showToast(msg) {
  const t = document.getElementById('toast');
  if (!t) return;
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    t.classList.remove('show');
    setTimeout(() => {
      if (!t.classList.contains('show')) t.textContent = '';
    }, 220);
  }, 3000);
}

let pageModalTimer;
function showPageModal(message, ms = 3000) {
  const el = document.getElementById('pageModal');
  if (!el) return showToast(message);
  el.textContent = message;
  el.classList.remove('hidden');
  void el.offsetWidth;
  el.classList.add('show');
  clearTimeout(pageModalTimer);
  pageModalTimer = setTimeout(() => {
    el.classList.remove('show');
    el.classList.add('hidden');
  }, ms);
}

// ── INIT ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  loadSavedUser();
  if (currentUser) await fetchCurrentUserMerchant();
  checkHealth();
  setInterval(checkHealth, 15000);
  const savedLang = localStorage.getItem('appLanguage') || 'english';
  setGlobalLanguage(savedLang);
  renderDashboard();
});