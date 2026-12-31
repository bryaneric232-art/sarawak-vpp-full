<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SarawakGrid AI - Virtual Power Plant (VPP) Agent</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body { background-color: #0b1120; color: #e2e8f0; font-family: system-ui, -apple-system, sans-serif; }
    .glass { background: rgba(15, 23, 42, 0.8); backdrop-filter: blur(10px); border: 1px solid rgba(56, 189, 248, 0.15); }
    .pulse-dot { animation: pulse 2s infinite; }
    @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }
  </style>
</head>
<body class="min-h-screen p-4 md:p-6">
  <div class="max-w-7xl mx-auto space-y-6">
    <!-- Header -->
    <header class="glass rounded-2xl p-4 md:p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <div class="flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-emerald-400 pulse-dot"></span>
          <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Live Simulation • No API Key Required</span>
        </div>
        <h1 class="text-2xl md:text-3xl font-bold text-white mt-1">SarawakGrid AI <span class="text-sky-400">VPP Agent</span></h1>
        <p class="text-sm text-slate-400">Autonomous Virtual Power Plant Controller for Sarawak's Clean Energy Network (TEGAS Prototype)</p>
      </div>
      <div class="flex flex-wrap items-center gap-3">
        <button id="autopilotBtn" onclick="toggleAutopilot()" class="px-4 py-2 rounded-xl text-sm font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 hover:bg-emerald-500/30 transition">
          Auto-Pilot: ON
        </button>
        <button onclick="triggerScenario('peak')" class="px-3 py-2 rounded-xl text-xs font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/40 hover:bg-amber-500/30 transition">
          Simulate Evening Peak
        </button>
        <button onclick="triggerScenario('rain')" class="px-3 py-2 rounded-xl text-xs font-semibold bg-sky-500/20 text-sky-300 border border-sky-500/40 hover:bg-sky-500/30 transition">
          Heavy Rain (Low Solar)
        </button>
        <button onclick="triggerScenario('normal')" class="px-3 py-2 rounded-xl text-xs font-semibold bg-slate-700 text-slate-200 hover:bg-slate-600 transition">
          Reset Normal
        </button>
      </div>
    </header>

    <!-- KPI Cards -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="glass rounded-2xl p-4">
        <p class="text-xs text-slate-400 uppercase">Total Generation</p>
        <p class="text-2xl font-bold text-sky-400 mt-1"><span id="kpiGen">0</span> MW</p>
      </div>
      <div class="glass rounded-2xl p-4">
        <p class="text-xs text-slate-400 uppercase">Grid Demand</p>
        <p class="text-2xl font-bold text-amber-400 mt-1"><span id="kpiDemand">0</span> MW</p>
      </div>
      <div class="glass rounded-2xl p-4">
        <p class="text-xs text-slate-400 uppercase">Grid Frequency</p>
        <p class="text-2xl font-bold text-emerald-400 mt-1"><span id="kpiFreq">50.00</span> Hz</p>
      </div>
      <div class="glass rounded-2xl p-4">
        <p class="text-xs text-slate-400 uppercase">BESS Storage</p>
        <p class="text-2xl font-bold text-purple-400 mt-1"><span id="kpiBess">78</span>%</p>
      </div>
    </div>

    <!-- Main Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Left: Nodes & Chart -->
      <div class="lg:col-span-2 space-y-6">
        <div class="glass rounded-2xl p-4 md:p-5">
          <h2 class="text-base font-semibold text-white mb-3">24-Hour Generation vs. Demand (MW)</h2>
          <canvas id="gridChart" height="120"></canvas>
        </div>

        <div class="glass rounded-2xl p-4 md:p-5">
          <h2 class="text-base font-semibold text-white mb-3">Sarawak Virtual Power Plant Nodes</h2>
          <div class="overflow-x-auto">
            <table class="w-full text-sm text-left">
              <thead class="text-xs uppercase text-slate-400 border-b border-slate-700/80">
                <tr>
                  <th class="py-2 pr-3">Node</th>
                  <th class="py-2 pr-3">Region</th>
                  <th class="py-2 pr-3">Type</th>
                  <th class="py-2 pr-3 text-right">Output</th>
                  <th class="py-2 text-right">Status</th>
                </tr>
              </thead>
              <tbody id="nodesTable" class="divide-y divide-slate-800"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Right: AI Agent Console -->
      <div class="glass rounded-2xl p-4 md:p-5 flex flex-col h-[520px]">
        <div class="flex items-center justify-between mb-3 pb-2 border-b border-slate-700/80">
          <div>
            <h2 class="text-base font-semibold text-white">AI Grid Agent Console</h2>
            <p class="text-xs text-slate-400">Local rule-based controller (No API key)</p>
          </div>
          <span class="text-xs px-2 py-1 rounded-full bg-sky-500/20 text-sky-300">Ready</span>
        </div>

        <div id="chatLog" class="flex-1 overflow-y-auto space-y-3 pr-1 text-sm mb-3"></div>

        <form onsubmit="handleChat(event)" class="flex gap-2">
          <input id="chatInput" type="text" placeholder="Ask: status, peak, rain, optimize..." class="flex-1 bg-slate-900/90 border border-slate-700 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-sky-400" />
          <button type="submit" class="px-4 py-2 rounded-xl bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-sm transition">Send</button>
        </form>
      </div>
    </div>
  </div>

  <script>
    const nodes = [
      { id: 'bakun', name: 'Bakun HEP', region: 'Belaga', type: 'Hydro', cap: 2400, out: 1650, status: 'Online' },
      { id: 'murum', name: 'Murum HEP', region: 'Kapit', type: 'Hydro', cap: 944, out: 620, status: 'Online' },
      { id: 'batang', name: 'Batang Ai HEP', region: 'Lubok Antu', type: 'Hydro', cap: 108, out: 75, status: 'Online' },
      { id: 'samalaju', name: 'Samalaju Solar', region: 'Bintulu', type: 'Solar', cap: 250, out: 140, status: 'Online' },
      { id: 'kuching', name: 'Kuching BESS', region: 'Kuching', type: 'Battery', cap: 300, out: 45, status: 'Standby' },
      { id: 'sibu', name: 'Sibu Smart Microgrid', region: 'Sibu', type: 'Distributed', cap: 180, out: 95, status: 'Online' },
      { id: 'miri', name: 'Miri Hydrogen/Solar', region: 'Miri', type: 'Hybrid', cap: 200, out: 110, status: 'Online' }
    ];

    let autopilot = true;
    let scenario = 'normal';
    let demand = 2680;
    let bessPct = 78;

    const ctx = document.getElementById('gridChart').getContext('2d');
    const labels = Array.from({ length: 12 }, (_, i) => `${i * 2}:00`);
    const chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          { label: 'Generation (MW)', data: [2400, 2350, 2300, 2500, 2700, 2820, 2790, 2750, 2890, 2950, 2735, 2735], borderColor: '#38bdf8', backgroundColor: 'rgba(56,189,248,0.1)', fill: true, tension: 0.35 },
          { label: 'Demand (MW)', data: [2320, 2280, 2250, 2480, 2650, 2780, 2740, 2700, 2840, 2910, 2680, 2680], borderColor: '#fbbf24', tension: 0.35 }
        ]
      },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#cbd5e1' } } },
        scales: {
          x: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(148,163,184,0.1)' } },
          y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(148,163,184,0.1)' } }
        }
      }
    });

    function addLog(sender, text) {
      const log = document.getElementById('chatLog');
      const div = document.createElement('div');
      const isAI = sender === 'AI';
      div.className = `p-3 rounded-xl ${isAI ? 'bg-slate-800/90 border border-sky-500/20 text-slate-200' : 'bg-sky-500/20 border border-sky-500/30 text-sky-100 ml-6'}`;
      div.innerHTML = `<div class="text-[11px] font-semibold ${isAI ? 'text-sky-400' : 'text-sky-300'} mb-1">${isAI ? 'SarawakGrid AI' : 'You'}</div><div>${text}</div>`;
      log.appendChild(div);
      log.scrollTop = log.scrollHeight;
    }

    function render() {
      const totalGen = nodes.reduce((sum, n) => sum + n.out, 0);
      const balance = totalGen - demand;
      const freq = (50 + balance / 4000).toFixed(2);

      document.getElementById('kpiGen').textContent = totalGen.toLocaleString();
      document.getElementById('kpiDemand').textContent = demand.toLocaleString();
      document.getElementById('kpiFreq').textContent = freq;
      document.getElementById('kpiBess').textContent = bessPct.toFixed(0);

      const tbody = document.getElementById('nodesTable');
      tbody.innerHTML = nodes.map(n => `
        <tr>
          <td class="py-2.5 pr-3 font-medium text-white">${n.name}</td>
          <td class="py-2.5 pr-3 text-slate-400">${n.region}</td>
          <td class="py-2.5 pr-3 text-slate-300">${n.type}</td>
          <td class="py-2.5 pr-3 text-right font-mono text-sky-300">${n.out} / ${n.cap} MW</td>
          <td class="py-2.5 text-right">
            <span class="px-2 py-0.5 rounded-full text-xs ${n.status === 'Online' ? 'bg-emerald-500/20 text-emerald-300' : n.status === 'Discharging' ? 'bg-purple-500/20 text-purple-300' : 'bg-amber-500/20 text-amber-300'}">${n.status}</span>
          </td>
        </tr>
      `).join('');

      chart.data.datasets[0].data.push(totalGen);
      chart.data.datasets[0].data.shift();
      chart.data.datasets[1].data.push(demand);
      chart.data.datasets[1].data.shift();
      chart.update('none');
    }

    function stepSimulation() {
      if (scenario === 'peak') {
        demand = 3150 + Math.floor(Math.random() * 80);
      } else if (scenario === 'rain') {
        demand = 2720 + Math.floor(Math.random() * 50);
        nodes.find(n => n.id === 'samalaju').out = 25;
        nodes.find(n => n.id === 'samalaju').status = 'Low Solar';
      } else {
        demand = 2650 + Math.floor(Math.random() * 60);
        nodes.find(n => n.id === 'samalaju').out = 135 + Math.floor(Math.random() * 15);
        nodes.find(n => n.id === 'samalaju').status = 'Online';
      }

      const totalGen = nodes.reduce((sum, n) => sum + n.out, 0);
      if (autopilot) {
        const bakun = nodes.find(n => n.id === 'bakun');
        const bess = nodes.find(n => n.id === 'kuching');
        if (totalGen < demand - 40) {
          bakun.out = Math.min(bakun.cap, bakun.out + 120);
          bess.out = Math.min(bess.cap, bess.out + 80);
          bess.status = 'Discharging';
          bessPct = Math.max(15, bessPct - 1.2);
        } else if (totalGen > demand + 80) {
          bakun.out = Math.max(1000, bakun.out - 60);
          bess.out = Math.max(0, bess.out - 50);
          bess.status = 'Charging';
          bessPct = Math.min(100, bessPct + 0.8);
        } else {
          bess.status = 'Online';
        }
      }
      render();
    }

    function toggleAutopilot() {
      autopilot = !autopilot;
      const btn = document.getElementById('autopilotBtn');
      btn.textContent = `Auto-Pilot: ${autopilot ? 'ON' : 'OFF'}`;
      addLog('AI', autopilot ? 'Auto-Pilot enabled. Actively balancing Sarawak hydro, solar, and BESS nodes.' : 'Auto-Pilot paused. Manual control active.');
    }

    function triggerScenario(type) {
      scenario = type;
      if (type === 'peak') {
        addLog('AI', 'Evening peak triggered! Demand surging in Kuching, Sibu, and Miri. Ramping up Bakun HEP and Kuching BESS.');
      } else if (type === 'rain') {
        addLog('AI', 'Heavy rain detected over Bintulu. Samalaju Solar output dropped—compensating with hydro reserves.');
      } else {
        addLog('AI', 'Grid returned to normal Sarawak operating conditions.');
      }
      stepSimulation();
    }

    function handleChat(e) {
      e.preventDefault();
      const input = document.getElementById('chatInput');
      const msg = input.value.trim();
      if (!msg) return;
      input.value = '';
      addLog('User', msg);

      const q = msg.toLowerCase();
      if (q.includes('status') || q.includes('report')) {
        const totalGen = nodes.reduce((s, n) => s + n.out, 0);
        addLog('AI', `Grid Status: ${totalGen} MW generated vs ${demand} MW demand. BESS at ${bessPct.toFixed(0)}%. Auto-Pilot is ${autopilot ? 'ON' : 'OFF'}.`);
      } else if (q.includes('peak')) {
        triggerScenario('peak');
      } else if (q.includes('rain') || q.includes('solar')) {
        triggerScenario('rain');
      } else if (q.includes('normal') || q.includes('reset')) {
        triggerScenario('normal');
      } else if (q.includes('optimize') || q.includes('balance')) {
        autopilot = true;
        document.getElementById('autopilotBtn').textContent = 'Auto-Pilot: ON';
        stepSimulation();
        addLog('AI', 'Optimization complete: Hydro dispatch and BESS storage balanced to hold 50.00 Hz.');
      } else {
        addLog('AI', 'Try asking: <b>status</b>, <b>peak</b>, <b>rain</b>, <b>optimize</b>, or <b>reset</b>.');
      }
    }

    addLog('AI', 'Welcome! SarawakGrid AI is monitoring 7 Sarawak energy nodes. Try the scenario buttons above or type <b>status</b> below.');
    render();
    setInterval(stepSimulation, 2500);
  </script>
</body>
</html>
