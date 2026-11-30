(() => {
  const $ = (id) => document.getElementById(id);
  const names = {
    erm: "Original ERM",
    dfr: "Balanced DFR",
    weighted: "Weighted control",
    adaptive: "Adaptive weighting",
  };
  const colors = {
    erm: "var(--erm)",
    dfr: "var(--dfr)",
    weighted: "var(--weighted)",
    adaptive: "var(--adaptive)",
  };
  const groups = [
    "Landbird / land",
    "Landbird / water",
    "Waterbird / land",
    "Waterbird / water",
  ];
  const presets = [5, 25, 50, 75, 95];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let data,
    request,
    method = "dfr",
    repeat = -1,
    group = -1,
    filter = "changed",
    page = 0,
    correlation = 95;
  let candidateKind = "adaptive";
  let timer = null,
    playing = false,
    tourIndex = -1;
  const editing = () => $("ui-content")?.isContentEditable;
  const pct = (value) => (value * 100).toFixed(2) + "%";
  const label = (y) => (y ? "Waterbird" : "Landbird");
  const button = (text, factor, value, selected) =>
    `<button data-factor="${factor}" data-value="${value}" aria-pressed="${selected}">${text}</button>`;
  const table = (headers, rows, caption) =>
    `<table><caption>${caption}</caption><thead><tr>${headers.map((h) => `<th scope="col">${h}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
  function rows() {
    return repeat < 0 ? data.records : [data.records[repeat]];
  }
  function metric(key, field) {
    return (
      rows().reduce((sum, row) => sum + row.methods[key].metrics[field], 0) /
      rows().length
    );
  }
  function groupAccuracy(key) {
    return [0, 1, 2, 3].map(
      (g) =>
        rows().reduce(
          (sum, row) => sum + row.methods[key].metrics.group_accuracy[g],
          0,
        ) / rows().length,
    );
  }
  function scenario(key, r) {
    const total = data.train_group_counts.reduce((a, b) => a + b, 0);
    const prior = [
      (data.train_group_counts[0] + data.train_group_counts[1]) / total,
      (data.train_group_counts[2] + data.train_group_counts[3]) / total,
    ];
    const accuracy = groupAccuracy(key);
    return accuracy.reduce(
      (sum, value, g) =>
        sum +
        prior[Math.floor(g / 2)] *
          (Math.floor(g / 2) === g % 2 ? r : 1 - r) *
          value,
      0,
    );
  }
  function chart(content, title, height = 300) {
    return `<div class="chart-scroll" tabindex="0" role="region" aria-label="${title}; horizontal scrolling on small screens"><svg class="chart" viewBox="0 0 760 ${height}" role="img" aria-label="${title}">${content}</svg></div>`;
  }
  function axis(height = 230, offset = 220, length = 490) {
    return [60, 70, 80, 90, 100]
      .map((n) => {
        const x = offset + ((n - 60) / 40) * length;
        return `<path d="M${x} 30V${height}" class="grid"/><text x="${x}" y="${height + 28}" text-anchor="middle">${n}%</text>`;
      })
      .join("");
  }
  function stop(message) {
    if (timer !== null) clearTimeout(timer);
    timer = null;
    playing = false;
    if ($("tour"))
      $("tour").textContent =
        tourIndex < 0
          ? "Play five scenarios"
          : tourIndex >= 4
            ? "Replay five scenarios"
            : "Resume scenarios";
    if (message && $("tour-status")) $("tour-status").textContent = message;
  }
  function bird(g) {
    return `<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M7 34q15-23 34-10q9-14 17-5l5 5-10 4q-6 21-30 15L5 43l8-9z"/><path d="M6 55q7-6 14 0t14 0t14 0t14 0" fill="none" stroke="currentColor" stroke-width="${g % 2 ? 2 : 0}"/></svg>`;
  }
  function renderGroups() {
    $("methods").innerHTML = Object.keys(names)
      .map((key) => button(names[key], "method", key, method === key))
      .join("");
    $("repeats").innerHTML =
      button("Mean of five", "repeat", -1, repeat < 0) +
      data.records
        .map((row, i) => button(String(row.seed), "repeat", i, repeat === i))
        .join("");
    $("quadrants").innerHTML = groupAccuracy(method)
      .map(
        (value, g) =>
          `<button class="quadrant" data-factor="group" data-value="${g}" aria-pressed="${group === g}">${bird(g)}<span><span class="group-name">${groups[g]}</span><strong>${pct(value)}</strong><span class="small">${data.test_group_counts[g].toLocaleString()} retained test images</span><span class="accuracy-track" aria-hidden="true"><i style="width:${value * 100}%"></i></span></span></button>`,
      )
      .join("");
    $("worst-value").textContent = pct(metric(method, "worst"));
    $("worst-label").textContent =
      repeat < 0
        ? "mean of five worst-group accuracies"
        : "worst-group accuracy";
    $("adjusted-value").textContent = pct(metric(method, "adjusted"));
    $("result-note").textContent =
      "Adaptive weighting missed its fixed improvement target. Balanced DFR is the stronger procedure in this study.";
    const x = (value) => 220 + ((value - 0.6) / 0.4) * 490;
    let figure = axis(235);
    const comparison = Object.keys(names).map((key, i) => {
      const y = 60 + i * 48,
        worst = metric(key, "worst"),
        adjusted = metric(key, "adjusted");
      figure += `<text x="8" y="${y + 5}">${names[key]}</text><path d="M${x(worst)} ${y}H${x(adjusted)}" stroke="${colors[key]}" stroke-width="3"/><circle cx="${x(worst)}" cy="${y}" r="6" fill="${colors[key]}"/><circle cx="${x(adjusted)}" cy="${y}" r="6" fill="var(--surface)" stroke="${colors[key]}" stroke-width="2"/>`;
      return [
        names[key],
        pct(worst),
        pct(adjusted),
        pct(metric(key, "uniform")),
      ];
    });
    figure +=
      '<text x="220" y="290">Filled: worst group · Open: adjusted average</text>';
    $("comparison-chart").innerHTML = chart(
      figure,
      "Method accuracy comparison",
      310,
    );
    $("comparison-table").innerHTML = table(
      ["Method", "Worst group", "Adjusted", "Unweighted test"],
      comparison,
      "Accuracy for the selected repeat view",
    );
  }
  function renderMixture() {
    if (!data) return;
    $("correlation").disabled = false;
    $("tour-reset").disabled = false;
    $("correlation").value = correlation;
    $("correlation-value").textContent = correlation + "%";
    $("presets").innerHTML = presets
      .map((p) => button(p + "%", "correlation", p, correlation === p))
      .join("");
    const px = (r) => 90 + ((r - 0.05) / 0.9) * 620,
      py = (value) => 235 - ((value - 0.8) / 0.2) * 195;
    let figure = [80, 85, 90, 95, 100]
      .map(
        (n) =>
          `<path d="M90 ${py(n / 100)}H710" class="grid"/><text x="74" y="${py(n / 100) + 5}" text-anchor="end">${n}%</text>`,
      )
      .join("");
    figure += presets
      .map(
        (p) =>
          `<text x="${px(p / 100)}" y="266" text-anchor="middle">${p}%</text>`,
      )
      .join("");
    Object.keys(names).forEach((key, i) => {
      figure += `<path d="${presets.map((p, j) => (j ? "L" : "M") + px(p / 100) + " " + py(scenario(key, p / 100))).join(" ")}" class="series" stroke="${colors[key]}" stroke-dasharray="${i === 0 ? "3 5" : i === 2 ? "10 5" : i === 3 ? "2 3" : "none"}"/>`;
      figure += `<circle cx="${px(correlation / 100)}" cy="${py(scenario(key, correlation / 100))}" r="5" fill="${colors[key]}"/>`;
    });
    figure += `<path d="M${px(correlation / 100)} 30V235" class="scenario-cursor"/><text x="90" y="300">Assumed matching background probability</text>`;
    $("mixture-chart").innerHTML = chart(
      figure,
      "Scenario accuracy across background correlations",
      320,
    );
    $("mixture-values").innerHTML = Object.keys(names)
      .map(
        (key, i) =>
          `<p><span class="series-label"><svg viewBox="0 0 40 16" aria-hidden="true"><path d="M0 8H40" stroke="${colors[key]}" stroke-width="3" stroke-dasharray="${i === 0 ? "3 5" : i === 2 ? "10 5" : i === 3 ? "2 3" : "none"}"/></svg>${names[key]}</span><strong>${pct(scenario(key, correlation / 100))}</strong></p>`,
      )
      .join("");
    $("tour").disabled = reduced.matches;
    if (reduced.matches)
      $("tour-status").textContent =
        "Reduced motion: choose a scenario or move the slider. Automatic touring is disabled.";
  }
  function renderRepeats() {
    const x = (n) => 220 + ((n - 0.6) / 0.4) * 490;
    let figure = axis(235);
    Object.keys(names).forEach((key, i) => {
      const y = 60 + i * 48;
      figure += `<text x="8" y="${y + 5}">${names[key]}</text>`;
      data.records.forEach(
        (row, j) =>
          (figure += `<circle cx="${x(row.methods[key].metrics.worst)}" cy="${y + (j - 2) * 6}" r="4.5" fill="${colors[key]}"/>`),
      );
    });
    figure +=
      '<text x="220" y="290">One dot per fixed head-selection seed</text>';
    $("repeat-chart").innerHTML = chart(
      figure,
      "All five worst-group accuracy repeats",
      310,
    );
    $("repeat-table").innerHTML = table(
      ["Seed", ...Object.values(names)],
      data.records.map((row) => [
        row.seed,
        ...Object.keys(names).map((key) => pct(row.methods[key].metrics.worst)),
      ]),
      "Worst-group accuracy for every fixed repeat",
    );
  }
  function renderCandidates() {
    const record = data.records[repeat < 0 ? 0 : repeat];
    const key =
      candidateKind === "adaptive"
        ? "adaptive_candidates"
        : "control_candidates";
    const selected = record.methods[candidateKind].selected;
    $("candidate-note").textContent =
      "Seed " +
      record.seed +
      ": both weighted procedures see the same fit/tune rows and 35 candidates. Native DFR uses seven C values. Its selected C is " +
      record.native_c +
      ".";
    $("candidate-methods").innerHTML =
      button(
        "Weighted control",
        "candidate",
        "weighted",
        candidateKind === "weighted",
      ) +
      button(
        "Adaptive weighting",
        "candidate",
        "adaptive",
        candidateKind === "adaptive",
      );
    $("candidate-choice").textContent =
      "Selected: " +
      (selected || "native DFR fallback") +
      ". Minimum allowed adjusted tuning accuracy: " +
      pct(record.validation_floor - 0.02) +
      ".";
    const list = record.candidates[key].map((row) => [
      row.id,
      row.c,
      candidateKind === "adaptive" ? "Step " + row.steps : "Power " + row.power,
      pct(row.metrics.worst),
      pct(row.metrics.adjusted),
      row.id === selected
        ? "Selected"
        : row.metrics.adjusted >= record.validation_floor - 0.02
          ? "Eligible"
          : "Below constraint",
    ]);
    $("candidate-table").innerHTML = table(
      [
        "Candidate",
        "C",
        "Configuration",
        "Tuning worst group",
        "Tuning adjusted",
        "Selection",
      ],
      list,
      "All 35 retained validation candidates for seed " + record.seed,
    );
  }
  function renderPairs() {
    const record = data.records[repeat < 0 ? 0 : repeat];
    $("pair-repeat-note").textContent =
      repeat < 0
        ? "Paired rows use seed " +
          record.seed +
          ". Choose another repeat above to inspect it."
        : "Paired rows use selected seed " + record.seed + ".";
    $("pair-groups").innerHTML =
      button("All groups", "group", -1, group < 0) +
      groups.map((name, g) => button(name, "group", g, group === g)).join("");
    const filters = {
      all: "All rows",
      changed: "Different predictions",
      lost: "DFR right, adaptive wrong",
      gained: "Adaptive right, DFR wrong",
    };
    $("pair-filters").innerHTML = Object.entries(filters)
      .map(([key, name]) => button(name, "filter", key, filter === key))
      .join("");
    const a = record.methods.dfr.predictions,
      b = record.methods.adaptive.predictions;
    const ids = data.test_ids
      .map((_, i) => i)
      .filter(
        (i) =>
          (group < 0 || data.test_g[i] === group) &&
          (filter === "all" ||
            (filter === "changed" && a[i] !== b[i]) ||
            (filter === "lost" &&
              a[i] === data.test_y[i] &&
              b[i] !== data.test_y[i]) ||
            (filter === "gained" &&
              b[i] === data.test_y[i] &&
              a[i] !== data.test_y[i])),
      );
    const pages = Math.max(1, Math.ceil(ids.length / 10));
    page = Math.max(0, Math.min(page, pages - 1));
    $("pair-count").textContent = ids.length
      ? ids.length.toLocaleString() + " rows match these filters."
      : "No rows match these filters.";
    $("pair-table").innerHTML = table(
      ["Dataset row", "Group", "True label", "DFR", "Adaptive"],
      ids
        .slice(page * 10, page * 10 + 10)
        .map((i) => [
          data.test_ids[i],
          groups[data.test_g[i]],
          label(data.test_y[i]),
          label(a[i]),
          label(b[i]),
        ]),
      "Saved test predictions; no image data",
    );
    $("page-status").textContent = "Page " + (page + 1) + " of " + pages;
    $("previous").disabled = page === 0;
    $("next").disabled = page >= pages - 1;
  }
  function render() {
    if (!data || editing()) return;
    renderGroups();
    renderMixture();
    renderRepeats();
    renderPairs();
    renderCandidates();
  }
  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    const control = $("theme-toggle");
    if (control) {
      control.textContent = theme === "dark" ? "Light theme" : "Dark theme";
      control.setAttribute(
        "aria-label",
        "Switch to " + (theme === "dark" ? "light" : "dark") + " theme",
      );
    }
    try {
      localStorage.setItem("robustness-theme", theme);
    } catch {}
  }
  function tick() {
    if (editing() || reduced.matches || document.hidden) {
      stop("Scenario tour paused.");
      return;
    }
    if (tourIndex >= 4) {
      stop("All five scenarios shown.");
      return;
    }
    tourIndex++;
    correlation = presets[tourIndex];
    renderMixture();
    $("tour-status").textContent =
      "Scenario " +
      (tourIndex + 1) +
      " of 5: " +
      correlation +
      "% matching backgrounds.";
    timer = setTimeout(tick, 1500);
  }
  function bind() {
    $("correlation").oninput = (event) => {
      if (editing()) return;
      stop();
      tourIndex = -1;
      correlation = Number(event.target.value);
      renderMixture();
    };
    $("tour").onclick = () => {
      if (!data || editing() || reduced.matches) return;
      if (playing) {
        stop("Scenario tour paused.");
        return;
      }
      if (tourIndex >= 4) tourIndex = -1;
      playing = true;
      $("tour").textContent = "Pause scenarios";
      tick();
    };
    $("tour-reset").onclick = () => {
      if (editing()) return;
      stop("Move the slider or choose a scenario.");
      tourIndex = -1;
      correlation = 95;
      renderMixture();
      $("tour").textContent = "Play five scenarios";
    };
    $("theme-toggle").onclick = () =>
      applyTheme(
        document.documentElement.dataset.theme === "dark" ? "light" : "dark",
      );
    $("retry").onclick = load;
    $("previous").onclick = () => {
      if (editing()) return;
      page--;
      renderPairs();
    };
    $("next").onclick = () => {
      if (editing()) return;
      page++;
      renderPairs();
    };
  }
  async function load() {
    if (request) return request;
    $("loading").hidden = false;
    $("load-error").hidden = true;
    request = (async () => {
      try {
        const response = await fetch("data.json");
        if (!response.ok) throw Error("Results returned " + response.status);
        const value = await response.json();
        if (
          value.schema !== "robustness-quadrants-web-v1" ||
          value.records.length !== 5 ||
          value.test_ids.length !== 5794
        )
          throw Error("Unexpected result schema");
        for (const row of value.records)
          for (const key of Object.keys(names))
            if (row.methods[key].predictions.length !== 5794)
              throw Error("Incomplete predictions");
        data = value;
        $("loading").hidden = true;
        $("loaded").hidden = false;
        render();
      } catch (error) {
        $("loading").hidden = true;
        $("load-error").hidden = false;
        $("loaded").hidden = true;
      } finally {
        request = null;
      }
    })();
    return request;
  }
  document.addEventListener("click", (event) => {
    const control = event.target.closest("[data-factor]");
    if (!control || editing() || !data) return;
    stop();
    const factor = control.dataset.factor,
      value = control.dataset.value;
    if (factor === "candidate") {
      candidateKind = value;
      renderCandidates();
    }
    if (factor === "method") {
      method = value;
      renderGroups();
    }
    if (factor === "repeat") {
      repeat = Number(value);
      page = 0;
      render();
    }
    if (factor === "group") {
      group = Number(value);
      page = 0;
      renderGroups();
      renderPairs();
      if (control.classList.contains("quadrant")) {
        $("pairs-title").focus({ preventScroll: true });
        $("pairs-title").scrollIntoView({
          behavior: reduced.matches ? "instant" : "smooth",
          block: "start",
        });
      }
    }
    if (factor === "filter") {
      filter = value;
      page = 0;
      renderPairs();
    }
    if (factor === "correlation") {
      tourIndex = -1;
      correlation = Number(value);
      renderMixture();
    }
    $("selection-status").textContent =
      names[method] +
      ", " +
      (repeat < 0
        ? "mean of five repeats"
        : "seed " + data.records[repeat].seed) +
      ", worst-group accuracy " +
      pct(metric(method, "worst")) +
      ".";
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && playing)
      stop("Scenario tour paused while the page is hidden.");
  });
  document.addEventListener("ui-content-restored", () => {
    stop();
    bind();
    render();
    applyTheme(document.documentElement.dataset.theme || "light");
  });
  reduced.addEventListener("change", () => {
    if (reduced.matches) stop();
    renderMixture();
  });
  const scale = () =>
    (document.body.dataset.largeType = String(
      Number(
        getComputedStyle(document.documentElement).getPropertyValue(
          "--font-scale",
        ),
      ) > 1.2,
    ));
  new MutationObserver(scale).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["style"],
  });
  let theme = "light";
  try {
    if (localStorage.getItem("robustness-theme") === "dark") theme = "dark";
  } catch {}
  bind();
  applyTheme(theme);
  scale();
  load();
})();
