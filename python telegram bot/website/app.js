const SUPABASE_URL = "https://bqnyypazpyopmkqzogff.supabase.co";
const SUPABASE_KEY = "sb_publishable_T972g_Iqg4KTHLPdfOrEbA_wXpPMHWh";

const headers = {
  apikey: SUPABASE_KEY,
  Authorization: `Bearer ${SUPABASE_KEY}`
};

// ---------- FETCH HELPERS ----------
async function fetchData(endpoint) {
  try {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/${endpoint}`, {
      headers
    });

    if (!res.ok) throw new Error("Fetch failed");

    return await res.json();
  } catch (err) {
    console.error("❌ API error:", err);
    return [];
  }
}

// ---------- LOADING STATE ----------
function showLoading(container, count = 3) {
  container.innerHTML = "";

  for (let i = 0; i < count; i++) {
    container.innerHTML += `
      <div class="card" style="opacity:0.5;">
        <h3>Loading...</h3>
        <p>Fetching data</p>
      </div>
    `;
  }
}

// ---------- PREDICTIONS ----------
async function loadPredictions() {
  const container = document.getElementById("predictions");
  if (!container) return;

  showLoading(container, 3);

  // 🔹 Fetch predictions
  const predictions = await fetchData(
    "predictions?select=fixture_id,confidence,predicted_winner&order=confidence.desc&limit=6"
  );

  // 🔹 Fetch fixtures
  const fixtures = await fetchData(
    "fixtures?select=fixture_id,home_team,away_team"
  );

  container.innerHTML = "";

  if (!predictions.length) {
    container.innerHTML = "<p>No predictions available</p>";
    return;
  }

  // 🔥 Merge manually
  const merged = predictions.map(p => {
    const match = fixtures.find(f => f.fixture_id === p.fixture_id);

    return {
      home: match?.home_team || "N/A",
      away: match?.away_team || "N/A",
      winner: p.predicted_winner || "N/A",
      confidence: p.confidence || 0
    };
  });

  // 🔥 Render
  merged.forEach((p, index) => {
    container.innerHTML += `
      <div class="card">
        <small>Match #${index + 1}</small>

        <h3>${p.home} vs ${p.away}</h3>

        <p><strong>🎯 ${p.winner}</strong></p>

        <p class="confidence">📊 ${p.confidence}%</p>

        <div style="background:#1a1a1a;border-radius:10px;height:6px;margin-top:10px;">
          <div style="
            width:${p.confidence}%;
            height:100%;
            background:#00ff9c;
            border-radius:10px;">
          </div>
        </div>

        <div class="locked" style="margin-top:15px;">
          <p>🔒 Reasons hidden</p>
          <p>🔒 Alt bets hidden</p>
        </div>
      </div>
    `;
  });
}

// ---------- PERFORMANCE ----------
async function loadStats() {
  const container = document.getElementById("stats");
  if (!container) return;

  const data = await fetchData("results?select=*");

  if (!data.length) {
    container.innerHTML = "<p>No stats yet</p>";
    return;
  }

  // 🔥 Use correct column ("correct" boolean)
  const wins = data.filter(r => r.correct === true).length;
  const total = data.length;
  const losses = total - wins;
  const rate = total ? Math.round((wins / total) * 100) : 0;

  container.innerHTML = `
    <div class="stat">
      <h2>${rate}%</h2>
      <p>Win Rate</p>
    </div>
    <div class="stat">
      <h2>${wins}</h2>
      <p>Wins</p>
    </div>
    <div class="stat">
      <h2>${losses}</h2>
      <p>Losses</p>
    </div>
  `;
}

// ---------- POSTS ----------
async function loadPosts() {
  const container = document.getElementById("posts");
  if (!container) return;

  const data = await fetchData("posts?select=*&order=date.desc");

  container.innerHTML = "";

  if (!data.length) {
    container.innerHTML = "<p>No updates yet</p>";
    return;
  }

  data.forEach(post => {
    container.innerHTML += `
      <div class="card">
        <small>${new Date(post.date).toLocaleDateString()}</small>
        <h3>${post.title}</h3>
        <p>${post.content}</p>
      </div>
    `;
  });
}

// ---------- INIT ----------
document.addEventListener("DOMContentLoaded", () => {
  loadPredictions();
  loadStats();
  loadPosts();
});