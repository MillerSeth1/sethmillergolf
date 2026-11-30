(function () {
  const STATUS_LABEL = {
    waitlisted: "Waitlisted",
    registered: "Registered",
    "not-entered": "Not yet entered",
    full: "Field full",
  };

  const list = document.getElementById("schedule-list");
  const kpis = document.getElementById("schedule-kpis");
  if (!list) return;

  const donateUrl = (document.querySelector("[data-donate]") || {}).href || "https://donate.stripe.com/dRm6oA3Uz8Kz8D2f3i9k40o";

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatDate(iso) {
    const parts = String(iso || "").split("-").map(Number);
    if (parts.length !== 3 || parts.some((n) => !n && n !== 0)) return escapeHtml(iso);
    const [y, m, d] = parts;
    const dt = new Date(y, m - 1, d);
    return dt.toLocaleDateString("en-US", {
      weekday: "short",
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  }

  function formatCost(n, note) {
    const num = Number(n);
    if (!Number.isFinite(num)) return "";
    const cents = Math.round(num * 100);
    const body = cents % 100 === 0 ? "$" + (cents / 100).toFixed(0) : "$" + (cents / 100).toFixed(2);
    const extra = String(note || "").trim();
    if (!extra) return { text: body, html: escapeHtml(body) };
    return {
      text: body + " " + extra,
      html: escapeHtml(body) + " <small>" + escapeHtml(extra) + "</small>",
    };
  }

  function render(data) {
    const events = Array.isArray(data.events) ? data.events : [];
    if (!events.length) {
      list.innerHTML = '<p class="log-quiet">No events are listed yet.</p>';
      return;
    }

    const counts = { total: events.length, registered: 0, waitlisted: 0, open: 0 };
    events.forEach((ev) => {
      if (ev.status === "registered") counts.registered += 1;
      if (ev.status === "waitlisted") counts.waitlisted += 1;
      if (!ev.sponsored && ev.status !== "full") counts.open += 1;
    });
    if (kpis) {
      kpis.hidden = false;
      kpis.querySelectorAll("[data-kpi]").forEach((el) => {
        const key = el.getAttribute("data-kpi");
        if (key && key in counts) el.textContent = String(counts[key]);
      });
    }

    list.innerHTML = events
      .map((ev) => {
        const status = ev.status && STATUS_LABEL[ev.status] ? ev.status : "not-entered";
        const statusLabel = STATUS_LABEL[status];
        const sponsored = !!ev.sponsored;
        const cost = formatCost(ev.cost, ev.costNote);
        const label = String(ev.sponsorLabel || "").trim() || "Anonymous supporter";
        const classes = ["tourney", "is-" + status];
        if (sponsored) classes.push("is-sponsored");
        let action;
        if (status === "full" && !sponsored) {
          action = '<p class="tourney-sponsor-label">Field is full. Not open for sponsorship.</p>';
        } else if (sponsored) {
          action =
            '<p class="tourney-sponsored">Sponsored, thank you</p>' +
            '<p class="tourney-sponsor-label">' + escapeHtml(label) + "</p>";
        } else {
          const btnText = "Sponsor this tournament · " + cost.text;
          const href = String(ev.paymentLink || "").trim();
          if (href) {
            action =
              '<a class="btn btn-primary" href="' +
              escapeHtml(href) +
              '" rel="noopener noreferrer">' +
              escapeHtml(btnText) +
              "</a>";
          } else {
            action = '<p class="tourney-sponsor-label">Checkout is not available yet.</p>';
          }
        }
        return (
          '<article class="' + classes.join(" ") + '" data-event="' + escapeHtml(ev.id || "") + '">' +
          '<p class="tourney-date">' + escapeHtml(formatDate(ev.date)) + "</p>" +
          '<div class="tourney-event">' +
          '<p class="tourney-course">' + escapeHtml(ev.course) + "</p>" +
          '<p class="tourney-city">' + escapeHtml(ev.city) + "</p>" +
          "</div>" +
          '<span class="tourney-status is-' + status + '">' + escapeHtml(statusLabel) + "</span>" +
          '<p class="tourney-cost">' + cost.html + "</p>" +
          '<div class="tourney-action">' + action + "</div>" +
          "</article>"
        );
      })
      .join("");
  }

  fetch("tournaments.json?v=2")
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error("Could not load schedule"))))
    .then(render)
    .catch(() => {
      list.innerHTML = '<p class="schedule-error">The schedule could not be loaded right now. Please refresh, or email seth@sethmillergolf.com.</p>';
    });
})();
