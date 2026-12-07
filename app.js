/**
 * Baseline Monitor — leaderboard + historical rate chart.
 * Chart.js via CDN. Default series: top 5 HYSA + T-Bill + VMFXX.
 *
 * X-axis is a real time scale. Missing calendar days take horizontal space
 * and do not get a connecting line (no flat “teleport” across outages).
 */

const RATES_URL = "data/rates.json";
const HISTORY_URL = "data/history.json";

const BENCHMARK_KEYS = new Set(["tbill_4week", "vmfxx"]);
const RANGE_DAYS = { "1M": 30, "3M": 90, "6M": 180, ALL: null };
/** Break the line when consecutive samples are more than this many days apart.
 *  (~1 missed day still connects; multi-week outages leave a visible hole.) */
const GAP_BREAK_DAYS = 3;
const DAY_MS = 24 * 60 * 60 * 1000;

const SERIES_COLORS = [
  "#f5a623",
  "#4ade80",
  "#38bdf8",
  "#a78bfa",
  "#f472b6",
  "#94a3b8",
  "#fbbf24",
  "#34d399",
];

const EXTRA_COLOR = "#e8eaf0";

let chart = null;
let history = [];
let rates = [];
let nameByKey = {};
let baseKeys = [];
let extraKey = null;
let highlightKey = null;
let activeRange = "ALL";

function isHysa(key) {
  return !BENCHMARK_KEYS.has(key);
}

function pickBaseKeys(rateList) {
  const topHysa = rateList
    .filter((r) => isHysa(r.key))
    .slice(0, 5)
    .map((r) => r.key);

  const benchmarks = ["tbill_4week", "vmfxx"].filter((k) =>
    rateList.some((r) => r.key === k)
  );

  return [...topHysa, ...benchmarks];
}

function parseDay(isoDate) {
  return new Date(isoDate + "T00:00:00");
}

function filterHistoryByRange(entries, range) {
  const days = RANGE_DAYS[range];
  if (!days || entries.length === 0) return entries;

  const last = parseDay(entries[entries.length - 1].date);
  const cutoff = new Date(last);
  cutoff.setDate(cutoff.getDate() - days + 1);

  return entries.filter((e) => parseDay(e.date) >= cutoff);
}

function seriesColor(key, index) {
  if (key === extraKey) return EXTRA_COLOR;
  if (BENCHMARK_KEYS.has(key)) {
    return key === "tbill_4week" ? "#94a3b8" : "#64748b";
  }
  return SERIES_COLORS[index % SERIES_COLORS.length];
}

/**
 * Build {x,y} points on a real timeline. Insert a null after a long gap so
 * Chart.js does not draw a line across missing months.
 */
function buildSeriesPoints(filtered, key) {
  const points = [];
  let prevMs = null;

  for (const entry of filtered) {
    const ms = parseDay(entry.date).getTime();
    const value = entry.rates[key];
    const y = value == null ? null : value;

    if (prevMs != null) {
      const gapDays = (ms - prevMs) / DAY_MS;
      if (gapDays > GAP_BREAK_DAYS) {
        // Null sentinel breaks the stroke; x stays on the timeline.
        points.push({ x: prevMs + DAY_MS, y: null });
      }
    }

    points.push({ x: ms, y });
    prevMs = ms;
  }

  return points;
}

function gapTooLarge(ctx) {
  const x0 = ctx.p0?.parsed?.x;
  const x1 = ctx.p1?.parsed?.x;
  if (x0 == null || x1 == null) return true;
  return Math.abs(x1 - x0) / DAY_MS > GAP_BREAK_DAYS;
}

/** True at the ends of a contiguous run (incl. a lone sample after an outage). */
function isRunEndpoint(data, index) {
  const curr = data[index];
  if (curr == null || curr.y == null) return false;
  const prev = data[index - 1];
  const next = data[index + 1];
  const prevMissing = prev == null || prev.y == null;
  const nextMissing = next == null || next.y == null;
  return prevMissing || nextMissing;
}

function buildDatasets(filtered) {
  const keys = extraKey && !baseKeys.includes(extraKey)
    ? [...baseKeys, extraKey]
    : [...baseKeys];

  return keys.map((key, i) => {
    const color = seriesColor(key, i);
    const isHighlight = highlightKey === key;
    const isExtra = key === extraKey;
    // Line width in px; endpoint squares use radius = half of this so they match the stroke.
    const lineWidth = isHighlight ? 4.5 : isExtra ? 4 : 3.5;

    return {
      label: nameByKey[key] || key,
      key,
      data: buildSeriesPoints(filtered, key),
      borderColor: color,
      backgroundColor: color,
      borderWidth: lineWidth,
      // Dense runs: pure stroke only (no mid-line markers). Cap/isolate ends with a
      // square the same width as the stroke so lone post-gap samples stay visible.
      borderCapStyle: "butt",
      borderJoinStyle: "miter",
      pointStyle: "rect",
      pointBorderWidth: 0,
      pointBackgroundColor: color,
      pointRadius: (ctx) =>
        isRunEndpoint(ctx.dataset.data, ctx.dataIndex) ? lineWidth / 2 : 0,
      pointHoverRadius: (ctx) =>
        isRunEndpoint(ctx.dataset.data, ctx.dataIndex) ? lineWidth / 2 + 1.5 : 4,
      tension: 0,
      spanGaps: false,
      segment: {
        borderColor: (ctx) => (gapTooLarge(ctx) ? "transparent" : undefined),
        borderDash: (ctx) => (gapTooLarge(ctx) ? [0, 1000] : undefined),
      },
    };
  });
}

function updateChart() {
  if (!chart) return;

  const filtered = filterHistoryByRange(history, activeRange);
  chart.data.labels = undefined;
  chart.data.datasets = buildDatasets(filtered);
  chart.update();
  syncRowHighlight();
}

function initChart(canvas) {
  const filtered = filterHistoryByRange(history, activeRange);
  const ctx = canvas.getContext("2d");

  chart = new Chart(ctx, {
    type: "line",
    data: {
      datasets: buildDatasets(filtered),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      parsing: false,
      interaction: {
        mode: "nearest",
        intersect: false,
      },
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          mode: "nearest",
          intersect: false,
          backgroundColor: "#1a1d27",
          borderColor: "#2a2d3a",
          borderWidth: 1,
          titleFont: { family: "'DM Mono', monospace", size: 11 },
          bodyFont: { family: "'Inter', system-ui, sans-serif", size: 12 },
          titleColor: "#a8adc0",
          bodyColor: "#e8eaf0",
          padding: 10,
          displayColors: true,
          filter: (item) => item.parsed.y != null,
          callbacks: {
            title(items) {
              const x = items[0]?.parsed?.x;
              if (x == null) return "";
              const d = new Date(x);
              return d.toLocaleDateString("en-US", {
                month: "short",
                day: "numeric",
                year: "numeric",
              });
            },
            label(ctx) {
              const v = ctx.parsed.y;
              if (v == null) return null;
              return `${ctx.dataset.label}: ${v.toFixed(2)}%`;
            },
          },
        },
      },
      scales: {
        x: {
          type: "time",
          time: {
            unit: "day",
            tooltipFormat: "MMM d, yyyy",
            displayFormats: {
              day: "M/d",
              week: "M/d",
              month: "MMM yyyy",
            },
          },
          ticks: {
            color: "#a8adc0",
            font: { family: "'DM Mono', monospace", size: 10 },
            maxRotation: 0,
            autoSkip: true,
            maxTicksLimit: 8,
          },
          grid: { color: "rgba(42,45,58,.6)" },
          border: { color: "#2a2d3a" },
        },
        y: {
          ticks: {
            color: "#a8adc0",
            font: { family: "'DM Mono', monospace", size: 10 },
            callback(value) {
              return `${Number(value).toFixed(2)}%`;
            },
          },
          grid: { color: "rgba(42,45,58,.6)" },
          border: { color: "#2a2d3a" },
        },
      },
    },
  });
}

function setHighlight(key) {
  highlightKey = highlightKey === key ? null : key;
  updateChart();
}

function onRowClick(key) {
  if (baseKeys.includes(key)) {
    setHighlight(key);
    return;
  }

  if (key === extraKey) {
    extraKey = null;
    highlightKey = null;
    updateChart();
    return;
  }

  // One extra slot: replace previous extra
  extraKey = key;
  highlightKey = key;
  updateChart();
}

function syncRowHighlight() {
  document.querySelectorAll(".row[data-key]").forEach((row) => {
    const key = row.dataset.key;
    const active =
      highlightKey === key || (extraKey === key && highlightKey === key);
    row.classList.toggle("is-chart-active", active || extraKey === key);
    row.classList.toggle("is-highlighted", highlightKey === key);
  });
}

function renderLeaderboard(updated, rateList) {
  const board = document.getElementById("board");
  const maxRate = rateList[0]?.rate ?? 1;

  board.innerHTML = rateList
    .map(
      (item, i) => `
    <div class="row" data-rank="${i + 1}" data-key="${item.key}" role="button" tabindex="0" title="Show on chart">
      <span class="rank">${i + 1}</span>
      <div class="bar-track">
        <div class="bar-fill" data-target="${((item.rate / maxRate) * 100).toFixed(2)}">
          <a class="bar-label" href="${item.url}" target="_blank" rel="noopener" onclick="event.stopPropagation()">
            ${item.name}
          </a>
        </div>
      </div>
      <span class="rate-num">${item.rate.toFixed(2)}%</span>
    </div>`
    )
    .join("");

  document.getElementById("updated").textContent = `as of ${updated}`;

  board.querySelectorAll(".row").forEach((row) => {
    row.addEventListener("click", () => onRowClick(row.dataset.key));
    row.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        onRowClick(row.dataset.key);
      }
    });
  });

  requestAnimationFrame(() => {
    board.querySelectorAll(".bar-fill").forEach((el) => {
      el.style.width = el.dataset.target + "%";
    });
  });

  syncRowHighlight();
}

function wireRangeButtons() {
  document.querySelectorAll("[data-range]").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeRange = btn.dataset.range;
      document.querySelectorAll("[data-range]").forEach((b) => {
        b.classList.toggle("is-active", b.dataset.range === activeRange);
      });
      updateChart();
    });
  });
}

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} loading ${url}`);
  return res.json();
}

async function main() {
  const page = document.getElementById("page");
  const status = document.getElementById("status");

  try {
    const [ratesData, historyData] = await Promise.all([
      loadJson(RATES_URL),
      loadJson(HISTORY_URL),
    ]);

    rates = ratesData.rates;
    history = historyData;
    nameByKey = Object.fromEntries(rates.map((r) => [r.key, r.name]));
    baseKeys = pickBaseKeys(rates);

    status.hidden = true;
    page.hidden = false;

    renderLeaderboard(ratesData.updated, rates);
    initChart(document.getElementById("history-chart"));
    wireRangeButtons();
  } catch (err) {
    status.textContent = `Could not load data. Try refreshing.\n${err.message}`;
    status.classList.add("is-error");
  }
}

main();
