(() => {
  const state = {
    worlds: [],
    activeWorldId: "purloined-letter",
    activeWorldMeta: null,
    allowSupplements: true,
    depth: 5,
    vowOverrides: {},    // vowId -> bool
    lawOverrides: {},    // lawId -> bool
    beliefOverrides: {}, // "agent|factId" -> bool
    solveData: null,
    activePlotId: null,
    activeBeatIdx: 0,    // 0 = initialState, 1..N = beats[idx-1].stateAfter
    customMode: false,
    customWires: [],
    stepData: null,
    theoremsData: null,
    providersData: null,
    currentBlueprint: null,
    currentStory: null,
    paperMode: true,            // Default warm cream book paper for English-major Writer Studio!
    showMarginTags: false,      // Hidden by default in Writer Studio; turned on with Formal Lab!
    editMode: false,            // Inline paragraph editor toggle
    focalizer: "omniscient",    // "omniscient" | agentId
    labMode: false,             // Calm Writer Studio by default; 1 click to reveal Formal Lab!
    activeView: "studio",       // "studio" | "draft"
    draftGoalMode: "ending",    // "ending" | "continuation" | "twist"
    sectionMode: "continuous",  // continuous | auto | manual
    maxSections: 3,
    breakStyle: "ornament",     // ornament | roman | titled
    manualBreaks: [],           // sorted 1-based passage indices
    weaving: false,
    weaveCancelRequested: false,
    weavingIdx: -1,
    // Unified Global AI Brain (powers propositions, draft rescue, design interview & weaving!)
    ai: {
      provider: "ollama",          // "gemini" | "anthropic" | "openai" | "ollama"
      model: "",
      keys: { gemini: "", anthropic: "", openai: "" },
      modelsByProvider: { gemini: [], anthropic: [], openai: [], ollama: [] },
    },
  };

  const $ = (id) => document.getElementById(id);

  async function apiGet(url) {
    const res = await fetch(url);
    const data = await res.json();
    if (!res.ok || data.ok === false) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  async function apiPost(url, body) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (data && data.usage) updateUsageUI(data.usage);
    if (!res.ok || data.ok === false) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  function updateUsageUI(usage) {
    if (!usage) return;
    const spent = Number(usage.spentUsd || 0);
    const cap = Number(usage.budgetUsd || 2.0);
    const pill = $("spendBadgeText");
    if (pill) {
      const show = state.ai.provider !== "ollama" || spent > 0;
      pill.classList.toggle("hidden", !show);
      pill.classList.toggle("warn", spent >= cap * 0.75);
      pill.textContent = `$${spent.toFixed(2)} / $${cap.toFixed(2)}`;
    }
    const detail = $("aiUsageDetail");
    if (detail) {
      const totalTok = (usage.inputTokens || 0) + (usage.outputTokens || 0) + (usage.thinkingTokens || 0);
      detail.textContent = `Spent: $${spent.toFixed(4)} / $${cap.toFixed(2)} · ${usage.calls || 0} calls · ${totalTok.toLocaleString()} tok`;
    }
    if ($("aiBudgetSelect")) {
      const strCap = cap.toFixed(2);
      if ([...$("aiBudgetSelect").options].some((o) => o.value === strCap)) {
        $("aiBudgetSelect").value = strCap;
      }
    }
  }

  function buildMutations() {
    const muts = [];
    for (const [vid, active] of Object.entries(state.vowOverrides)) {
      muts.push(`vow|${vid}|${active}`);
    }
    for (const [lid, active] of Object.entries(state.lawOverrides)) {
      muts.push(`law|${lid}|${active}`);
    }
    for (const [key, val] of Object.entries(state.beliefOverrides)) {
      const [ag, fid] = key.split("|");
      muts.push(`belief|${ag}|${fid}|${val}`);
    }
    return muts;
  }

  function getActivePlot() {
    if (state.customMode && state.stepData) {
      return state.stepData.trace;
    }
    if (!state.solveData || !state.solveData.plots) return null;
    return state.solveData.plots.find((p) => p.id === state.activePlotId) || state.solveData.plots[0] || null;
  }

  function getTimelineStates(plot) {
    const init = state.customMode && state.stepData
      ? state.stepData.initialState
      : state.solveData?.initialState;
    if (!init) return [];
    const arr = [init];
    if (plot && plot.beats) {
      for (const b of plot.beats) arr.push(b.stateAfter);
    }
    return arr;
  }

  function getCurrentSnapshot() {
    const plot = getActivePlot();
    const states = getTimelineStates(plot);
    const idx = Math.max(0, Math.min(state.activeBeatIdx, states.length - 1));
    return states[idx] || state.activeWorldMeta?.initialState;
  }

  function badgeClass(tag) {
    if (tag.includes("LEAN")) return "pill-green";
    if (tag.includes("SUPPLEMENT")) return "pill-purple";
    if (tag.includes("APORIA") || tag.includes("PERIPETEIA") || tag.includes("RUPTURE")) return "pill-rose";
    if (tag.includes("INVERSION") || tag.includes("CHEKHOV") || tag.includes("SIGNIFIER")) return "pill-amber";
    return "pill-cyan";
  }

  function updateModePill() {
    const pill = $("modeBadge");
    const txt = $("modeBadgeText");
    if (state.allowSupplements) {
      pill.classList.remove("strict");
      txt.textContent = "Derrida Play Mode";
    } else {
      pill.classList.add("strict");
      txt.textContent = "Strict Lévi-Strauss Mode";
    }
  }

  /* ---------- RENDER WORLD SELECTOR & MUTATOR ---------- */

  function renderWorldList() {
    const wrap = $("worldList");
    wrap.innerHTML = "";
    if ($("worldCountPill")) {
      $("worldCountPill").textContent = `${state.worlds.length} Worlds`;
    }
    for (const w of state.worlds) {
      const btn = document.createElement("button");
      btn.className = `world-btn ${w.id === state.activeWorldId ? "active" : ""}`;
      btn.innerHTML = `
        <div class="world-btn-title">${w.custom ? "✦ " : ""}${w.name}</div>
        <div class="world-btn-sub">${w.subtitle}</div>
      `;
      btn.onclick = () => selectWorld(w.id);
      wrap.appendChild(btn);
    }
    $("worldPhilosophy").textContent = state.activeWorldMeta?.philosophicalFrame || "";
    renderSuggestedPropositions();
  }

  function renderSuggestedPropositions() {
    const box = $("suggestedPropsBox");
    if (!box) return;
    const props = state.activeWorldMeta?.suggestedPropositions || [];
    if (!props.length) {
      box.classList.add("hidden");
      box.innerHTML = "";
      return;
    }
    box.classList.remove("hidden");
    box.innerHTML = `
      <div class="group-label">Suggested Lean 4 Propositions <span class="hint">(synthesized from your prompt — toggle vows/beliefs on the left to reshape!)</span></div>
      <div class="prop-card-grid">
        ${props
          .map(
            (p) => `
          <div class="prop-card">
            <span class="pill pill-purple">${p.category || "Proposition"}</span>
            <div class="prop-hint">⊢ ${p.leanHint || ""}</div>
            <div class="muted">${p.explanation || ""}</div>
          </div>
        `
          )
          .join("")}
      </div>
    `;
  }

  function renderMutators() {
    const s0 = state.activeWorldMeta?.initialState;
    if (!s0) return;

    // Vows
    const vowWrap = $("vowMutatorList");
    vowWrap.innerHTML = "";
    for (const v of s0.inner.vows) {
      const active = v.id in state.vowOverrides ? state.vowOverrides[v.id] : v.active;
      const lbl = document.createElement("label");
      lbl.className = `vow-item ${active ? "" : "disabled"}`;
      lbl.innerHTML = `
        <input type="checkbox" ${active ? "checked" : ""} />
        <span><strong>${v.agent}:</strong> ${v.label}</span>
      `;
      lbl.querySelector("input").onchange = (e) => {
        state.vowOverrides[v.id] = e.target.checked;
        renderMutators();
      };
      vowWrap.appendChild(lbl);
    }

    // Laws
    const lawWrap = $("lawMutatorList");
    lawWrap.innerHTML = "";
    for (const l of s0.extra.laws) {
      const active = l.id in state.lawOverrides ? state.lawOverrides[l.id] : l.active;
      const lbl = document.createElement("label");
      lbl.className = `vow-item ${active ? "" : "disabled"}`;
      lbl.innerHTML = `
        <input type="checkbox" ${active ? "checked" : ""} />
        <span><strong>${l.name}</strong> <span class="muted">(enforcer: ${l.enforcer})</span></span>
      `;
      lbl.querySelector("input").onchange = (e) => {
        state.lawOverrides[l.id] = e.target.checked;
        renderMutators();
      };
      lawWrap.appendChild(lbl);
    }

    // Initial Beliefs
    const belWrap = $("beliefMutatorList");
    belWrap.innerHTML = "";
    for (const b of s0.inner.beliefs) {
      const key = `${b.agent}|${b.factId}`;
      const val = key in state.beliefOverrides ? state.beliefOverrides[key] : b.value;
      const mutated = key in state.beliefOverrides && state.beliefOverrides[key] !== b.value;
      const btn = document.createElement("button");
      btn.className = `belief-chip ${val ? "val-true" : "val-false"} ${mutated ? "mutated" : ""}`;
      btn.textContent = `${b.agent}:${b.factId.split("_")[0]}=${val ? "T" : "F"}`;
      btn.title = `${b.agent} believes ${b.factId} = ${val} (click to flip)`;
      btn.onclick = () => {
        state.beliefOverrides[key] = !val;
        renderMutators();
      };
      belWrap.appendChild(btn);
    }
  }

  /* ---------- RENDER PLOT TABS & TIMELINE ---------- */

  function renderPlotTabs() {
    const wrap = $("plotTabs");
    wrap.innerHTML = "";
    const plots = state.solveData?.plots || [];

    const warn = $("canonicalWarning");
    warn.innerHTML = "";
    if (state.solveData && !state.solveData.canonicalStillLegal) {
      warn.innerHTML = `<span class="pill pill-rose">Canonical Plot Broken by Your Mutation!</span>`;
    } else if (state.customMode) {
      warn.innerHTML = `<span class="pill pill-purple">Interactive Branch Active</span>`;
    }

    for (const p of plots) {
      const btn = document.createElement("button");
      const isActive = !state.customMode && p.id === state.activePlotId;
      btn.className = `plot-tab ${isActive ? "active" : ""}`;
      btn.innerHTML = `
        <div class="plot-tab-head">
          <span class="mono">${p.id === "canonical" ? "★ CANONICAL" : p.id.toUpperCase()}</span>
          <span class="mono">⚡ ${p.totalScore}</span>
        </div>
        <div class="plot-tab-title">${p.title}</div>
        <div class="plot-tab-arch">${p.archetype} · ${p.beats.length} beats</div>
      `;
      btn.onclick = () => {
        state.customMode = false;
        state.activePlotId = p.id;
        state.activeBeatIdx = p.beats.length;
        renderAll();
        loadLegalFromActiveBeat();
        autoLoadShowcaseOrReset();
      };
      wrap.appendChild(btn);
    }

    if (state.customMode && state.stepData) {
      const p = state.stepData.trace;
      const btn = document.createElement("button");
      btn.className = "plot-tab active";
      btn.innerHTML = `
        <div class="plot-tab-head">
          <span class="mono">✎ CUSTOM BRANCH</span>
          <span class="mono">⚡ ${p.totalScore}</span>
        </div>
        <div class="plot-tab-title">${p.title}</div>
        <div class="plot-tab-arch">${p.archetype} · ${p.beats.length} beats</div>
      `;
      wrap.appendChild(btn);
    }
  }

  function renderTimeline() {
    const plot = getActivePlot();
    const list = $("beatList");
    list.innerHTML = "";

    if (!plot) {
      $("activePlotTitle").textContent = "No legal plots found";
      return;
    }

    $("activePlotTitle").textContent = plot.title;
    $("activePlotBadges").innerHTML = (plot.badges || [])
      .map((b) => `<span class="pill ${badgeClass(b)}">${b}</span>`)
      .join("");
    if ($("btnVerifyCustomLean")) {
      $("btnVerifyCustomLean").classList.toggle("hidden", !state.activeWorldMeta?.custom);
    }

    const maxIdx = plot.beats.length;
    state.activeBeatIdx = Math.max(0, Math.min(state.activeBeatIdx, maxIdx));
    $("stepCounter").textContent = `t = ${state.activeBeatIdx} / ${maxIdx}`;
    $("forkStepLabel").textContent = `t=${state.activeBeatIdx}`;

    // Beat 0: Initial Matrix
    const zero = document.createElement("div");
    zero.className = `beat-item ${state.activeBeatIdx === 0 ? "active" : ""}`;
    zero.innerHTML = `
      <div class="beat-step">t = 0</div>
      <div>
        <div class="beat-desc">Initial Axiomatic Matrix (Premise Γ₀)</div>
        <div class="beat-wire">Env × Inner × Extra initialized</div>
      </div>
      <div class="beat-energy">Γ₀</div>
    `;
    zero.onclick = () => {
      state.activeBeatIdx = 0;
      renderTimeline();
      renderInspector();
      renderBookReader();
      loadLegalFromActiveBeat();
    };
    list.appendChild(zero);

    plot.beats.forEach((b, idx) => {
      const stepNum = idx + 1;
      const div = document.createElement("div");
      div.className = `beat-item plane-${b.plane} ${state.activeBeatIdx === stepNum ? "active" : ""}`;
      const tagsHtml = (b.tags || [])
        .map((t) => `<span class="pill ${badgeClass(t)}">${t}</span>`)
        .join("");
      div.innerHTML = `
        <div class="beat-step">t = ${stepNum}</div>
        <div>
          <div class="beat-desc">${b.description}</div>
          <div class="beat-wire">${b.plane.toUpperCase()} · ${b.action.wire}</div>
          ${tagsHtml ? `<div class="badge-row">${tagsHtml}</div>` : ""}
        </div>
        <div class="beat-energy">+${b.energy}</div>
      `;
      div.onclick = () => {
        state.activeBeatIdx = stepNum;
        renderTimeline();
        renderInspector();
        renderBookReader();
        loadLegalFromActiveBeat();
      };
      list.appendChild(div);
    });
  }

  async function loadLegalFromActiveBeat() {
    const plot = getActivePlot();
    if (!plot) return;
    const prefixWires = plot.beats.slice(0, state.activeBeatIdx).map((b) => b.action.wire);
    try {
      const res = await apiPost("/api/step", {
        worldId: state.activeWorldId,
        actions: prefixWires,
        allowSupplements: state.allowSupplements,
        mutations: buildMutations(),
      });
      renderSandboxLists(prefixWires, res.legalNext || [], res.blockedNext || []);
    } catch (err) {
      $("legalNextList").innerHTML = `<div class="muted">${err.message}</div>`;
    }
  }

  function renderSandboxLists(prefixWires, legalNext, blockedNext) {
    const legalWrap = $("legalNextList");
    legalWrap.innerHTML = "";
    const interestingLegal = legalNext.slice(0, 14);
    if (!interestingLegal.length) {
      legalWrap.innerHTML = `<div class="muted">No legal transitions remain (terminal deadlock).</div>`;
    }
    for (const act of interestingLegal) {
      const btn = document.createElement("button");
      btn.className = "pick-btn";
      btn.innerHTML = `
        <span class="pill ${act.plane === "supplement" ? "pill-purple" : act.plane === "extra" ? "pill-amber" : act.plane === "inner" ? "pill-cyan" : "pill-green"}">${act.plane.toUpperCase()}</span>
        ${act.description}
      `;
      btn.onclick = () => forkWithAction(prefixWires, act.wire);
      legalWrap.appendChild(btn);
    }

    const blockedWrap = $("blockedList");
    blockedWrap.innerHTML = "";
    if (!blockedNext.length) {
      blockedWrap.innerHTML = `<div class="muted">No vow/law violations attempted at this state.</div>`;
    }
    for (const bm of blockedNext) {
      const div = document.createElement("div");
      div.className = "blocked-item";
      div.innerHTML = `
        <div><strong>✕ ${bm.description}</strong></div>
        <div class="blocked-reason">${bm.reason}</div>
      `;
      blockedWrap.appendChild(div);
    }
  }

  async function forkWithAction(prefixWires, nextWire) {
    const newWires = [...prefixWires, nextWire];
    try {
      const res = await apiPost("/api/step", {
        worldId: state.activeWorldId,
        actions: newWires,
        allowSupplements: state.allowSupplements,
        mutations: buildMutations(),
      });
      state.customMode = true;
      state.customWires = newWires;
      state.stepData = res;
      state.activeBeatIdx = newWires.length;
      renderAll();
      renderSandboxLists(newWires, res.legalNext || [], res.blockedNext || []);
      autoLoadShowcaseOrReset();
    } catch (err) {
      alert("Lean Kernel Rejected Step: " + err.message);
    }
  }

  /* ---------- RENDER RIGHT INSPECTOR (3 PLANES + SPARKLINE) ---------- */

  function renderInspector() {
    const s = getCurrentSnapshot();
    const plot = getActivePlot();
    if (!s) return;

    $("inspectorStepBadge").textContent = `t = ${s.step}`;
    const m = s.metrics;

    $("kpiGrid").innerHTML = `
      <div class="kpi-box">
        <div class="kpi-val" style="color:var(--inner)">${m.dramaticIrony}</div>
        <div class="kpi-lbl">Irony</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-val" style="color:var(--extra)">${m.structuralTension}</div>
        <div class="kpi-lbl">Tension</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-val" style="color:var(--env)">${m.consumedChekhovPayoff}/${m.consumedChekhovPayoff + m.activeChekhovCharge}</div>
        <div class="kpi-lbl">Chekhov</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-val" style="color:var(--accent)">${m.satisfiedGoals}/${m.totalGoals}</div>
        <div class="kpi-lbl">Goals</div>
      </div>
    `;

    const banner = $("aporiaBanner");
    if (m.inAporia) {
      banner.classList.remove("hidden");
      banner.innerHTML = `⚠ FORMAL APORIA DETECTED — Deadlocked agents: <span class="mono">${m.aporiaAgents.join(", ")}</span>`;
    } else {
      banner.classList.add("hidden");
    }

    renderSparkline(plot);
    renderEnvPlane(s);
    renderInnerPlane(s);
    renderExtraPlane(s);
  }

  function renderSparkline(plot) {
    const svg = $("tensionSparkline");
    const states = getTimelineStates(plot);
    if (!states.length) {
      svg.innerHTML = "";
      return;
    }
    const W = 360, H = 92, pad = 16;
    const ironies = states.map((x) => x.metrics.dramaticIrony);
    const tensions = states.map((x) => x.metrics.structuralTension);
    const maxY = Math.max(10, ...ironies, ...tensions);
    const stepX = states.length > 1 ? (W - pad * 2) / (states.length - 1) : 0;

    const pt = (vals) =>
      vals
        .map((v, i) => {
          const x = pad + i * stepX;
          const y = H - pad - (v / maxY) * (H - pad * 2);
          return `${x.toFixed(1)},${y.toFixed(1)}`;
        })
        .join(" ");

    const curX = pad + Math.min(state.activeBeatIdx, states.length - 1) * stepX;
    svg.innerHTML = `
      <line x1="${curX}" y1="6" x2="${curX}" y2="${H - 6}" stroke="rgba(255,255,255,0.22)" stroke-dasharray="3 3" />
      <polyline fill="none" stroke="#f59e0b" stroke-width="2.2" points="${pt(tensions)}" />
      <polyline fill="none" stroke="#38bdf8" stroke-width="2.2" points="${pt(ironies)}" />
      ${states
        .map((_, i) => {
          const x = pad + i * stepX;
          const yi = H - pad - (ironies[i] / maxY) * (H - pad * 2);
          const yt = H - pad - (tensions[i] / maxY) * (H - pad * 2);
          const r = i === state.activeBeatIdx ? 4.2 : 2.4;
          return `
            <circle cx="${x}" cy="${yt}" r="${r}" fill="#f59e0b" />
            <circle cx="${x}" cy="${yi}" r="${r}" fill="#38bdf8" />
          `;
        })
        .join("")}
    `;
  }

  function renderEnvPlane(s) {
    const locs = $("envLocations");
    locs.innerHTML = "";
    const agentById = Object.fromEntries(s.agents.map((a) => [a.id, a]));

    for (const loc of s.env.locations) {
      const agentsHere = s.env.agentLocs
        .filter((p) => p.loc === loc.id)
        .map((p) => agentById[p.agent]?.name || p.agent);
      const itemsAtLoc = s.env.items.filter(
        (it) =>
          (it.holder.kind === "atLoc" && it.holder.id === loc.id) ||
          (it.holder.kind === "heldBy" &&
            s.env.agentLocs.some((p) => p.agent === it.holder.id && p.loc === loc.id))
      );

      const box = document.createElement("div");
      box.className = "loc-box";
      box.innerHTML = `
        <div class="loc-title">${loc.name}</div>
        ${agentsHere.length ? agentsHere.map((n) => `<div class="loc-agent">${n}</div>`).join("") : `<div class="muted" style="font-size:11px">Empty</div>`}
        ${itemsAtLoc
          .map((it) => {
            const owner = it.holder.kind === "heldBy" ? `(${it.holder.id})` : "(unclaimed)";
            return `<div class="loc-item">◆ ${it.name} ${owner} [w:${it.chekhovWeight}]</div>`;
          })
          .join("")}
      `;
      locs.appendChild(box);
    }

    const consumed = s.env.items.filter((it) => it.holder.kind === "consumed");
    if (consumed.length) {
      const cNote = document.createElement("div");
      cNote.className = "loc-item consumed";
      cNote.style.gridColumn = "1 / -1";
      cNote.textContent =
        "Consumed Linear Resources: " +
        consumed.map((i) => `${i.name} (by ${i.holder.id})`).join(" · ");
      locs.appendChild(cNote);
    }

    $("envFacts").innerHTML = s.env.facts
      .map(
        (f) =>
          `<span class="pill ${f.value ? "pill-green" : "pill-dim"}">${f.id} = ${f.value ? "TRUE" : "FALSE"}</span>`
      )
      .join("");
  }

  function renderInnerPlane(s) {
    const facts = s.factDefs;
    const belMap = {};
    for (const b of s.inner.beliefs) {
      belMap[`${b.agent}|${b.factId}`] = b;
    }

    let html = `<table class="matrix"><thead><tr><th>Agent</th>`;
    for (const f of facts) {
      html += `<th title="${f.label}">${f.id.split("_").slice(0, 2).join("_")}</th>`;
    }
    html += `</tr></thead><tbody>`;
    for (const ag of s.agents) {
      html += `<tr><th>${ag.name.split(" ").pop()}</th>`;
      for (const f of facts) {
        const b = belMap[`${ag.id}|${f.id}`];
        if (!b) {
          html += `<td class="muted">·</td>`;
        } else {
          const cls = b.ironic ? "cell-ironic" : b.value ? "cell-true" : "cell-false";
          html += `<td class="${cls}" title="${b.ironic ? "DRAMATIC IRONY: belief ≠ reality" : "Aligned with reality"}">${b.value ? "T" : "F"}${b.ironic ? "!" : ""}</td>`;
        }
      }
      html += `</tr>`;
    }
    html += `</tbody></table>`;
    $("innerBeliefMatrix").innerHTML = html;

    const metaWrap = $("innerMetaList");
    metaWrap.innerHTML = "";
    for (const mb of s.inner.metaBeliefs) {
      const row = document.createElement("div");
      row.className = `meta-row ${mb.ironic ? "ironic" : ""}`;
      row.innerHTML = `
        <span><strong>${mb.holder}</strong> thinks <strong>${mb.subject}</strong> believes <span class="mono">${mb.factId}</span> = <strong>${mb.value ? "T" : "F"}</strong></span>
        ${mb.ironic ? `<span class="pill pill-rose">BLINDSPOT</span>` : `<span class="pill pill-dim">ACCURATE</span>`}
      `;
      metaWrap.appendChild(row);
    }
  }

  function renderExtraPlane(s) {
    const relMap = {};
    for (const r of s.extra.relations) relMap[`${r.src}|${r.dst}`] = r;

    let html = `<table class="matrix"><thead><tr><th>Src→Dst</th>`;
    for (const ag of s.agents) html += `<th>${ag.id.slice(0, 5)}</th>`;
    html += `</tr></thead><tbody>`;
    for (const src of s.agents) {
      html += `<tr><th>${src.id.slice(0, 5)}</th>`;
      for (const dst of s.agents) {
        if (src.id === dst.id) {
          html += `<td class="muted">—</td>`;
        } else {
          const r = relMap[`${src.id}|${dst.id}`];
          if (!r) {
            html += `<td class="muted">0</td>`;
          } else {
            const bg =
              r.trust >= 2
                ? "rgba(52,211,153,0.18)"
                : r.trust <= -2
                ? "rgba(251,113,133,0.22)"
                : "rgba(245,158,11,0.10)";
            html += `<td style="background:${bg}" title="Trust:${r.trust} Suspicion:${r.suspicion} Desire:${r.desire} Debt:${r.debt}">T:${r.trust > 0 ? "+" + r.trust : r.trust} S:${r.suspicion}</td>`;
          }
        }
      }
      html += `</tr>`;
    }
    html += `</tbody></table>`;
    $("extraRelationMatrix").innerHTML = html;

    // Oppositions
    const oppWrap = $("extraOppositions");
    oppWrap.innerHTML = "";
    for (const op of s.extra.oppositions) {
      const pct = Math.max(8, Math.min(100, (op.tension / 18) * 100));
      const div = document.createElement("div");
      div.className = "opp-row";
      div.innerHTML = `
        <div class="opp-poles">
          <span>${op.poleA} ⟷ ${op.poleB}</span>
          <span>${op.inverted ? `<span class="pill pill-purple">INVERTED</span>` : `<span class="mono">τ=${op.tension}</span>`}</span>
        </div>
        <div class="opp-bar"><div class="opp-fill" style="width:${pct}%"></div></div>
      `;
      oppWrap.appendChild(div);
    }

    // Laws & Supplements
    const lawWrap = $("extraLaws");
    lawWrap.innerHTML = "";
    for (const l of s.extra.laws) {
      const status = !l.active
        ? `<span class="pill pill-purple">SUSPENDED</span>`
        : l.enforced
        ? `<span class="pill pill-rose">ENFORCED</span>`
        : l.defied
        ? `<span class="pill pill-amber">DEFIED</span>`
        : `<span class="pill pill-dim">ACTIVE</span>`;
      const row = document.createElement("div");
      row.className = "law-row";
      row.innerHTML = `<span><strong>${l.name}</strong></span>${status}`;
      lawWrap.appendChild(row);
    }
    for (const sup of s.extra.supplements) {
      const row = document.createElement("div");
      row.className = "law-row";
      row.style.borderColor = "rgba(192,132,252,0.5)";
      row.innerHTML = `<span>✦ <strong>${sup.label}</strong> <span class="muted">by ${sup.actor}</span></span><span class="pill pill-purple">SUPPLEMENT</span>`;
      lawWrap.appendChild(row);
    }
  }

  /* ---------- STORY STUDIO & PROOF-SYNCED BOOK READER ---------- */

  function hasShowcaseForActive() {
    const plot = getActivePlot();
    if (!plot || !state.providersData) return false;
    return (state.providersData.showcaseStories || []).some(
      (s) => s.worldId === state.activeWorldId && s.plotId === plot.id
    );
  }

  function getActiveAi() {
    const prov = state.ai.provider || "ollama";
    const list = state.ai.modelsByProvider[prov] || [];
    const model = state.ai.model || (list[0]?.id || "");
    const apiKey = state.ai.keys[prov] || undefined;
    return { provider: prov, model, apiKey };
  }

  function formatAiShortLabel() {
    const { provider, model } = getActiveAi();
    const provNames = { gemini: "Gemini", anthropic: "Claude", openai: "OpenAI", ollama: "Ollama" };
    const pName = provNames[provider] || provider;
    const shortM = model ? model.replace(/^models\//, "").slice(0, 26) : "select model";
    return `${pName} · ${shortM}`;
  }

  function syncAiBadgesEverywhere() {
    const label = formatAiShortLabel();
    if ($("aiBrainBadgeText")) $("aiBrainBadgeText").textContent = label;
    document.querySelectorAll(".ai-chip-label").forEach((el) => {
      el.textContent = label;
    });
    const opt = $("providerSelect")?.querySelector('option[value="active_ai"]');
    if (opt) opt.textContent = `AI: ${label}`;
  }

  let _keyDebounceTimer = null;

  function openAiBrainModal() {
    $("aiBrainModal").classList.remove("hidden");
    renderAiBrainModal();
    // Auto-load models if key already present (or ollama / env key) and list empty
    const prov = state.ai.provider;
    if (!(state.ai.modelsByProvider[prov] || []).length) {
      if (prov === "ollama" || state.ai.keys[prov] || state.providersData?.envKeys?.[prov]) {
        loadModelsForProvider(prov);
      }
    }
  }

  function closeAiBrainModal() {
    $("aiBrainModal").classList.add("hidden");
  }

  function renderAiBrainModal() {
    const prov = state.ai.provider;
    $("aiProviderGrid").querySelectorAll("[data-ai-prov]").forEach((btn) => {
      btn.classList.toggle("selected", btn.dataset.aiProv === prov);
    });

    const needsKey = prov !== "ollama";
    $("aiKeySection").classList.toggle("hidden", !needsKey);
    if (needsKey) {
      const names = { gemini: "Google Gemini", anthropic: "Anthropic Claude", openai: "OpenAI" };
      const hasEnv = Boolean(state.providersData?.envKeys?.[prov]);
      $("aiKeyLabel").textContent =
        `${names[prov]} API Key (session memory only${hasEnv ? " · env key detected!" : ""})`;
      $("aiGlobalKeyInput").value = state.ai.keys[prov] || "";
    }

    const models = state.ai.modelsByProvider[prov] || [];
    const sel = $("aiGlobalModelSelect");
    if (models.length) {
      sel.innerHTML = models
        .map((m) => `<option value="${m.id}">${m.label || m.id}</option>`)
        .join("");
      if (state.ai.model && models.some((m) => m.id === state.ai.model)) {
        sel.value = state.ai.model;
      } else {
        state.ai.model = models[0].id;
        sel.value = state.ai.model;
      }
      $("aiModelStatus").textContent = `✓ ${models.length} model${models.length === 1 ? "" : "s"} ready for ${prov}.`;
    } else {
      sel.innerHTML = `<option value="">${needsKey ? "Paste your API key above to fetch available models..." : "No local Ollama models detected"}</option>`;
      $("aiModelStatus").textContent = needsKey
        ? "Paste your API key above (or click ↻ Load Models) to populate every model available on your account."
        : "Start Ollama locally or switch to Gemini / Claude / OpenAI above.";
    }
  }

  async function loadModelsForProvider(prov) {
    const key = prov === "ollama" ? "" : ($("aiGlobalKeyInput")?.value || state.ai.keys[prov] || "").trim();
    if (prov !== "ollama") state.ai.keys[prov] = key;
    $("aiModelStatus").textContent = `Fetching available ${prov} models...`;
    $("btnLoadModels").disabled = true;
    try {
      const res = await fetch("/api/ai/models", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ provider: prov, apiKey: key || undefined }),
      });
      const data = await res.json();
      if (!data.ok) {
        $("aiModelStatus").textContent = data.error || "Could not load models.";
        return;
      }
      state.ai.modelsByProvider[prov] = data.models || [];
      if (data.models?.length) {
        state.ai.model = data.models[0].id;
      }
      renderAiBrainModal();
      syncAiBadgesEverywhere();
    } catch (err) {
      $("aiModelStatus").textContent = `Failed to load models: ${err.message}`;
    } finally {
      $("btnLoadModels").disabled = false;
    }
  }

  function updateProviderInputs() {
    syncAiBadgesEverywhere();
  }

  function toRoman(n) {
    const map = [[10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"]];
    let x = Math.max(1, n), out = "";
    for (const [v, s] of map) { while (x >= v) { out += s; x -= v; } }
    return out;
  }

  function computeEffectiveBreaks(chapters) {
    const n = chapters.length;
    if (n <= 1 || state.sectionMode === "continuous") return [];
    if (state.sectionMode === "manual") {
      return [...new Set(state.manualBreaks.filter((i) => i >= 1 && i < n))].sort((a, b) => a - b);
    }
    // AI / Structural smart breaks (mirrors Python StoryWeaver scoring so changes preview live!)
    const maxBreaks = Math.max(0, Math.min(n - 1, Number(state.maxSections) - 1));
    if (maxBreaks === 0) return [];
    const scored = [];
    for (let i = 1; i < n; i++) {
      const ch = chapters[i];
      const tags = new Set(ch.dramaticTags || []);
      let sc = 0;
      if (tags.has("APORIA TRIGGERED") || tags.has("DERRIDEAN SUPPLEMENT")) sc += 9;
      if (tags.has("PERIPETEIA") || tags.has("ANAGNORISIS") || tags.has("SIGNIFIER SWAP")) sc += 6;
      if (tags.has("SYMBOLIC RUPTURE") || tags.has("CHEKHOV PAYOFF")) sc += 4.5;
      if (ch.plane === "coda") sc += 5;
      else if (i === 1) sc += 1.5;
      const frac = i / n;
      if (frac >= 0.28 && frac <= 0.78) sc += 1.5;
      scored.push([sc, i]);
    }
    scored.sort((a, b) => (b[0] - a[0]) || (a[1] - b[1]));
    const chosen = [];
    for (const [, idx] of scored) {
      if (chosen.length >= maxBreaks) break;
      if (chosen.some((c) => Math.abs(c - idx) <= 1) && scored.length > maxBreaks + 1) continue;
      chosen.push(idx);
    }
    for (const [, idx] of scored) {
      if (chosen.length >= maxBreaks) break;
      if (!chosen.includes(idx)) chosen.push(idx);
    }
    return chosen.sort((a, b) => a - b);
  }

  function updatePacingControls() {
    $("maxSectionsWrap").classList.toggle("hidden", state.sectionMode !== "auto");
    $("breakStyleWrap").classList.toggle("hidden", state.sectionMode === "continuous");
    renderManualBreakRibbon();
  }

  function renderManualBreakRibbon() {
    const ribbon = $("manualBreakRibbon");
    if (!ribbon) return;
    if (state.sectionMode !== "manual") {
      ribbon.classList.add("hidden");
      ribbon.innerHTML = "";
      return;
    }
    const plot = getActivePlot();
    const chapters = state.currentStory?.chapters || (plot ? [{ chapterLabel: "Opening", beatStep: 0 }, ...plot.beats.map((b) => ({ chapterLabel: `t=${b.step}`, beatStep: b.step })), { chapterLabel: "Coda", beatStep: plot.beats.length }] : []);
    if (chapters.length < 2) {
      ribbon.classList.add("hidden");
      return;
    }
    ribbon.classList.remove("hidden");
    let html = `<span class="muted" style="font-size:11px;margin-right:4px">Click ✂ to place/remove breaks:</span>`;
    chapters.forEach((ch, idx) => {
      if (idx > 0) {
        const active = state.manualBreaks.includes(idx);
        html += `<button class="ribbon-cut ${active ? "active" : ""}" data-cut="${idx}" title="Toggle section break before ${ch.chapterLabel || `beat ${idx}`}">${active ? "✂ BREAK" : "·"}</button>`;
      }
      const lbl = idx === 0 ? "Γ₀" : idx === chapters.length - 1 ? "Coda" : `t=${ch.beatStep}`;
      html += `<span class="ribbon-node">${lbl}</span>`;
    });
    ribbon.innerHTML = html;
    ribbon.querySelectorAll(".ribbon-cut").forEach((btn) => {
      btn.onclick = () => {
        const idx = Number(btn.dataset.cut);
        if (state.manualBreaks.includes(idx)) {
          state.manualBreaks = state.manualBreaks.filter((x) => x !== idx);
        } else {
          state.manualBreaks = [...state.manualBreaks, idx].sort((a, b) => a - b);
        }
        renderManualBreakRibbon();
        renderBookReader();
      };
    });
  }

  function renderBookReader() {
    const reader = $("bookReader");
    reader.className = `book-reader ${state.paperMode ? "paper-mode" : "ink-mode"}`;
    const story = state.currentStory;
    if (!story) {
      const hasShow = hasShowcaseForActive();
      reader.innerHTML = hasShow
        ? `<p class="muted">Click <strong>Weave Multi-Page Short Story</strong> to open the handcrafted Lean-verified showcase story for this plot.</p>`
        : `<p class="muted">No pre-crafted anthology story exists for this emergent/mutated plot yet. Select <strong>Local Ollama</strong>, <strong>Gemini</strong>, or <strong>OpenAI</strong> above and click <strong>Weave Multi-Page Short Story</strong> — or export the <strong>Prompt Pack</strong>!</p>`;
      return;
    }

    const chapters = story.chapters || [];
    const breaks = computeEffectiveBreaks(chapters);
    const breakSet = new Set(breaks);
    const sectionCount = breaks.length + 1;
    const structurePill =
      state.sectionMode === "continuous"
        ? "Continuous (0 breaks)"
        : `${sectionCount} parts (${breaks.length} ${state.sectionMode === "manual" ? "custom" : "AI"} break${breaks.length === 1 ? "" : "s"})`;

    const totalPages = story.bookPages || (story.wordCount ? (story.wordCount / 275).toFixed(1) : "?");
    let html = `
      <header class="book-header">
        <div class="book-title">${story.title}</div>
        <div class="book-subtitle">${story.subtitle || ""}</div>
        <div class="book-stats">
          <span class="pill pill-green">✓ LEAN 4 PROOF-LOCKED</span>
          <span class="pill pill-dim">${(story.wordCount || 0).toLocaleString()} words</span>
          <span class="pill pill-dim">~${totalPages} book pages</span>
          <span class="pill pill-dim">${structurePill}</span>
          <span class="pill pill-dim">${story.provider}: ${story.model}</span>
        </div>
      </header>
    `;

    let secNum = 1;
    chapters.forEach((ch, idx) => {
      const synced = state.activeBeatIdx === ch.beatStep;
      const isBreakBefore = idx > 0 && breakSet.has(idx);
      const startsSection = idx === 0 || isBreakBefore;
      const canRegen = story.provider !== "showcase";

      if (idx === 0 && state.sectionMode !== "continuous" && breaks.length > 0) {
        if (state.breakStyle === "roman") {
          html += `<div class="section-roman-head">I</div>`;
        } else if (state.breakStyle === "titled") {
          html += `<h3 class="section-titled-head" style="border-top:none;margin-top:0">${ch.title}</h3>`;
        }
      } else if (isBreakBefore) {
        secNum += 1;
        if (state.breakStyle === "roman") {
          html += `<div class="section-roman-head">${toRoman(secNum)}</div>`;
        } else if (state.breakStyle === "titled") {
          html += `<h3 class="section-titled-head">${ch.title}</h3>`;
        } else {
          html += `<div class="section-dinkus">* * *</div>`;
        }
      }

      html += `
        <section class="story-passage ${synced ? "synced" : ""} ${startsSection ? "starts-section" : ""} ${idx === 0 ? "is-opening" : ""}" data-beat="${ch.beatStep}" data-chidx="${idx}">
          ${ch.isAuthorDraft ? `<div class="author-draft-badge">✎ Your Draft (Preserved Verbatim)</div>` : ""}
          ${
            state.showMarginTags
              ? `<div class="passage-margin">
                  <span class="chapter-rule-pill" title="Click passage to sync 3-plane multi-matrix to beat t=${ch.beatStep}">⊢ t=${ch.beatStep} · ${ch.leanRule}</span>
                  ${canRegen && !ch.isAuthorDraft ? `<button class="btn-link regen-btn" data-chidx="${idx}">↻ Re-weave passage</button>` : `<span class="mono" style="font-size:10px">${ch.audit?.wordCount || 0}w</span>`}
                </div>`
              : ""
          }
          <div class="passage-body">
            ${(ch.paragraphs || []).map((p, pi) => `<p ${state.editMode ? `contenteditable="true" data-chidx="${idx}" data-pidx="${pi}" class="editable-p"` : ""}>${p}</p>`).join("")}
          </div>
        </section>
      `;
    });

    reader.innerHTML = html;

    // If story is partially woven (segment-by-segment), offer inline Continue Weaving bar!
    const totalExpected = state.currentBlueprint?.scenes?.length || chapters.length;
    if (story.provider !== "showcase" && chapters.length < totalExpected) {
      const bar = document.createElement("div");
      bar.className = "continue-weave-bar";
      bar.innerHTML = `
        <span class="mono" style="font-size:11.5px">Written ${chapters.length} / ${totalExpected} segments · ${(story.wordCount || 0).toLocaleString()} words so far</span>
        <div style="display:flex;gap:6px">
          <button class="btn btn-sm btn-accent" id="btnInlineNext">▶ Weave Segment ${chapters.length + 1} / ${totalExpected}</button>
          <button class="btn btn-sm btn-primary" id="btnInlineFinish" style="width:auto">✦ Finish Remaining</button>
        </div>
      `;
      reader.appendChild(bar);
      bar.querySelector("#btnInlineNext").onclick = () => weaveNextSingleSegment();
      bar.querySelector("#btnInlineFinish").onclick = () => weaveSegmentsLoop(false);
    }

    reader.querySelectorAll(".story-passage").forEach((el) => {
      el.onclick = (e) => {
        if (e.target.classList.contains("regen-btn")) return;
        const beat = Number(el.dataset.beat);
        state.activeBeatIdx = beat;
        renderTimeline();
        renderInspector();
        renderBookReader();
        loadLegalFromActiveBeat();
      };
    });

    reader.querySelectorAll(".editable-p").forEach((pEl) => {
      pEl.onclick = (e) => e.stopPropagation();
      pEl.onblur = async () => {
        const chIdx = Number(pEl.dataset.chidx);
        const pIdx = Number(pEl.dataset.pidx);
        const newText = pEl.textContent || "";
        try {
          const res = await apiPost("/api/story/edit-paragraph", {
            story: state.currentStory,
            chapterIndex: chIdx,
            paragraphIndex: pIdx,
            newText,
          });
          state.currentStory = res.story;
          $("storyStatus").textContent = `✓ Saved inline edit (${res.story.wordCount.toLocaleString()} words · ~${res.story.bookPages} pp).`;
        } catch (err) {
          $("storyStatus").textContent = `Edit error: ${err.message}`;
        }
      };
    });

    reader.querySelectorAll(".regen-btn").forEach((btn) => {
      btn.onclick = (e) => {
        e.stopPropagation();
        weaveCurrentStory(Number(btn.dataset.chidx));
      };
    });
  }

  async function autoLoadShowcaseOrReset() {
    state.currentStory = null;
    state.currentBlueprint = null;
    $("weaveProgressWrap")?.classList.add("hidden");
    $("redteamReportCard")?.classList.add("hidden");
    const isDraft = Boolean(state.activeWorldMeta?.isDraftContinuation && state.activeWorldMeta?.sourceDraft);

    if (isDraft) {
      $("providerSelect").value = "active_ai";
      updateProviderInputs();
      // Pre-load the author's own draft verbatim as Segment 0 right in the Book Reader!
      const bp = await ensureBlueprint();
      if (bp) {
        const ai = getActiveAi();
        state.currentStory = initPartialStory(bp, ai.provider, ai.model || ai.provider);
        const paras = state.activeWorldMeta.sourceDraftParagraphs || [state.activeWorldMeta.sourceDraft];
        const wc = paras.join(" ").split(/\s+/).filter(Boolean).length;
        state.currentStory.chapters = [
          {
            index: 0,
            beatStep: 0,
            chapterLabel: "Your Draft",
            title: "Your Story So Far",
            plane: "premise",
            leanRule: "Γ₀ (Extracted From Your Draft)",
            dramaticTags: ["YOUR DRAFT"],
            isAuthorDraft: true,
            paragraphs: paras,
            audit: { wordCount: wc, estimatedPages: Number((wc / 275).toFixed(2)), jargonFree: true, leaks: [] },
          },
        ];
        recalcStoryCounts(state.currentStory);
        $("readerSectionHeading").textContent = "Your Draft + Continuation";
        $("storyStatus").textContent = `Your draft (${wc} words) is loaded! Click "▶ Next Segment" or "✦ Weave Story" to generate the ${state.activeWorldMeta.draftGoalMode || "ending"} from your last sentence.`;
        renderManualBreakRibbon();
        renderBookReader();
        return;
      }
    }

    $("readerSectionHeading").textContent = "Your Story";
    if (hasShowcaseForActive()) {
      $("providerSelect").value = "showcase";
      updateProviderInputs();
      await weaveCurrentStory(null, true);
    } else {
      $("providerSelect").value = "active_ai";
      updateProviderInputs();
      $("storyStatus").textContent = `Ready to weave with ${formatAiShortLabel()}! Click "▶ Next Segment" or "✦ Weave Story" below.`;
      renderBookReader();
    }
  }

  function renderWeaveProgress(doneCount, totalCount, activeIdx, statusMsg) {
    const wrap = $("weaveProgressWrap");
    if (!wrap) return;
    if (totalCount <= 0) {
      wrap.classList.add("hidden");
      return;
    }
    wrap.classList.remove("hidden");
    const pct = Math.round((doneCount / totalCount) * 100);
    $("weaveProgressLabel").textContent = statusMsg;
    $("weaveProgressPct").textContent = `${doneCount}/${totalCount} (${pct}%)`;
    const fill = $("weaveBarFill");
    fill.style.width = `${Math.max(activeIdx >= 0 ? 6 : 0, pct)}%`;
    fill.classList.toggle("active", activeIdx >= 0);

    const scenes = state.currentBlueprint?.scenes || [];
    $("weaveSegPills").innerHTML = scenes
      .map((sc, i) => {
        const lbl = i === 0 ? "Γ₀" : i === scenes.length - 1 ? "Coda" : `t=${sc.beatStep}`;
        const hasCh = Boolean(state.currentStory?.chapters?.[i]);
        const cls = i === activeIdx ? "weaving" : hasCh ? "done" : "";
        const icon = i === activeIdx ? "◉ " : hasCh ? "✓ " : "· ";
        return `<span class="seg-pill ${cls}">${icon}${lbl}</span>`;
      })
      .join("");
  }

  function setWeavingUI(active) {
    state.weaving = active;
    $("btnWeaveStory").disabled = active;
    $("btnWeaveNext").disabled = active;
    $("btnWeavePause").classList.toggle("hidden", !active);
  }

  async function ensureBlueprint() {
    const plot = getActivePlot();
    if (!plot) return null;
    const initState = state.customMode && state.stepData
      ? state.stepData.initialState
      : state.solveData?.initialState;
    const res = await apiPost("/api/story/blueprint", {
      worldMeta: state.activeWorldMeta,
      initialState: initState,
      plot,
      targetPages: Number($("pagesSelect").value || 8),
      styleId: $("styleSelect").value,
      medium: $("mediumSelect").value,
      sectionMode: state.sectionMode,
      maxSections: state.maxSections,
      breakStyle: state.breakStyle,
      manualBreaks: state.manualBreaks,
      focalizer: state.focalizer,
      includeSubtext: true,
    });
    state.currentBlueprint = res.blueprint;
    return res.blueprint;
  }

  function initPartialStory(bp, provider, model) {
    return {
      id: `${bp.worldId}_${bp.plotId}_${Date.now()}`,
      worldId: bp.worldId,
      worldName: bp.worldName,
      plotId: bp.plotId,
      title: bp.plotTitle,
      subtitle: `${bp.archetype} · ${bp.style.name}`,
      archetype: bp.archetype,
      style: bp.style.name,
      provider,
      model: model || provider,
      badges: bp.badges,
      verified: bp.verified,
      wordCount: 0,
      bookPages: 0,
      sectionMode: state.sectionMode,
      breakStyle: state.breakStyle,
      sectionBreaks: bp.sectionBreaks || [],
      sectionCount: bp.sectionCount || 1,
      chapters: [],
    };
  }

  function recalcStoryCounts(story) {
    const totalW = (story.chapters || []).reduce((acc, c) => acc + (c?.audit?.wordCount || 0), 0);
    story.wordCount = totalW;
    story.bookPages = Number((totalW / 275).toFixed(1));
  }

  async function weaveOneSegmentAt(idx, bp, provider, model, apiKey) {
    const prevCh = idx > 0 ? state.currentStory?.chapters?.[idx - 1] : null;
    const tail = prevCh?.paragraphs ? prevCh.paragraphs.slice(-2).join("\n\n") : "";
    const res = await apiPost("/api/story/weave-segment", {
      blueprint: bp,
      sceneIndex: idx,
      provider,
      model,
      apiKey,
      continuityTail: tail,
      redteamMode: $("redteamModeSelect")?.value || "redteam",
    });
    if (!state.currentStory || state.currentStory.plotId !== bp.plotId || state.currentStory.provider === "showcase") {
      state.currentStory = initPartialStory(bp, res.provider, res.model);
    }
    state.currentStory.provider = res.provider;
    state.currentStory.model = res.model;
    state.currentStory.chapters[idx] = res.chapter;
    recalcStoryCounts(state.currentStory);
    return res;
  }

  function resolveWeaveProvider() {
    const sel = $("providerSelect").value;
    if (sel === "showcase") {
      return { provider: "showcase", model: undefined, apiKey: undefined };
    }
    return getActiveAi();
  }

  async function weaveSegmentsLoop(startFresh = true) {
    const plot = getActivePlot();
    if (!plot || state.weaving) return;
    const { provider, model, apiKey } = resolveWeaveProvider();

    // Instant showcase path
    if (provider === "showcase") {
      await weaveCurrentStory(null, false);
      return;
    }

    if (provider !== "ollama" && !apiKey && !state.providersData?.envKeys?.[provider]) {
      openAiBrainModal();
      $("aiModelStatus").textContent = `Paste your ${provider} API key and pick a model to start weaving.`;
      return;
    }

    state.weaveCancelRequested = false;
    setWeavingUI(true);

    try {
      const bp = (startFresh || !state.currentBlueprint) ? await ensureBlueprint() : state.currentBlueprint;
      if (!bp) return;
      if (startFresh || !state.currentStory || state.currentStory.provider === "showcase" || state.currentStory.plotId !== bp.plotId) {
        state.currentStory = initPartialStory(bp, provider, model);
      }

      const total = bp.scenes.length;
      const keepDraft0 = Boolean(state.activeWorldMeta?.isDraftContinuation && state.currentStory?.chapters?.[0]?.isAuthorDraft);
      const startIdx = startFresh ? (keepDraft0 ? 1 : 0) : state.currentStory.chapters.length;
      if (startFresh && keepDraft0) {
        state.currentStory.chapters = [state.currentStory.chapters[0]];
        recalcStoryCounts(state.currentStory);
      }
      for (let i = startIdx; i < total; i++) {
        if (state.weaveCancelRequested) {
          renderWeaveProgress(state.currentStory.chapters.length, total, -1, `Paused at ${state.currentStory.chapters.length}/${total} segments (${state.currentStory.wordCount.toLocaleString()} words kept).`);
          $("storyStatus").textContent = `Paused — ${state.currentStory.chapters.length}/${total} segments saved. Click "▶ Next Segment" or "✦ Weave All" anytime.`;
          break;
        }
        const sc = bp.scenes[i];
        const rtMode = $("redteamModeSelect")?.value || "redteam";
        const rtLbl = rtMode === "montecarlo" ? " [Monte-Carlo Best-of-2 + Red-Team]" : rtMode === "redteam" ? " [Red-Team + Polish]" : "";
        renderWeaveProgress(
          i,
          total,
          i,
          `Weaving segment ${i + 1}/${total} (${sc.chapterLabel})${rtLbl} via ${formatAiShortLabel()}...`
        );
        const res = await weaveOneSegmentAt(i, bp, provider, model, apiKey);
        renderManualBreakRibbon();
        renderBookReader();
        const rtNote = res.redteam
          ? ` · RT ${res.redteam.finalScore}/10${res.redteam.revised ? " (polished)" : ""}`
          : "";
        renderWeaveProgress(
          i + 1,
          total,
          i + 1 < total ? i + 1 : -1,
          `✓ Segment ${i + 1}/${total} done (${res.elapsedSec}s${rtNote}) · ${state.currentStory.wordCount.toLocaleString()} words (~${state.currentStory.bookPages} pp)`
        );
        $("storyStatus").textContent = `Wove ${i + 1}/${total} segments — ${state.currentStory.wordCount.toLocaleString()} words (~${state.currentStory.bookPages} book pages)${rtNote}.`;
      }
      if (!state.weaveCancelRequested && state.currentStory.chapters.length >= total) {
        renderWeaveProgress(total, total, -1, `✓ Complete! ${state.currentStory.wordCount.toLocaleString()} words (~${state.currentStory.bookPages} book pages) ready to read or export to PDF / EPUB.`);
      }
    } catch (err) {
      renderWeaveProgress(state.currentStory?.chapters?.length || 0, state.currentBlueprint?.scenes?.length || 1, -1, `Stopped: ${err.message}`);
      $("storyStatus").textContent = `Weaver note: ${err.message}`;
    } finally {
      setWeavingUI(false);
    }
  }

  async function weaveNextSingleSegment() {
    const plot = getActivePlot();
    if (!plot || state.weaving) return;
    if ($("providerSelect").value === "showcase" && !hasShowcaseForActive()) {
      $("providerSelect").value = "active_ai";
    }
    const { provider, model, apiKey } = resolveWeaveProvider();
    if (provider === "showcase") {
      await weaveCurrentStory(null, false);
      return;
    }
    if (provider !== "ollama" && !apiKey && !state.providersData?.envKeys?.[provider]) {
      openAiBrainModal();
      $("aiModelStatus").textContent = `Paste your ${provider} API key and pick a model to weave the next segment.`;
      return;
    }

    setWeavingUI(true);
    try {
      const bp = state.currentBlueprint && state.currentBlueprint.plotId === plot.id
        ? state.currentBlueprint
        : await ensureBlueprint();
      if (!bp) return;
      if (!state.currentStory || state.currentStory.provider === "showcase" || state.currentStory.plotId !== bp.plotId) {
        state.currentStory = initPartialStory(bp, provider, model);
      }
      const nextIdx = state.currentStory.chapters.length;
      if (nextIdx >= bp.scenes.length) {
        $("storyStatus").textContent = "All segments are already woven! Click ↻ on any passage to re-weave it, or download PDF / EPUB.";
        return;
      }
      const sc = bp.scenes[nextIdx];
      const rtMode = $("redteamModeSelect")?.value || "redteam";
      const rtLbl = rtMode === "montecarlo" ? " [Monte-Carlo Best-of-2 + Red-Team]" : rtMode === "redteam" ? " [Red-Team + Polish]" : "";
      renderWeaveProgress(
        nextIdx,
        bp.scenes.length,
        nextIdx,
        `Weaving segment ${nextIdx + 1}/${bp.scenes.length} (${sc.chapterLabel})${rtLbl} via ${formatAiShortLabel()}...`
      );
      const res = await weaveOneSegmentAt(nextIdx, bp, provider, model, apiKey);
      renderManualBreakRibbon();
      renderBookReader();
      const rtNote = res.redteam
        ? ` · RT ${res.redteam.finalScore}/10${res.redteam.revised ? " (polished)" : ""}`
        : "";
      renderWeaveProgress(
        nextIdx + 1,
        bp.scenes.length,
        -1,
        `✓ Segment ${nextIdx + 1}/${bp.scenes.length} ready (${res.elapsedSec}s${rtNote}) · ${state.currentStory.wordCount.toLocaleString()} words (~${state.currentStory.bookPages} pp)`
      );
      $("storyStatus").textContent = `Segment ${nextIdx + 1}/${bp.scenes.length} woven — ${state.currentStory.wordCount.toLocaleString()} words (~${state.currentStory.bookPages} pp)${rtNote}.`;
    } catch (err) {
      $("storyStatus").textContent = `Weaver note: ${err.message}`;
    } finally {
      setWeavingUI(false);
    }
  }

  async function weaveCurrentStory(onlySceneIndex = null, silent = false) {
    const plot = getActivePlot();
    if (!plot) return;
    const { provider, model, apiKey } = resolveWeaveProvider();
    const targetPages = Number($("pagesSelect").value || 8);
    const styleId = $("styleSelect").value;
    const initState = state.customMode && state.stepData
      ? state.stepData.initialState
      : state.solveData?.initialState;

    if (onlySceneIndex !== null && provider !== "showcase") {
      setWeavingUI(true);
      try {
        const bp = state.currentBlueprint || (await ensureBlueprint());
        renderWeaveProgress(onlySceneIndex, bp.scenes.length, onlySceneIndex, `Re-weaving segment ${onlySceneIndex + 1}/${bp.scenes.length}...`);
        const res = await weaveOneSegmentAt(onlySceneIndex, bp, provider, model, apiKey);
        renderBookReader();
        renderWeaveProgress(state.currentStory.chapters.length, bp.scenes.length, -1, `✓ Re-wove segment ${onlySceneIndex + 1} (${res.elapsedSec}s).`);
      } catch (err) {
        $("storyStatus").textContent = `Re-weave error: ${err.message}`;
      } finally {
        setWeavingUI(false);
      }
      return;
    }

    if (!silent) {
      $("storyStatus").textContent = "Opening Lean-verified Anthology Showcase...";
    }
    $("btnWeaveStory").disabled = true;

    try {
      const res = await apiPost("/api/story/weave", {
        worldMeta: state.activeWorldMeta,
        initialState: initState,
        plot,
        blueprint: undefined,
        targetPages,
        styleId,
        sectionMode: state.sectionMode,
        maxSections: state.maxSections,
        breakStyle: state.breakStyle,
        manualBreaks: state.manualBreaks,
        provider,
        model,
        apiKey,
      });
      state.currentBlueprint = res.blueprint;
      state.currentStory = res.story;
      $("weaveProgressWrap")?.classList.add("hidden");
      $("storyStatus").textContent = `Loaded «${res.story.title}» — ${res.story.wordCount.toLocaleString()} words (~${res.story.bookPages} book pages).`;
      renderManualBreakRibbon();
      renderBookReader();
    } catch (err) {
      $("storyStatus").textContent = `Weaver note: ${err.message}`;
      renderBookReader();
    } finally {
      $("btnWeaveStory").disabled = false;
    }
  }

  function downloadTextFile(filename, content) {
    const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  async function downloadPromptPack() {
    const plot = getActivePlot();
    if (!plot) return;
    const initState = state.customMode && state.stepData
      ? state.stepData.initialState
      : state.solveData?.initialState;
    try {
      const res = await apiPost("/api/story/blueprint", {
        worldMeta: state.activeWorldMeta,
        initialState: initState,
        plot,
        targetPages: Number($("pagesSelect").value || 8),
        styleId: $("styleSelect").value,
        medium: $("mediumSelect").value,
        sectionMode: state.sectionMode,
        maxSections: state.maxSections,
        breakStyle: state.breakStyle,
        manualBreaks: state.manualBreaks,
      });
      state.currentBlueprint = res.blueprint;
      downloadTextFile(`${state.activeWorldId}-${plot.id}-prompt-pack.md`, res.promptPackMarkdown);
      $("storyStatus").textContent = `Exported ${res.blueprint.scenes.length}-passage Literary Prompt Pack (.md · ${state.sectionMode}).`;
    } catch (err) {
      $("storyStatus").textContent = `Prompt pack error: ${err.message}`;
    }
  }

  async function downloadBinaryExport(endpoint, ext) {
    if (!state.currentStory || !(state.currentStory.chapters || []).length) {
      $("storyStatus").textContent = "Weave or open at least one segment before exporting.";
      return;
    }
    try {
      const breaks = computeEffectiveBreaks(state.currentStory.chapters || []);
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          story: state.currentStory,
          sectionMode: state.sectionMode,
          breakStyle: state.breakStyle,
          sectionBreaks: breaks,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${state.activeWorldId}-${state.currentStory.plotId}.${ext}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      $("storyStatus").textContent = `Downloaded «${state.currentStory.title}» as .${ext.toUpperCase()} (${(blob.size / 1024).toFixed(1)} KB).`;
    } catch (err) {
      $("storyStatus").textContent = `${ext.toUpperCase()} export error: ${err.message}`;
    }
  }

  async function runWholeStoryRedteam() {
    if (!state.currentStory || !(state.currentStory.chapters || []).length) {
      $("storyStatus").textContent = "Weave or open a story before running the Red-Team audit.";
      return;
    }
    const card = $("redteamReportCard");
    card.classList.remove("hidden", "needs-work");
    const { provider, model, apiKey } = getActiveAi();
    card.innerHTML = `<div class="mono" style="font-size:12px">🔍 Red-teaming the full story for logic, spoiler hygiene, and AI slop via ${formatAiShortLabel()}...</div>`;
    $("btnRedteamStory").disabled = true;

    try {
      const res = await apiPost("/api/story/redteam", {
        story: state.currentStory,
        blueprint: state.currentBlueprint,
        provider,
        model,
        apiKey,
      });
      const r = res.report;
      const sc = r.scores || {};
      const needsWork = (r.overallScore || 0) < 8.0 || (r.issues || []).length > 0;
      card.classList.toggle("needs-work", needsWork);
      const weakest = typeof r.weakestPassageIndex === "number" ? r.weakestPassageIndex : 0;
      const canAutoFix = state.currentStory.provider !== "showcase" && !state.currentStory.chapters?.[weakest]?.isAuthorDraft;

      card.innerHTML = `
        <div class="redteam-head">
          <div>
            <strong>🔍 Editorial Red-Team Audit: ${r.overallScore}/10</strong>
            <span class="pill ${needsWork ? "pill-amber" : "pill-green"}" style="margin-left:6px">${r.verdict}</span>
          </div>
          <div style="display:flex;gap:6px;align-items:center">
            <span class="mono muted" style="font-size:10.5px">${r.provider}: ${r.model} (${r.elapsedSec}s)</span>
            ${canAutoFix ? `<button class="btn btn-sm btn-accent" id="btnAutoFixWeakest">↻ Auto-Polish Passage #${weakest + 1}</button>` : ""}
            <button class="btn btn-sm btn-ghost" id="btnDismissRedteam">✕</button>
          </div>
        </div>
        <p style="font-size:12.8px;margin-bottom:8px">${r.summary || ""}</p>
        <div class="redteam-scores">
          <div class="rt-score-box"><div class="rt-score-num">${sc.coherenceAndLogic ?? "—"}</div><div class="rt-score-lbl">Logic</div></div>
          <div class="rt-score-box"><div class="rt-score-num">${sc.spoilerDiscipline ?? "—"}</div><div class="rt-score-lbl">No Spoilers</div></div>
          <div class="rt-score-box"><div class="rt-score-num">${sc.proseAndAntiSlop ?? "—"}</div><div class="rt-score-lbl">Anti-Slop</div></div>
          <div class="rt-score-box"><div class="rt-score-num">${sc.interestAndPayoff ?? "—"}</div><div class="rt-score-lbl">Interest</div></div>
        </div>
        ${(r.strengths || []).length ? `<div class="group-label">What Works</div><ul class="rt-list">${r.strengths.map((s) => `<li>${s}</li>`).join("")}</ul>` : ""}
        ${(r.issues || []).length ? `<div class="group-label">Red-Team Flags</div><ul class="rt-list">${r.issues.map((it) => `<li><strong>[${it.category} · Passage #${(it.passageIndex ?? 0) + 1}]</strong> ${it.detail}</li>`).join("")}</ul>` : `<div class="pill pill-green">✓ Zero logic, spoiler, or slop flags!</div>`}
      `;

      $("btnDismissRedteam").onclick = () => card.classList.add("hidden");
      const fixBtn = $("btnAutoFixWeakest");
      if (fixBtn) {
        fixBtn.onclick = () => weaveCurrentStory(weakest, false);
      }
    } catch (err) {
      card.innerHTML = `<div class="muted">Red-team error: ${err.message}</div>`;
    } finally {
      $("btnRedteamStory").disabled = false;
    }
  }

  async function downloadBookMarkdown() {
    if (!state.currentStory) {
      $("storyStatus").textContent = "Weave or open a story first before exporting.";
      return;
    }
    try {
      const breaks = computeEffectiveBreaks(state.currentStory.chapters || []);
      const res = await apiPost("/api/story/export", {
        story: state.currentStory,
        sectionMode: state.sectionMode,
        breakStyle: state.breakStyle,
        sectionBreaks: breaks,
      });
      downloadTextFile(`${state.activeWorldId}-${state.currentStory.plotId}-story.md`, res.markdown);
      $("storyStatus").textContent = `Exported «${state.currentStory.title}» to Markdown (${state.sectionMode}).`;
    } catch (err) {
      $("storyStatus").textContent = `Export error: ${err.message}`;
    }
  }

  /* ---------- MAIN SOLVE & INIT FLOW ---------- */

  function renderAll() {
    updateModePill();
    renderWorldList();
    renderMutators();
    renderPlotTabs();
    renderTimeline();
    renderInspector();
  }

  async function runSolve() {
    $("solveStatus").textContent = "Running Lean 4 proof searcher...";
    const t0 = performance.now();
    try {
      const data = await apiPost("/api/solve", {
        worldId: state.activeWorldId,
        depth: state.depth,
        beam: 20,
        topK: 5,
        allowSupplements: state.allowSupplements,
        mutations: buildMutations(),
      });
      const dt = (performance.now() - t0).toFixed(0);
      state.solveData = data;
      state.customMode = false;
      state.activePlotId = data.plots?.[0]?.id || null;
      state.activeBeatIdx = data.plots?.[0]?.beats?.length || 0;
      $("solveStatus").textContent = `Proved ${data.plots.length} verified traces in ${dt} ms (Lean 4 kernel)`;
      renderAll();
      loadLegalFromActiveBeat();
      autoLoadShowcaseOrReset();
    } catch (err) {
      $("solveStatus").textContent = `Error: ${err.message}`;
    }
  }

  function selectWorld(worldId) {
    state.activeWorldId = worldId;
    state.activeWorldMeta = state.worlds.find((w) => w.id === worldId) || state.worlds[0];
    state.vowOverrides = {};
    state.lawOverrides = {};
    state.beliefOverrides = {};
    state.customMode = false;
    const defaultStyles = {
      "purloined-letter": "gothic_analytical",
      "antigone": "lyrical_tragedy",
      "glass-alibi": "rain_noir",
    };
    const recStyle = state.activeWorldMeta?.recommendedStyle || defaultStyles[worldId];
    if ($("styleSelect") && recStyle) {
      $("styleSelect").value = recStyle;
    }
    // Populate POV / Focalizer dropdown with the world's characters
    if ($("focalizerSelect")) {
      const agents = state.activeWorldMeta?.initialState?.agents || [];
      $("focalizerSelect").innerHTML =
        `<option value="omniscient">Omniscient (All Seeing)</option>` +
        agents.map((a) => `<option value="${a.id}">${a.name} (Limited POV)</option>`).join("");
      state.focalizer = "omniscient";
      $("focalizerSelect").value = "omniscient";
    }
    runSolve();
  }

  /* ---------- STORY ARCHITECT (PROMPT -> LEAN WORLD) ---------- */

  async function conjureNewWorld() {
    const prompt = ($("architectPrompt")?.value || "").trim();
    if (!prompt) {
      $("architectStatus").textContent = "Type a story premise first (or click an example chip above).";
      return;
    }
    const twistMode = $("architectTwist").value;
    const { provider, model, apiKey } = getActiveAi();

    $("btnConjureWorld").disabled = true;
    $("architectStatus").textContent = `Architecting Lean propositions via ${formatAiShortLabel()}...`;

    try {
      const res = await apiPost("/api/world/conjure", {
        prompt,
        twistMode,
        provider,
        model,
        apiKey,
        depth: state.depth,
      });
      const newWorld = res.world;
      // Upsert into state.worlds
      const idx = state.worlds.findIndex((w) => w.id === newWorld.id);
      if (idx >= 0) state.worlds[idx] = newWorld;
      else state.worlds.unshift(newWorld);

      state.activeWorldId = newWorld.id;
      state.activeWorldMeta = newWorld;
      state.vowOverrides = {};
      state.lawOverrides = {};
      state.beliefOverrides = {};
      state.customMode = false;
      state.solveData = res.solved;
      state.activePlotId = res.solved.plots?.[0]?.id || null;
      state.activeBeatIdx = res.solved.plots?.[0]?.beats?.length || 0;

      if ($("styleSelect") && newWorld.recommendedStyle) {
        $("styleSelect").value = newWorld.recommendedStyle;
      }

      $("architectStatus").textContent =
        `✓ Conjured «${newWorld.name}» (${newWorld.architectProvider}: ${newWorld.architectModel}) · Lean proved ${res.solved.plots.length} twist traces!`;
      renderAll();
      loadLegalFromActiveBeat();
      autoLoadShowcaseOrReset();
    } catch (err) {
      $("architectStatus").textContent = `Architect error: ${err.message}`;
    } finally {
      $("btnConjureWorld").disabled = false;
    }
  }

  async function verifyCustomPlotInLean() {
    const plot = getActivePlot();
    if (!plot || !state.activeWorldMeta?.custom) return;
    const wires = plot.beats.map((b) => b.action.wire);
    $("btnVerifyCustomLean").disabled = true;
    $("btnVerifyCustomLean").textContent = "Checking Lean 4 kernel...";
    try {
      const res = await apiPost("/api/world/verify-lean", {
        worldId: state.activeWorldId,
        actionWires: wires,
        plotTitle: plot.title,
      });
      $("leanModalTitle").textContent = res.proved
        ? `✓ PROVED by Lean 4 Kernel (${res.elapsedMs} ms · 0 sorrys)`
        : "✕ Lean 4 Kernel Reported Error";
      $("leanModalMeta").textContent = `${res.theoremName} · ${res.filePath}`;
      $("leanCodeOutput").textContent =
        (res.compilerOutput ? `/* Compiler Output:\n${res.compilerOutput}\n*/\n\n` : "") +
        res.leanCode;
      $("leanProofModal").classList.remove("hidden");
    } catch (err) {
      alert("Lean verification failed: " + err.message);
    } finally {
      $("btnVerifyCustomLean").disabled = false;
      $("btnVerifyCustomLean").textContent = "⊢ Kernel-Check .lean";
    }
  }

  /* ---------- INTERACTIVE STORY DESIGN ARTIFACT (CLAUDE-DESIGNER STYLE) ---------- */

  const SURPRISE_PREMISES = [
    {
      id: "lizards",
      icon: "🦎",
      title: "Orbital Lizard Biosphere",
      desc: "Cold-blooded telepathic lizards tending amnesiac human specimens aboard a glass ark with a wild evolutionary twist.",
      prompt: "A wild sci-fi short story about telepathic orbital lizards with a crazy twist at the end",
      defaultStyle: "calvino_modernist",
      defaultTwist: "inversion",
    },
    {
      id: "monastery",
      icon: "🕯",
      title: "Memory-Erasing Relic Heist",
      desc: "A candlelit cliffside monastery where whoever steals the silver reliquary forgets why they came.",
      prompt: "A gothic monastery heist where the stolen relic erases the thief's memory and hides who commissioned the crime",
      defaultStyle: "gothic_analytical",
      defaultTwist: "epistemic",
    },
    {
      id: "submarine",
      icon: "🌊",
      title: "Temporal Abyssal Submarine",
      desc: "A deep-trench research crew realizes the encrypted sonar knocks belong to their own future selves.",
      prompt: "A sci-fi submarine crew discovers their sonar echoes are warnings sent backward by their own future selves",
      defaultStyle: "rain_noir",
      defaultTwist: "aporia",
    },
    {
      id: "desert",
      icon: "🏛",
      title: "Salt-Court Oath Tragedy",
      desc: "An arid city-state where an unwritten hospitality vow collides head-on with a royal quarantine edict.",
      prompt: "A mythic tragedy in a salt desert city where an ancient vow of hospitality collides with a lethal royal quarantine law",
      defaultStyle: "lyrical_tragedy",
      defaultTwist: "aporia",
    },
    {
      id: "mirror",
      icon: "🪞",
      title: "The Counterfeit Auction",
      desc: "Four art-world conspirators realize the sole authentic painting in the room is the forgery nobody claims.",
      prompt: "A razor-sharp Parisian art-heist mystery where four conspirators realize the authentic masterpiece is disguised as an obvious forgery",
      defaultStyle: "gothic_analytical",
      defaultTwist: "supplement",
    },
  ];

  const designer = {
    step: 0, // 0: Premise, 1: Twist, 2: Voice, 3: Pacing, 4: Lean Prop Review
    prompt: "",
    premiseId: null,
    twistMode: "surprise",
    styleId: "calvino_modernist",
    pages: 8,
    sectionMode: "continuous",
    maxSections: 3,
    breakStyle: "ornament",
    provider: "instant",
    draftResult: null,     // { world, solved }
    draftVowOverrides: {},
  };

  const DESIGNER_STEP_LABELS = ["1 · Premise", "2 · Twist", "3 · Voice", "4 · Pacing", "5 · Lean Props"];

  function pickRandom(arr) {
    return arr[Math.floor(Math.random() * arr.length)];
  }

  function openDesigner(startStep = 0) {
    designer.step = startStep;
    const existingPrompt = ($("architectPrompt")?.value || "").trim();
    if (existingPrompt) {
      designer.prompt = existingPrompt;
      designer.premiseId = "custom";
    }
    designer.provider = state.ai.provider;
    designer.draftResult = null;
    designer.draftVowOverrides = {};
    $("designerModal").classList.remove("hidden");
    renderDesigner();
  }

  function closeDesigner() {
    $("designerModal").classList.add("hidden");
  }

  function renderDesignerProgress() {
    $("designerProgress").innerHTML = DESIGNER_STEP_LABELS.map((lbl, i) => {
      const cls = i === designer.step ? "active" : i < designer.step ? "done" : "";
      return `<span class="step-pip ${cls}">${i < designer.step ? "✓ " : ""}${lbl}</span>`;
    }).join("");
  }

  function renderDesigner() {
    renderDesignerProgress();
    const stage = $("designerStage");
    $("btnDesignerBack").disabled = designer.step === 0;
    $("btnDesignerAutoStep").classList.toggle("hidden", designer.step === 4);
    $("btnDesignerNext").textContent =
      designer.step === 3
        ? "✦ Draft Lean Propositions →"
        : designer.step === 4
        ? "⊢ Lock Axioms & Open in Lab"
        : "Next →";

    if (designer.step === 0) {
      stage.innerHTML = `
        <div class="designer-question">What kind of story world are we building?</div>
        <div class="designer-sub">Pick a wild seed card, type your own premise below, or tell Wonder Engine to figure it out for you.</div>
        <div class="choice-grid">
          ${SURPRISE_PREMISES.map(
            (p) => `
            <button class="choice-card ${designer.premiseId === p.id ? "selected" : ""}" data-premise="${p.id}">
              <div class="choice-head"><span class="choice-icon">${p.icon}</span><span>${p.title}</span></div>
              <div class="choice-desc">${p.desc}</div>
            </button>
          `
          ).join("")}
          <button class="choice-card auto-card" data-premise="auto">
            <div class="choice-head"><span class="choice-icon">✨</span><span>Figure it out for me</span></div>
            <div class="choice-desc">Surprise me with an unexpected world &amp; premise right now.</div>
          </button>
        </div>
        <div class="designer-custom-input">
          <label for="designerCustomPrompt">Or describe your story in your own words:</label>
          <textarea id="designerCustomPrompt" class="architect-input" rows="2" placeholder="e.g., A wild sci-fi short story about lizards with a crazy twist at the end...">${designer.prompt || ""}</textarea>
        </div>
      `;
      stage.querySelectorAll(".choice-card").forEach((btn) => {
        btn.onclick = () => {
          const pid = btn.dataset.premise;
          if (pid === "auto") {
            designerAutoStep();
            return;
          }
          const picked = SURPRISE_PREMISES.find((x) => x.id === pid);
          if (picked) {
            designer.premiseId = picked.id;
            designer.prompt = picked.prompt;
            designer.styleId = picked.defaultStyle;
            designer.twistMode = picked.defaultTwist;
            designer.step = 1;
            renderDesigner();
          }
        };
      });
      $("designerCustomPrompt").oninput = (e) => {
        designer.prompt = e.target.value;
        designer.premiseId = "custom";
      };
      return;
    }

    if (designer.step === 1) {
      const twists = [
        { id: "inversion", icon: "🔄", title: "Lévi-Strauss Inversion", desc: "A structural chiasmus: hunter becomes prey, captor becomes captive, thief becomes blind." },
        { id: "aporia", icon: "⚖️", title: "Tragic Aporia", desc: "Two inviolable character vows or symbolic laws collide head-on with zero clean escape." },
        { id: "supplement", icon: "✦", title: "Derridean Supplement", desc: "A rigid binary deadlocks until an outsider introduces a reality-reframing third term." },
        { id: "epistemic", icon: "👁", title: "Epistemic Shatter (Anagnorisis)", desc: "Asymmetric 2nd-order secrets collapse in a devastating reveal nobody saw coming." },
        { id: "surprise", icon: "✨", title: "Figure it out for me", desc: "Let the Lean 4 proof searcher discover the highest-energy emergent twist automatically." },
      ];
      stage.innerHTML = `
        <div class="designer-question">What mathematical twist should drive the climax?</div>
        <div class="designer-sub">This shapes the inviolable vows, hidden facts, and symbolic laws proposed to Lean 4.</div>
        <div class="choice-grid">
          ${twists
            .map(
              (t) => `
            <button class="choice-card ${t.id === "surprise" ? "auto-card" : ""} ${designer.twistMode === t.id ? "selected" : ""}" data-twist="${t.id}">
              <div class="choice-head"><span class="choice-icon">${t.icon}</span><span>${t.title}</span></div>
              <div class="choice-desc">${t.desc}</div>
            </button>
          `
            )
            .join("")}
        </div>
      `;
      stage.querySelectorAll(".choice-card").forEach((btn) => {
        btn.onclick = () => {
          designer.twistMode = btn.dataset.twist;
          designer.step = 2;
          renderDesigner();
        };
      });
      return;
    }

    if (designer.step === 2) {
      const voices = [
        { id: "gothic_analytical", icon: "🖋", title: "Poe / Borges — Analytical", desc: "Candlelit geometry, mirrors, exactness, and cold psychological deduction." },
        { id: "lyrical_tragedy", icon: "🪨", title: "Sophocles / Anne Carson", desc: "Spare limestone, dust, flint-sharp dialogue, and ancient mythic dread." },
        { id: "rain_noir", icon: "🥃", title: "Chandler / Ballard — Noir", desc: "Rain on glass roofs, architectural chill, sharp dialogue, and epistemic paranoia." },
        { id: "calvino_modernist", icon: "🪞", title: "Calvino / Modernist", desc: "Crystalline clarity, philosophical wit, graceful structural symmetry." },
        { id: "auto", icon: "✨", title: "Figure it out for me", desc: "Auto-select the literary voice that best fits your premise." },
      ];
      stage.innerHTML = `
        <div class="designer-question">How should the prose feel on the page?</div>
        <div class="designer-sub">Sets the literary voice preset for Story Studio &amp; Prompt Pack exports.</div>
        <div class="choice-grid">
          ${voices
            .map(
              (v) => `
            <button class="choice-card ${v.id === "auto" ? "auto-card" : ""} ${designer.styleId === v.id ? "selected" : ""}" data-voice="${v.id}">
              <div class="choice-head"><span class="choice-icon">${v.icon}</span><span>${v.title}</span></div>
              <div class="choice-desc">${v.desc}</div>
            </button>
          `
            )
            .join("")}
        </div>
      `;
      stage.querySelectorAll(".choice-card").forEach((btn) => {
        btn.onclick = () => {
          const vid = btn.dataset.voice;
          designer.styleId = vid === "auto" ? pickRandom(["gothic_analytical", "lyrical_tragedy", "rain_noir", "calvino_modernist"]) : vid;
          designer.step = 3;
          renderDesigner();
        };
      });
      return;
    }

    if (designer.step === 3) {
      const pacings = [
        { id: "tight5", icon: "📄", title: "Tight Short Story (~5 pp)", desc: "Continuous flow — 0 chapter breaks. Pure single-breath literary punch.", pages: 5, mode: "continuous", max: 1, style: "ornament" },
        { id: "classic8", icon: "📖", title: "Magazine Story (~8 pp)", desc: "Continuous flow — 0 breaks. Classic New Yorker / Borges short story rhythm.", pages: 8, mode: "continuous", max: 1, style: "ornament" },
        { id: "triptych12", icon: "✦", title: "Triptych (~12 pp · 2 breaks)", desc: "AI places 2 tasteful * * * breaks only at the sharpest dramatic pivots.", pages: 12, mode: "auto", max: 3, style: "ornament" },
        { id: "novelette16", icon: "📚", title: "Novelette (~16 pp · I–III)", desc: "Longer literary arc with 3 Roman-numeral movements (I · II · III).", pages: 16, mode: "auto", max: 3, style: "roman" },
        { id: "manual8", icon: "✂", title: "Custom Breaks (I'll place them)", desc: "Opens the manual break-placer ribbon so you choose every single cut.", pages: 8, mode: "manual", max: 3, style: "ornament" },
        { id: "auto", icon: "✨", title: "Figure it out for me", desc: "Pick clean continuous short-story pacing (~8 pages, zero chapter clutter).", pages: 8, mode: "continuous", max: 1, style: "ornament" },
      ];
      stage.innerHTML = `
        <div class="designer-question">Length &amp; section breaks?</div>
        <div class="designer-sub">Keep it seamless with zero chapter breaks, let AI place 1–2 subtle pivots, or place cuts yourself.</div>
        <div class="choice-grid">
          ${pacings
            .map(
              (p) => `
            <button class="choice-card ${p.id === "auto" ? "auto-card" : ""}" data-pace="${p.id}">
              <div class="choice-head"><span class="choice-icon">${p.icon}</span><span>${p.title}</span></div>
              <div class="choice-desc">${p.desc}</div>
            </button>
          `
            )
            .join("")}
        </div>
      `;
      stage.querySelectorAll(".choice-card").forEach((btn) => {
        btn.onclick = () => {
          const picked = pacings.find((x) => x.id === btn.dataset.pace);
          if (picked) {
            designer.pages = picked.pages;
            designer.sectionMode = picked.mode;
            designer.maxSections = picked.max;
            designer.breakStyle = picked.style;
            draftDesignerWorld();
          }
        };
      });
      return;
    }

    // Step 4: Review & Toggle Drafted Lean Propositions!
    if (!designer.draftResult) {
      stage.innerHTML = `
        <div class="designer-question">Drafting Lean 4 Propositions...</div>
        <div class="designer-sub">Using <strong>${formatAiShortLabel()}</strong> to build your cast, secrets, character rules, and verified twist paths...</div>
      `;
      return;
    }

    const w = designer.draftResult.world;
    const s0 = w.initialState;
    const plots = designer.draftResult.solved.plots || [];
    const props = w.suggestedPropositions || [];
    stage.innerHTML = `
      <div class="designer-question">✦ ${w.name}</div>
      <div class="designer-sub">${w.philosophicalFrame}</div>
      <div class="badge-row" style="margin-bottom:10px">
        <span class="pill pill-green">✓ Lean Proved ${plots.length} Twist Traces</span>
        <span class="pill pill-cyan">${s0.agents.length} Characters</span>
        <span class="pill pill-amber">${s0.env.items.length} Linear Chekhov Items</span>
        <span class="pill pill-purple">${designer.pages} pp · ${designer.sectionMode}</span>
        <button class="btn-link" id="btnDesignerSwitchAi" style="margin-left:auto">AI: ${formatAiShortLabel()} (Change)</button>
        <button class="btn-link" id="btnRerollDraft">↻ Re-draft Props</button>
      </div>
      <div class="designer-review-grid">
        <div>
          <div class="group-label">Proposed Lean 4 Propositions</div>
          <div class="mutator-list">
            ${props
              .map(
                (p) => `
              <div class="prop-card">
                <span class="pill pill-purple">${p.category}</span>
                <div class="prop-hint">⊢ ${p.leanHint}</div>
                <div class="muted">${p.explanation}</div>
              </div>
            `
              )
              .join("")}
          </div>
        </div>
        <div>
          <div class="group-label">Toggle Inviolable Vows Before Entering Lab</div>
          <div class="mutator-list" id="designerVowList">
            ${s0.inner.vows
              .map((v) => {
                const act = v.id in designer.draftVowOverrides ? designer.draftVowOverrides[v.id] : v.active;
                return `
                <label class="vow-item ${act ? "" : "disabled"}">
                  <input type="checkbox" data-vid="${v.id}" ${act ? "checked" : ""} />
                  <span><strong>${v.agent}:</strong> ${v.label}</span>
                </label>
              `;
              })
              .join("")}
          </div>
        </div>
      </div>
    `;

    stage.querySelectorAll("#designerVowList input").forEach((chk) => {
      chk.onchange = (e) => {
        designer.draftVowOverrides[e.target.dataset.vid] = e.target.checked;
        renderDesigner();
      };
    });
    const reroll = $("btnRerollDraft");
    if (reroll) {
      reroll.onclick = () => draftDesignerWorld();
    }
    const switchAi = $("btnDesignerSwitchAi");
    if (switchAi) {
      switchAi.onclick = () => openAiBrainModal();
    }
  }

  async function draftDesignerWorld(forceProvider = null) {
    if (!designer.prompt.trim()) {
      const p = pickRandom(SURPRISE_PREMISES);
      designer.premiseId = p.id;
      designer.prompt = p.prompt;
    }
    designer.step = 4;
    designer.draftResult = null;
    designer.draftVowOverrides = {};
    renderDesigner();
    $("btnDesignerNext").disabled = true;

    const ai = getActiveAi();
    const provider = forceProvider || ai.provider;
    const model = forceProvider === "instant" ? undefined : ai.model;
    const apiKey = forceProvider === "instant" ? undefined : ai.apiKey;

    try {
      const res = await apiPost("/api/world/conjure", {
        prompt: designer.prompt,
        twistMode: designer.twistMode,
        provider,
        model,
        apiKey,
        depth: state.depth,
      });
      designer.draftResult = res;
      renderDesigner();
    } catch (err) {
      $("designerStage").innerHTML = `
        <div class="designer-question">Architect hiccup</div>
        <p style="color:#fda4af;font-size:12.5px;margin-bottom:10px;white-space:pre-wrap">${err.message}</p>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn btn-sm btn-accent" id="btnErrSwitchModel">Pick a Different Model (e.g. gemini-2.5-flash)</button>
          <button class="btn btn-sm btn-ghost" id="btnErrRetry">↻ Retry With Current Model</button>
          <button class="btn btn-sm btn-ghost" id="btnErrInstant">⚡ Try Instant Architect Instead</button>
        </div>
      `;
      $("btnErrSwitchModel").onclick = () => openAiBrainModal();
      $("btnErrRetry").onclick = () => draftDesignerWorld();
      $("btnErrInstant").onclick = () => draftDesignerWorld("instant");
    } finally {
      $("btnDesignerNext").disabled = false;
    }
  }

  async function commitDesignerToLab() {
    if (!designer.draftResult) {
      await draftDesignerWorld();
      if (!designer.draftResult) return;
    }
    const newWorld = designer.draftResult.world;
    const idx = state.worlds.findIndex((w) => w.id === newWorld.id);
    if (idx >= 0) state.worlds[idx] = newWorld;
    else state.worlds.unshift(newWorld);

    $("architectPrompt").value = designer.prompt;
    $("architectTwist").value = designer.twistMode;
    $("styleSelect").value = designer.styleId;
    $("pagesSelect").value = String(designer.pages);
    $("sectionModeSelect").value = designer.sectionMode;
    $("maxSectionsSelect").value = String(designer.maxSections);
    $("breakStyleSelect").value = designer.breakStyle;

    state.sectionMode = designer.sectionMode;
    state.maxSections = designer.maxSections;
    state.breakStyle = designer.breakStyle;
    state.manualBreaks = [];
    updatePacingControls();

    state.activeWorldId = newWorld.id;
    state.activeWorldMeta = newWorld;
    state.vowOverrides = { ...designer.draftVowOverrides };
    state.lawOverrides = {};
    state.beliefOverrides = {};
    state.customMode = false;

    closeDesigner();

    if (Object.keys(state.vowOverrides).length > 0) {
      await runSolve();
    } else {
      state.solveData = designer.draftResult.solved;
      state.activePlotId = state.solveData.plots?.[0]?.id || null;
      state.activeBeatIdx = state.solveData.plots?.[0]?.beats?.length || 0;
      $("architectStatus").textContent = `✓ Built «${newWorld.name}» via Design Interview (${state.solveData.plots.length} Lean-verified plots)!`;
      renderAll();
      loadLegalFromActiveBeat();
      autoLoadShowcaseOrReset();
    }
  }

  function designerBack() {
    if (designer.step > 0) {
      designer.step -= 1;
      renderDesigner();
    }
  }

  function designerNext() {
    if (designer.step === 0) {
      if (!designer.prompt.trim()) {
        const p = pickRandom(SURPRISE_PREMISES);
        designer.premiseId = p.id;
        designer.prompt = p.prompt;
      }
      designer.step = 1;
      renderDesigner();
    } else if (designer.step === 1 || designer.step === 2) {
      designer.step += 1;
      renderDesigner();
    } else if (designer.step === 3) {
      draftDesignerWorld();
    } else {
      commitDesignerToLab();
    }
  }

  function designerAutoStep() {
    if (designer.step === 0) {
      const p = pickRandom(SURPRISE_PREMISES);
      designer.premiseId = p.id;
      designer.prompt = p.prompt;
      designer.styleId = p.defaultStyle;
      designer.twistMode = p.defaultTwist;
      designer.step = 1;
      renderDesigner();
    } else if (designer.step === 1) {
      designer.twistMode = pickRandom(["inversion", "aporia", "supplement", "epistemic"]);
      designer.step = 2;
      renderDesigner();
    } else if (designer.step === 2) {
      designer.styleId = pickRandom(["gothic_analytical", "lyrical_tragedy", "rain_noir", "calvino_modernist"]);
      designer.step = 3;
      renderDesigner();
    } else if (designer.step === 3) {
      designer.pages = 8;
      designer.sectionMode = "continuous";
      designer.maxSections = 1;
      designer.breakStyle = "ornament";
      draftDesignerWorld();
    }
  }

  async function runFullAutoDesigner() {
    const existingPrompt = ($("architectPrompt")?.value || "").trim();
    const picked = pickRandom(SURPRISE_PREMISES);
    designer.prompt = existingPrompt || picked.prompt;
    designer.premiseId = existingPrompt ? "custom" : picked.id;
    designer.twistMode = existingPrompt ? "surprise" : picked.defaultTwist;
    designer.styleId = picked.defaultStyle;
    designer.pages = 8;
    designer.sectionMode = "continuous";
    designer.maxSections = 1;
    designer.breakStyle = "ornament";
    $("designerModal").classList.remove("hidden");
    const ai = getActiveAi();
    const hasCloud = ai.provider !== "ollama" && (ai.apiKey || state.providersData?.envKeys?.[ai.provider]);
    await draftDesignerWorld(hasCloud ? ai.provider : "instant");
    if (designer.draftResult) {
      await commitDesignerToLab();
    }
  }

  async function openTheorems() {
    if (!state.theoremsData) {
      state.theoremsData = await apiGet("/api/theorems");
    }
    const d = state.theoremsData;
    $("theoremMeta").textContent = `Toolchain: ${d.leanToolchain} · ${d.theorems.length} machine-checked theorems · ${d.sorryCount} sorrys`;
    $("theoremList").innerHTML = d.theorems
      .map(
        (t) => `
      <div class="theorem-card">
        <div class="theorem-head">
          <span class="theorem-name">theorem ${t.name}</span>
          <span class="pill pill-green">✓ ${t.status}</span>
        </div>
        <div class="theorem-file">${t.file}</div>
        <p style="margin-top:5px;color:var(--text-dim);font-size:12.5px">${t.statement}</p>
      </div>
    `
      )
      .join("");
    $("theoremModal").classList.remove("hidden");
  }

  /* ---------- WRITER STUDIO VS. FORMAL LAB & DRAFT RESCUE VIEW ---------- */

  const SAMPLE_UNFINISHED_DRAFT = `The ferry from Ocracoke was already two miles out when Mara realized the envelope inside her coat pocket was heavier than paper had any right to be. She kept her left hand buried in the wool, thumb tracing the brass edge of a key she did not remember putting there, while across the wet deck her brother Julian leaned over the railing pretending to watch the gulls.

"You didn't open it at the dock," Julian said without turning around. Wind tore the end of his sentence toward the whitecaps.

"Mother asked me to wait until we reached the house," Mara answered. It was only half a lie. She had tried to break the wax seal in the station bathroom an hour ago, and her fingers had gone dead cold the moment she saw the handwriting on the inner fold—not her mother's neat slant, but the cramped block letters of their uncle Arthur, who had supposedly drowned off Hatteras eleven winters back.

Inside the cabin behind them, the harbor archivist Mrs. Vance sat with her leather briefcase across her knees, watching both of them in the dark reflection of the salt-streaked window.`;

  function setLabMode(enabled) {
    state.labMode = enabled;
    document.body.classList.toggle("lab-mode", enabled);
    document.body.classList.toggle("writer-mode", !enabled);
    $("btnToggleLab").textContent = enabled ? "🔬 Formal Lab: On" : "🔬 Formal Lab: Off";
    // Auto-show margin tags & open outline when toggling Formal Lab on; hide when returning to calm Writer Studio
    state.showMarginTags = enabled;
    $("btnMarginTags").textContent = state.showMarginTags ? "⊢ Tags: On" : "⊢ Tags: Off";
    if ($("outlineDetails")) {
      $("outlineDetails").open = enabled;
    }
    renderBookReader();
  }

  function setActiveView(view) {
    state.activeView = view;
    $("studioWorkspace").classList.toggle("hidden", view !== "studio");
    $("draftView").classList.toggle("hidden", view !== "draft");
    $("navStudio").classList.toggle("active", view === "studio");
    $("navDraft").classList.toggle("active", view === "draft");
    $("navNewStory").classList.remove("active");
  }

  function updateDraftWordCount() {
    const txt = ($("draftTextarea")?.value || "").trim();
    const wc = txt ? txt.split(/\s+/).length : 0;
    $("draftWordCounter").textContent = `${wc.toLocaleString()} words`;
  }

  async function extractMyDraft() {
    const draftText = ($("draftTextarea")?.value || "").trim();
    if (draftText.length < 30) {
      $("draftStatus").textContent = "Paste at least a couple sentences (or click 'Load a Sample Unfinished Draft' above!).";
      return;
    }
    const guidance = ($("draftGuidanceInput")?.value || "").trim();
    const { provider, model, apiKey } = getActiveAi();

    if (provider !== "ollama" && !apiKey && !state.providersData?.envKeys?.[provider]) {
      openAiBrainModal();
      $("aiModelStatus").textContent = `Paste your ${provider} API key and pick a model to analyze your draft.`;
      return;
    }

    $("btnExtractDraft").disabled = true;
    $("draftStatus").textContent = `Reading your draft & extracting story propositions via ${formatAiShortLabel()}...`;

    try {
      const res = await apiPost("/api/world/from-draft", {
        draftText,
        goalMode: state.draftGoalMode,
        guidance,
        provider,
        model,
        apiKey,
        depth: state.depth,
      });
      const newWorld = res.world;
      const idx = state.worlds.findIndex((w) => w.id === newWorld.id);
      if (idx >= 0) state.worlds[idx] = newWorld;
      else state.worlds.unshift(newWorld);

      state.activeWorldId = newWorld.id;
      state.activeWorldMeta = newWorld;
      state.vowOverrides = {};
      state.lawOverrides = {};
      state.beliefOverrides = {};
      state.customMode = false;
      state.solveData = res.solved;
      state.activePlotId = res.solved.plots?.[0]?.id || null;
      state.activeBeatIdx = res.solved.plots?.[0]?.beats?.length || 0;

      if ($("styleSelect") && newWorld.recommendedStyle) {
        $("styleSelect").value = newWorld.recommendedStyle;
      }

      $("draftStatus").textContent = `✓ Extracted «${newWorld.name}» with ${res.solved.plots.length} airtight paths!`;
      setActiveView("studio");
      renderAll();
      loadLegalFromActiveBeat();
      await autoLoadShowcaseOrReset();
    } catch (err) {
      $("draftStatus").textContent = `Could not extract draft: ${err.message}`;
    } finally {
      $("btnExtractDraft").disabled = false;
    }
  }

  async function init() {
    $("toggleSupplements").onchange = (e) => {
      state.allowSupplements = e.target.checked;
      updateModePill();
    };
    $("depthSlider").oninput = (e) => {
      state.depth = Number(e.target.value);
      $("depthValue").textContent = `${state.depth} beats`;
    };
    $("btnSolve").onclick = runSolve;
    $("btnResetMutations").onclick = () => {
      state.vowOverrides = {};
      state.lawOverrides = {};
      state.beliefOverrides = {};
      state.allowSupplements = true;
      $("toggleSupplements").checked = true;
      runSolve();
    };
    $("btnPrevBeat").onclick = () => {
      if (state.activeBeatIdx > 0) {
        state.activeBeatIdx -= 1;
        renderTimeline();
        renderInspector();
        renderBookReader();
        loadLegalFromActiveBeat();
      }
    };
    $("btnNextBeat").onclick = () => {
      const plot = getActivePlot();
      if (plot && state.activeBeatIdx < plot.beats.length) {
        state.activeBeatIdx += 1;
        renderTimeline();
        renderInspector();
        renderBookReader();
        loadLegalFromActiveBeat();
      }
    };
    $("providerSelect").onchange = updateProviderInputs;
    $("sectionModeSelect").onchange = (e) => {
      state.sectionMode = e.target.value;
      updatePacingControls();
      renderBookReader();
    };
    $("maxSectionsSelect").onchange = (e) => {
      state.maxSections = Number(e.target.value);
      renderBookReader();
    };
    $("breakStyleSelect").onchange = (e) => {
      state.breakStyle = e.target.value;
      renderBookReader();
    };
    $("btnMarginTags").onclick = () => {
      state.showMarginTags = !state.showMarginTags;
      $("btnMarginTags").textContent = state.showMarginTags ? "⊢ Tags: On" : "⊢ Tags: Off";
      renderBookReader();
    };
    $("btnWeaveStory").onclick = () => weaveSegmentsLoop(true);
    $("btnWeaveNext").onclick = () => weaveNextSingleSegment();
    $("btnWeavePause").onclick = () => {
      state.weaveCancelRequested = true;
      $("weaveProgressLabel").textContent = "Pausing after current segment finishes...";
    };
    $("btnPromptPack").onclick = downloadPromptPack;
    $("btnDownloadBook").onclick = downloadBookMarkdown;
    $("btnDownloadPdf").onclick = () => downloadBinaryExport("/api/story/export-pdf", "pdf");
    $("btnDownloadEpub").onclick = () => downloadBinaryExport("/api/story/export-epub", "epub");
    $("btnRedteamStory").onclick = runWholeStoryRedteam;
    $("focalizerSelect").onchange = (e) => {
      state.focalizer = e.target.value;
      state.currentBlueprint = null;
    };
    $("btnEditMode").onclick = () => {
      state.editMode = !state.editMode;
      $("btnEditMode").textContent = state.editMode ? "✓ Editing" : "✎ Edit";
      renderBookReader();
    };
    $("btnSaveLibrary").onclick = async () => {
      if (!state.currentStory) {
        $("storyStatus").textContent = "Weave or open a story before saving to the library.";
        return;
      }
      try {
        const res = await apiPost("/api/library/save", {
          story: state.currentStory,
          blueprint: state.currentBlueprint,
          createSnapshot: true,
        });
        state.currentStory.id = res.record.id;
        $("storyStatus").textContent = `💾 Saved «${res.record.title}» to Library (${res.record.segmentsWritten}/${res.record.segmentsTotal} segments · ${res.record.snapshots.length} snapshots).`;
      } catch (err) {
        $("storyStatus").textContent = `Save error: ${err.message}`;
      }
    };
    $("btnPaperTheme").textContent = state.paperMode ? "☾ Ink" : "☀ Paper";
    $("btnPaperTheme").onclick = () => {
      state.paperMode = !state.paperMode;
      $("btnPaperTheme").textContent = state.paperMode ? "☾ Ink" : "☀ Paper";
      renderBookReader();
    };
    $("btnToggleLab").onclick = () => setLabMode(!state.labMode);
    $("navStudio").onclick = () => setActiveView("studio");
    $("navDraft").onclick = () => setActiveView("draft");
    $("btnGoDraftQuick").onclick = () => setActiveView("draft");
    $("navNewStory").onclick = () => {
      setActiveView("studio");
      openDesigner(0);
    };
    $("draftTextarea").oninput = updateDraftWordCount;
    $("btnLoadSampleDraft").onclick = () => {
      $("draftTextarea").value = SAMPLE_UNFINISHED_DRAFT;
      updateDraftWordCount();
    };
    $("draftFileInput").onchange = async (e) => {
      const f = e.target.files?.[0];
      if (!f) return;
      $("draftTextarea").value = await f.text();
      updateDraftWordCount();
    };
    document.querySelectorAll("[data-draft-goal]").forEach((btn) => {
      btn.onclick = () => {
        state.draftGoalMode = btn.dataset.draftGoal;
        document.querySelectorAll("[data-draft-goal]").forEach((b) =>
          b.classList.toggle("selected", b.dataset.draftGoal === state.draftGoalMode)
        );
      };
    });
    $("btnExtractDraft").onclick = extractMyDraft;
    $("btnOpenAiBrain").onclick = openAiBrainModal;
    $("btnCloseAiBrain").onclick = closeAiBrainModal;
    $("aiBrainBackdrop").onclick = closeAiBrainModal;
    $("btnDraftChangeAi").onclick = openAiBrainModal;
    $("btnArchChangeAi").onclick = openAiBrainModal;
    $("btnStudioChangeAi").onclick = openAiBrainModal;
    $("btnLoadModels").onclick = () => loadModelsForProvider(state.ai.provider);
    $("aiProviderGrid").querySelectorAll("[data-ai-prov]").forEach((btn) => {
      btn.onclick = () => {
        state.ai.provider = btn.dataset.aiProv;
        const cached = state.ai.modelsByProvider[state.ai.provider] || [];
        state.ai.model = cached[0]?.id || "";
        renderAiBrainModal();
        if (!cached.length && (state.ai.provider === "ollama" || state.ai.keys[state.ai.provider] || state.providersData?.envKeys?.[state.ai.provider])) {
          loadModelsForProvider(state.ai.provider);
        }
      };
    });
    $("aiGlobalKeyInput").oninput = (e) => {
      const val = e.target.value.trim();
      state.ai.keys[state.ai.provider] = val;
      if (_keyDebounceTimer) clearTimeout(_keyDebounceTimer);
      if (val.length >= 24) {
        _keyDebounceTimer = setTimeout(() => loadModelsForProvider(state.ai.provider), 900);
      }
    };
    $("aiBudgetSelect").onchange = async (e) => {
      try {
        await apiPost("/api/ai/budget", { budgetUsd: Number(e.target.value), resetSpent: false });
      } catch (_) {}
    };
    $("btnResetBudget").onclick = async () => {
      try {
        await apiPost("/api/ai/budget", { budgetUsd: Number($("aiBudgetSelect").value || 2), resetSpent: true });
      } catch (_) {}
    };
    $("aiGlobalModelSelect").onchange = (e) => {
      state.ai.model = e.target.value;
      syncAiBadgesEverywhere();
    };
    $("btnSaveAiBrain").onclick = () => {
      const selVal = $("aiGlobalModelSelect").value;
      if (selVal) state.ai.model = selVal;
      // Default to Red-Team + Polish when using a big API model, Fast (1-Pass) when using local Ollama
      if ($("redteamModeSelect")) {
        $("redteamModeSelect").value = state.ai.provider === "ollama" ? "fast" : "redteam";
      }
      syncAiBadgesEverywhere();
      closeAiBrainModal();
    };
    setLabMode(false);
    updatePacingControls();
    $("btnTheorems").onclick = openTheorems;
    $("btnCloseModal").onclick = () => $("theoremModal").classList.add("hidden");
    $("modalBackdrop").onclick = () => $("theoremModal").classList.add("hidden");
    $("btnConjureWorld").onclick = conjureNewWorld;
    $("btnVerifyCustomLean").onclick = verifyCustomPlotInLean;
    $("btnCloseLeanModal").onclick = () => $("leanProofModal").classList.add("hidden");
    $("leanModalBackdrop").onclick = () => $("leanProofModal").classList.add("hidden");
    $("btnAskMe").onclick = () => openDesigner(0);
    $("btnFigureItOut").onclick = runFullAutoDesigner;
    $("btnCloseDesigner").onclick = closeDesigner;
    $("designerBackdrop").onclick = closeDesigner;
    $("btnDesignerBack").onclick = designerBack;
    $("btnDesignerNext").onclick = designerNext;
    $("btnDesignerAutoStep").onclick = designerAutoStep;
    $("btnDesignerAutoAll").onclick = runFullAutoDesigner;
    document.querySelectorAll(".prompt-chip").forEach((chip) => {
      chip.onclick = () => {
        $("architectPrompt").value = chip.dataset.prompt || "";
      };
    });

    const [worldsRes, theoremsRes, providersRes] = await Promise.all([
      apiGet("/api/worlds"),
      apiGet("/api/theorems"),
      apiGet("/api/story/providers"),
    ]);
    state.worlds = worldsRes.worlds || [];
    state.theoremsData = theoremsRes;
    state.providersData = providersRes;

    // Populate styles & detected Ollama models into unified AI Brain
    $("styleSelect").innerHTML = (providersRes.styles || [])
      .map((st) => `<option value="${st.id}">${st.name}</option>`)
      .join("");
    const oModels = (providersRes.ollamaModels || []).map((m) => ({ id: m, label: m }));
    state.ai.modelsByProvider.ollama = oModels;
    if (providersRes.envKeys?.gemini) {
      state.ai.provider = "gemini";
      loadModelsForProvider("gemini");
    } else if (providersRes.envKeys?.anthropic) {
      state.ai.provider = "anthropic";
      loadModelsForProvider("anthropic");
    } else if (providersRes.envKeys?.openai) {
      state.ai.provider = "openai";
      loadModelsForProvider("openai");
    } else if (oModels.length) {
      state.ai.provider = "ollama";
      state.ai.model = oModels[0].id;
    }
    syncAiBadgesEverywhere();
    if (providersRes.usage) updateUsageUI(providersRes.usage);
    if ($("redteamModeSelect")) {
      $("redteamModeSelect").value = state.ai.provider === "ollama" ? "fast" : "redteam";
    }
    updateProviderInputs();

    $("theoremBtnLabel").textContent = `${theoremsRes.theorems.length} Theorems · ${theoremsRes.sorryCount} sorrys`;
    if (state.worlds.length) {
      selectWorld(state.worlds[0].id);
    }
  }

  init().catch((err) => {
    $("solveStatus").textContent = `Startup failed: ${err.message}`;
  });
})();
