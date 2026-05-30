/* ─────────────────────────────────────────
   SAARTHI · Frontend App Logic
   Connects to FastAPI backend at localhost:8000
───────────────────────────────────────── */

const API = 'http://localhost:8000';
let allMerchants = [];
let currentStep = 1;

// ── API HEALTH CHECK ─────────────────────────────
async function checkHealth() {
  const dot  = document.getElementById('apiStatusDot');
  const text = document.getElementById('apiStatusText');
  try {
    const res = await fetch(`${API}/health`, { signal: AbortSignal.timeout(3000) });
    if (res.ok) {
      dot.className  = 'status-dot online';
      text.textContent = 'API Connected';
    } else throw new Error();
  } catch {
    dot.className  = 'status-dot offline';
    text.textContent = 'API Offline';
  }
}

// ── NAVIGATION ───────────────────────────────────
function goTo(page) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
  document.getElementById(`page-${page}`).classList.add('active');
  document.querySelector(`[data-page="${page}"]`)?.classList.add('active');

  // Side effects per page
  if (page === 'merchants') loadMerchants();
  if (page === 'evaluate')  loadMerchantSelect();
}

document.querySelectorAll('.nav-link').forEach(link => {
  link.addEventListener('click', e => {
    e.preventDefault();
    goTo(link.dataset.page);
  });
});

// ── STEP FORM ────────────────────────────────────
function nextStep(to) {
  // Mark current as done
  const prev = document.querySelector(`.step[data-step="${currentStep}"]`);
  if (prev) { prev.classList.remove('active'); prev.classList.add('done'); }

  document.getElementById(`step-${currentStep}`).classList.remove('active');
  currentStep = to;
  document.getElementById(`step-${to}`).classList.add('active');

  const next = document.querySelector(`.step[data-step="${to}"]`);
  if (next) { next.classList.remove('done'); next.classList.add('active'); }
  window.scrollTo({ top: 200, behavior: 'smooth' });
}

// ── REFERENCES (Economic Relationships) ──────────
function addReference() {
  const list = document.getElementById('refList');
  const card = document.createElement('div');
  card.className = 'ref-card';
  card.innerHTML = `
    <div class="ref-row">
      <input type="text" class="ref-input" placeholder="Supplier / Reference Name" data-field="name"/>
      <select class="ref-input" data-field="type">
        <option value="supplier">Supplier</option>
        <option value="landlord">Landlord</option>
        <option value="cooperative">Cooperative</option>
        <option value="merchant">Nearby Merchant</option>
      </select>
    </div>
    <div class="ref-row">
      <input type="tel" class="ref-input" placeholder="Phone Number" data-field="phone"/>
      <input type="number" class="ref-input" placeholder="Months of relationship" data-field="months" min="1"/>
    </div>
    <div class="ref-row">
      <select class="ref-input" data-field="payment_consistency">
        <option value="always">Always pays on time</option>
        <option value="mostly">Mostly on time</option>
        <option value="sometimes">Sometimes delayed</option>
        <option value="often">Often delayed</option>
      </select>
      <input type="number" class="ref-input" placeholder="Transactions completed" data-field="transactions" min="0"/>
    </div>
    <button class="btn btn-ghost" onclick="this.closest('.ref-card').remove()" style="font-size:0.75rem;padding:0.3rem 0.75rem;margin-top:0.25rem">✕ Remove</button>
  `;
  list.appendChild(card);
}

function collectReferences() {
  return [...document.querySelectorAll('#refList .ref-card')].map(card => {
    const f = field => card.querySelector(`[data-field="${field}"]`)?.value || '';
    return {
      name: f('name'), 
      type: f('type'), 
      phone: f('phone'),
      months_known: parseInt(f('months')) || 0,
      payment_consistency: f('payment_consistency'),
      transactions_completed: parseInt(f('transactions')) || 0
    };
  });
}

// ── SUBMIT MERCHANT (Onboarding) ─────────────────
async function submitMerchant() {
  const consent = document.getElementById('f-consent').checked;
  if (!consent) { showToast('⚠ Please obtain merchant consent first.', 'warn'); return; }

  const name = document.getElementById('f-name').value.trim();
  const phone = document.getElementById('f-phone').value.trim();
  const bname = document.getElementById('f-bname').value.trim();
  const bcategory = document.getElementById('f-bcategory').value;
  
  if (!bname || !bcategory) {
    showMsg('submitMsg', 'error', 'Business name and category are required (Step 1).');
    return;
  }
  
  if (!name || !phone) {
    showMsg('submitMsg', 'error', 'Name and phone are required (Step 4).');
    return;
  }

  const btn = document.getElementById('submitBtn');
  btn.disabled = true; btn.textContent = 'Creating profile…';

  const payload = {
    name, phone,
    citizenship_number: document.getElementById('f-citizenship').value.trim(),
    location: document.getElementById('f-location').value.trim(),
    gender: document.getElementById('f-gender').value,
    education_level: document.getElementById('f-education').value,
    business_name: bname,
    business_category: bcategory,
    years_of_operation: parseInt(document.getElementById('f-years').value) || 0,
    estimated_monthly_income: parseInt(document.getElementById('f-income').value) || 0,
    number_of_suppliers: parseInt(document.getElementById('f-supplier-count').value) || 0,
    monthly_transactions: parseInt(document.getElementById('f-monthly-transactions').value) || 0,
    seasonal_pattern: document.getElementById('f-seasonal').value,
    loan_purpose: document.getElementById('f-loanpurpose').value,
    qr_payment_frequency: document.getElementById('f-qr').value,
    mobile_wallet: document.getElementById('f-wallet').value,
    utility_payment_habit: document.getElementById('f-utility').value,
    mobile_recharge_frequency: document.getElementById('f-recharge').value,
    references: collectReferences(),
    consent: true
  };

  try {
    const res = await fetch(`${API}/api/merchants`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (res.ok) {
      const data = await res.json();
      showMsg('submitMsg', 'success', `✓ Merchant profile created! ID: ${data.merchant_id || data.id || 'N/A'}`);
      showToast('✓ Merchant successfully onboarded!');
      btn.textContent = '✓ Created!';
    } else {
      const err = await res.json().catch(() => ({}));
      showMsg('submitMsg', 'error', `Error: ${err.detail || res.statusText}`);
      btn.disabled = false; btn.textContent = 'Create Trust Profile →';
    }
  } catch (e) {
    showMsg('submitMsg', 'error', 'Could not reach API. Is the backend running?');
    btn.disabled = false; btn.textContent = 'Create Trust Profile →';
  }
}

// ── LOAD MERCHANTS LIST ──────────────────────────
async function loadMerchants() {
  const grid = document.getElementById('merchantGrid');
  grid.innerHTML = '<div class="empty-state">Loading…</div>';
  try {
    const res = await fetch(`${API}/api/merchants`);
    if (!res.ok) throw new Error();
    const data = await res.json();
    allMerchants = Array.isArray(data) ? data : (data.merchants || data.data || []);

    const statEl = document.querySelector('#stat-merchants .stat-num');
    if (statEl) statEl.textContent = allMerchants.length;

    renderMerchants(allMerchants);
  } catch {
    grid.innerHTML = '<div class="empty-state">Could not load merchants. Is the backend running?</div>';
  }
}

function renderMerchants(list) {
  const grid = document.getElementById('merchantGrid');
  if (!list.length) { grid.innerHTML = '<div class="empty-state">No merchants yet. Onboard your first one!</div>'; return; }

  grid.innerHTML = list.map(m => {
    const score = m.trust_score?.value ?? m.trust_score ?? m.score ?? '—';
    const confidence = m.trust_score?.confidence_label || m.confidence_level || '';
    
    const tags = (m.trust_tags || m.tags || []).map(t =>
      `<span class="tag ${tagColor(t)}">${t}</span>`).join('');
    
    const scoreColor = typeof score === 'number'
      ? (score >= 70 ? 'var(--green)' : score >= 50 ? 'var(--yellow)' : 'var(--red)')
      : 'var(--ink-dim)';

    return `
      <div class="merchant-card" onclick="openMerchant('${m.id || m.merchant_id}')">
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
      </div>
    `;
  }).join('');
}

function filterMerchants() {
  const q = document.getElementById('searchInput').value.toLowerCase();
  renderMerchants(allMerchants.filter(m =>
    (m.name || '').toLowerCase().includes(q) ||
    (m.business_name || '').toLowerCase().includes(q)
  ));
}

function tagColor(t) {
  t = t.toLowerCase();
  if (t.includes('verified') || t.includes('stable') || t.includes('consistent')) return 'green';
  if (t.includes('seasonal') || t.includes('moderate') || t.includes('partial')) return 'yellow';
  if (t.includes('risk') || t.includes('flag') || t.includes('suspicious')) return 'red';
  return 'orange';
}

function openMerchant(id) {
  document.getElementById('evalMerchantId').value = id;
  goTo('evaluate');
  runEvaluation();
}

// ── LOAD MERCHANT SELECT DROPDOWN ────────────────
async function loadMerchantSelect() {
  const sel = document.getElementById('evalMerchantSelect');
  try {
    const res = await fetch(`${API}/api/merchants`);
    if (!res.ok) return;
    const data = await res.json();
    const list = Array.isArray(data) ? data : (data.merchants || []);
    sel.innerHTML = '<option value="">— select —</option>' +
      list.map(m => `<option value="${m.id||m.merchant_id}">${m.name} · ${m.business_name||''}</option>`).join('');
  } catch {}
}

// ── TRUST EVALUATION ENGINE ──────────────────────
async function runEvaluation() {
  const mid = document.getElementById('evalMerchantId').value.trim();
  const loan = document.getElementById('evalLoanAmount').value;
  if (!mid) { showToast('Please enter a Merchant ID'); return; }

  const result = document.getElementById('evalResult');
  result.innerHTML = '<div class="eval-placeholder"><span class="placeholder-icon">◈</span><p>Calculating trust score…</p></div>';

  try {
    const res = await fetch(`${API}/api/trust/evaluate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ merchant_id: mid, loan_amount: parseInt(loan) || 0 })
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
  // Normalize response structure (handles nested or flat objects)
  const score = d.trust_score?.value ?? d.trust_score ?? 0;
  const conf  = d.trust_score?.confidence_label || d.confidence_level || 'Unknown';
  const name  = d.merchant_name || d.name || "Merchant";
  const breakdown = d.component_scores || d.score_breakdown || {};
  const tags  = d.trust_tags || d.tags || [];
  const risks = d.risk_indicators || d.risks || [];
  const review = d.manual_review_recommended ?? (d.review_recommendation?.includes('Manual'));

  const scoreColor = score >= 70 ? 'var(--green)' : score >= 50 ? 'var(--yellow)' : 'var(--red)';

  const breakdownRows = Object.entries(breakdown).map(([k, v]) => {
    const label = k.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    const pct = typeof v === 'number' ? Math.min(100, Math.round(v)) : 0;
    return `
      <div class="breakdown-item">
        <div class="breakdown-label">${label}</div>
        <div class="breakdown-bar"><div class="breakdown-bar-fill" style="width:${pct}%"></div></div>
        <div class="breakdown-value">${pct}</div>
      </div>
    `;
  }).join('');

  const riskRows = risks.map(r => `
    <div class="risk-item">
      <span class="risk-icon">⚠</span>
      <span>${r}</span>
    </div>
  `).join('');

  const tagHTML = tags.map(t => `<span class="tag ${tagColor(t)}">${t}</span>`).join('');

  container.innerHTML = `
    <div class="score-display">
      <div class="score-big" style="color:${scoreColor}">${score}</div>
      <div class="score-meta">
        <div class="score-label">Trust Score</div>
        <div class="score-merchant">${name}</div>
        <div class="score-confidence">Confidence: <strong>${conf}</strong></div>
        <div class="score-tags">${tagHTML}</div>
      </div>
    </div>
    ${breakdownRows ? `<div class="breakdown-title">Score Breakdown</div>${breakdownRows}` : ''}
    ${riskRows ? `<div class="risk-section"><div class="breakdown-title">Risk Indicators</div>${riskRows}</div>` : ''}
    ${review ? `<div style="margin-top:1.5rem;padding:0.75rem 1rem;background:rgba(227,176,75,0.1);border:1px solid rgba(227,176,75,0.3);border-radius:8px;font-size:0.82rem;color:var(--yellow)">⚠ <strong>Manual Review Recommended</strong></div>` : ''}
    <div style="margin-top:1.5rem;padding:0.75rem;background:var(--surface);border-radius:8px;font-size:0.75rem;color:var(--ink-faint)">
      Saarthi is a trust engine for community recognition.
    </div>
  `;

  setTimeout(() => {
    container.querySelectorAll('.breakdown-bar-fill').forEach(el => {
      const w = el.style.width; el.style.width = '0'; 
      setTimeout(() => el.style.width = w, 50);
    });
  }, 50);
}

// ── VOICE INTERVIEW (Corrected) ───────────────────
async function startVoiceInterview() {
  const mid  = document.getElementById('voiceMerchantId').value.trim();
  const lang = document.getElementById('voiceLang').value;
  if (!mid) { showToast('Please enter a Merchant ID'); return; }

  const result = document.getElementById('voiceResult');
  result.innerHTML = '<div class="eval-placeholder"><span>🎙️</span><p>Loading Nepali Questions...</p></div>';

  try {
    // FIX: Pull questions from the GET endpoint
    const res = await fetch(`${API}/api/voice/questions`, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' }
    });
    if (!res.ok) throw new Error(await res.text());
    const d = await res.json();
    renderVoiceResult(d, result);
  } catch (e) {
    result.innerHTML = `<div class="eval-placeholder" style="color:var(--red)">
      <span>⚠</span><p>Failed to start. ${e.message || 'Check connection'}</p>
    </div>`;
  }
}

function renderVoiceResult(d, container) {
  const questions = d.questions || [];
  if (!questions.length) {
    container.innerHTML = '<div class="eval-placeholder"><p>No questions found.</p></div>';
    return;
  }
  
  container.innerHTML = `
    <div style="margin-bottom:1rem;font-size:0.85rem;color:var(--accent);font-weight:600">
      🎙 Nepali Voice Assessment (${d.language || 'Nepali'})
    </div>
    ${questions.map((q, i) => `
      <div class="question-block">
        <div class="q-label">Question ${i + 1}</div>
        <div class="q-text">${q.question || q}</div>
      </div>
    `).join('')}

    <!-- VOICE INTERFACE -->
    <div class="voice-ui-box" style="margin-top:2rem; text-align:center; padding:1.5rem; background:rgba(232,124,62,0.05); border-radius:12px; border:1px dashed var(--accent)">
        <p id="micStatus" style="font-size:0.85rem; color:var(--ink-dim); margin-bottom:1rem;">Tap the mic and speak your answer</p>
        
        <button id="micBtn" class="btn-mic" onclick="toggleMic()" style="width:80px; height:80px; border-radius:50%; border:none; background:var(--accent); color:white; font-size:2rem; cursor:pointer; transition:all 0.3s;">
            🎤
        </button>
        
        <div id="transcriptPreview" style="margin-top:1rem; font-style:italic; font-size:0.8rem; color:var(--accent);"></div>
    </div>
    
    <div id="voiceAudioContainer" style="margin-top:1rem"></div>
  `;
}

// ── VOICE DEMO (Submit Answer) ───────────────────
async function submitVoiceDemo() {
    const txt = document.getElementById('voiceDemoInput').value;
    const aud = document.getElementById('voiceAudioContainer');
    aud.innerHTML = '<p style="font-size:0.8rem">AI thinking...</p>';
    
    try {
        const res = await fetch(`${API}/api/voice/interview`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answer: txt })
        });
        const d = await res.json();
        aud.innerHTML = `
            <p style="font-size:0.85rem;color:var(--green);margin-bottom:0.5rem">AI: ${d.assistant_text}</p>
            ${d.voice_url ? `<audio controls src="${API}${d.voice_url}" autoplay style="width:100%"></audio>` : ''}
        `;
    } catch (e) {
        aud.innerHTML = '<p style="color:var(--red)">Failed to reach AI.</p>';
    }
}

// ── UTILITIES ────────────────────────────────────
function showMsg(id, type, msg) {
  const el = document.getElementById(id);
  el.className = `submit-msg ${type}`;
  el.textContent = msg;
  el.classList.remove('hidden');
}

let toastTimer;
function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 3500);
}

// ── INIT ──────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  checkHealth();
  setInterval(checkHealth, 15000);
  setTimeout(() => {
    const ring = document.getElementById('sampleRing');
    if (ring) ring.style.strokeDashoffset = 75;
  }, 600);
});

let recognition;
let isListening = false;

function toggleMic() {
    const micBtn = document.getElementById('micBtn');
    const micStatus = document.getElementById('micStatus');
    const transcriptPreview = document.getElementById('transcriptPreview');
    const lang = document.getElementById('voiceLang').value; // 'nepali' or 'english'

    // Initialize Speech Recognition if not already done
    if (!recognition) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            micStatus.textContent = "❌ Speech recognition not supported in your browser. Use Chrome or Edge.";
            return;
        }
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = true;
        recognition.maxAlternatives = 1;

        recognition.onstart = () => {
            console.log("Speech recognition started");
            micStatus.textContent = "🎤 Listening...";
        };

        recognition.onresult = (event) => {
            let transcript = '';
            for (let i = event.resultIndex; i < event.results.length; i++) {
                transcript += event.results[i][0].transcript;
            }
            
            if (event.isFinal) {
                console.log("Final transcript:", transcript);
                transcriptPreview.textContent = `You said: "${transcript}"`;
                submitVoiceResponse(transcript); // Send to AI
            } else {
                // Interim result
                transcriptPreview.textContent = `Listening: "${transcript}"`;
            }
        };

        recognition.onend = () => {
            console.log("Speech recognition ended");
            isListening = false;
            micBtn.style.background = "var(--accent)";
            micBtn.innerHTML = "🎤";
        };

        recognition.onerror = (event) => {
            console.error("Speech recognition error:", event.error);
            let errorMsg = "⚠ Error";
            
            if (event.error === 'network') {
                errorMsg = "⚠ Network error. Check your internet connection.";
            } else if (event.error === 'no-speech') {
                errorMsg = "⚠ No speech detected. Try again.";
            } else if (event.error === 'audio-capture') {
                errorMsg = "⚠ Microphone not available. Check permissions.";
            } else if (event.error === 'not-allowed') {
                errorMsg = "⚠ Microphone access denied. Allow in browser settings.";
            } else {
                errorMsg = `⚠ Error: ${event.error}`;
            }
            
            micStatus.textContent = errorMsg;
            isListening = false;
            micBtn.style.background = "var(--accent)";
            micBtn.innerHTML = "🎤";
        };
    }

    if (isListening) {
        recognition.stop();
        micBtn.style.background = "var(--accent)";
        micBtn.innerHTML = "🎤";
        micStatus.textContent = "Processing answer...";
    } else {
        // Set language based on dropdown
        recognition.lang = (lang === 'nepali') ? 'ne-NP' : 'en-US';
        
        try {
            recognition.start();
            isListening = true;
            micBtn.style.background = "var(--red)";
            micBtn.innerHTML = "⏹";
        } catch (e) {
            // Already listening or other issue
            console.log("Recognition already active:", e);
        }
    }
}

async function submitVoiceResponse(text) {
    const aud = document.getElementById('voiceAudioContainer');
    const micStatus = document.getElementById('micStatus');
    
    micStatus.textContent = "⏳ Waiting for AI response...";
    aud.innerHTML = '<p style="font-size:0.8rem;color:var(--accent)">AI is thinking...</p>';
    
    try {
        const res = await fetch(`${API}/api/voice/interview`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answer: text })
        });
        
        if (!res.ok) {
            throw new Error(`API error: ${res.status}`);
        }
        
        const d = await res.json();
        console.log("Voice Response:", d);
        
        micStatus.innerHTML = `<span style="color:var(--green)">✓ AI Responded!</span>`;
        
        let audioHtml = '';
        if (d.voice_url) {
            audioHtml = `<audio controls autoplay style="width:100%; margin-top:0.75rem;">
                <source src="${API}${d.voice_url}" type="audio/mpeg">
                Your browser does not support audio.
            </audio>`;
        } else {
            console.warn("No voice_url returned from server");
        }
        
        aud.innerHTML = `
            <div style="padding:1rem; background:rgba(76,175,80,0.05); border-radius:8px; margin-top:1rem;">
                <p style="font-size:0.85rem;color:var(--ink);margin:0;"><strong>Saarthi:</strong></p>
                <p style="font-size:0.9rem;color:var(--ink);margin:0.5rem 0 0 0;">${d.assistant_text}</p>
                ${audioHtml}
            </div>
        `;
    } catch (e) {
        console.error("Voice submission error:", e);
        micStatus.textContent = "⚠ Error: " + e.message;
        aud.innerHTML = `<p style="color:var(--red);font-size:0.8rem">Failed to get AI response. Make sure backend is running on port 8000.</p>`;
    }

    async function submitVouch() {
  const mid = document.getElementById('v-merchant-id').value;
  const payload = {
    merchant_id: mid,
    reviewer_name: document.getElementById('v-name').value,
    reviewer_type: document.getElementById('v-type').value,
    rating: parseInt(document.getElementById('v-rating').value),
    comment: document.getElementById('v-comment').value,
    years_known: parseFloat(document.getElementById('v-years').value) || 1
  };

  try {
    const res = await fetch(`${API}/api/merchants/${mid}/review`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (res.ok) {
      showToast('✓ Vouch submitted! Merchant score will update.');
      document.getElementById('v-comment').value = '';
    }
  } catch (e) {
    showToast('Failed to submit vouch.');
  }
}
}