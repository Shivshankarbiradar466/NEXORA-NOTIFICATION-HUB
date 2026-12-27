document.addEventListener("DOMContentLoaded", () => {
  // Alert dismiss timer
  document.querySelectorAll(".app-alert").forEach(el => {
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transition = "opacity .4s";
      setTimeout(() => el.remove(), 450);
    }, 6000);
  });

  // Mobile navigation drawer toggle
  const sidebar = document.getElementById("nxSidebar");
  const menu = document.getElementById("nxMobileMenu");
  if (menu && sidebar) {
    menu.addEventListener("click", () => sidebar.classList.toggle("open"));
  }

  // Global search input enter key handler
  const globalSearch = document.getElementById("globalSearch");
  if (globalSearch) {
    globalSearch.addEventListener("keydown", event => {
      if (event.key === "Enter") {
        event.preventDefault();
        const value = globalSearch.value.trim();
        const target = new URL(globalSearch.dataset.searchUrl || "/dashboard", window.location.origin);
        if (value) target.searchParams.set("q", value);
        else target.searchParams.delete("q");
        window.location.assign(target.toString() + "#recent-emails");
      }
    });
  }

  // ============================================================
  // Dynamic Greeting based on current local time
  // Good Morning (05:00 - 11:59), Good Afternoon (12:00 - 16:59), Good Evening (17:00 - 04:59)
  // ============================================================
  function updateDynamicGreetings() {
    const hour = new Date().getHours();
    let greeting = "Good Evening";
    if (hour >= 5 && hour < 12) {
      greeting = "Good Morning";
    } else if (hour >= 12 && hour < 17) {
      greeting = "Good Afternoon";
    } else {
      greeting = "Good Evening";
    }

    document.querySelectorAll(".nx-dynamic-greeting").forEach(el => {
      el.textContent = greeting;
    });
  }
  updateDynamicGreetings();

  // Set real-time date in Telemetry badge if present
  const telemDateEl = document.getElementById("nxCurrentDate");
  if (telemDateEl) {
    const now = new Date();
    const options = { month: 'short', day: 'numeric', year: 'numeric', weekday: 'long' };
    telemDateEl.textContent = now.toLocaleDateString('en-US', options).replace(/,/g, ' ·');
  }

  // ============================================================
  // Theme Switching: Classic Dark vs Frosted Glass
  // ============================================================
  const THEME_KEY = "nexora_theme";
  const themeToggleBtn = document.getElementById("themeToggleBtn");

  function applyTheme(theme) {
    if (theme === "glass" || theme === "solar-glass") {
      document.documentElement.classList.add("theme-glass");
      document.body.classList.add("theme-glass");
      document.documentElement.classList.remove("theme-solar-glass");
      document.body.classList.remove("theme-solar-glass");
    } else {
      document.documentElement.classList.remove("theme-glass");
      document.body.classList.remove("theme-glass");
      document.documentElement.classList.remove("theme-solar-glass");
      document.body.classList.remove("theme-solar-glass");
    }
  }

  // Initialize theme from storage
  let currentTheme = localStorage.getItem(THEME_KEY);
  if (currentTheme === "solar-glass" || currentTheme === "glass") {
    currentTheme = "glass";
  } else {
    currentTheme = "classic-dark";
  }
  applyTheme(currentTheme);

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener("click", () => {
      currentTheme = (currentTheme === "glass") ? "classic-dark" : "glass";
      localStorage.setItem(THEME_KEY, currentTheme);
      applyTheme(currentTheme);
    });
  }

  // ============================================================
  // Continuous Gmail Auto-Monitoring: Real-time Live Poller
  // Automatically detects incoming unread emails and adds them
  // to the dashboard dynamically without clicking "Scan Gmail".
  // ============================================================
  const emailListContainer = document.getElementById("nxEmailListContainer");
  if (emailListContainer) {
    let latestEmailId = parseInt(emailListContainer.dataset.latestId, 10) || 0;
    const isMonitoring = emailListContainer.dataset.monitoringEnabled === "1";
    const activeView = (emailListContainer.dataset.view || "recent").toLowerCase();
    const supportsLiveInsert = ["recent", "all", "inbox"].includes(activeView);
    let isPolling = false;

    function escapeHtml(str) {
      const div = document.createElement("div");
      div.textContent = str || "";
      return div.innerHTML;
    }

    function showLiveToast(email) {
      let container = document.querySelector(".nx-live-toast-container");
      if (!container) {
        container = document.createElement("div");
        container.className = "nx-live-toast-container";
        document.body.appendChild(container);
      }

      const toast = document.createElement("div");
      toast.className = "nx-live-toast";
      toast.innerHTML = `
        <div class="nx-live-toast-title">
          <span class="nx-pulsing-circle"></span> New Email Auto-Scanned
        </div>
        <div class="nx-live-toast-sender">${escapeHtml(email.sender || 'Unknown sender')}</div>
        <div class="nx-live-toast-sub">${escapeHtml(email.subject || '(No subject)')}</div>
      `;

      toast.addEventListener("click", () => {
        if (email.view_url) {
          window.location.assign(email.view_url);
        }
      });

      container.appendChild(toast);

      setTimeout(() => {
        toast.classList.add("is-fading");
        setTimeout(() => toast.remove(), 350);
      }, 7000);
    }

    function createEmailRowElement(email) {
      const article = document.createElement("article");
      article.id = `email-${email.id}`;
      article.className = "nx-email-row is-unread is-new-incoming";
      article.dataset.emailId = email.id;
      article.dataset.search = `${(email.sender || '').toLowerCase()} ${(email.subject || '').toLowerCase()} ${(email.category || '').toLowerCase()} ${(email.summary || '').toLowerCase()}`;

      const avatar = escapeHtml(email.avatar_letter || '?');
      const sender = escapeHtml(email.sender || 'Unknown sender');
      const subject = escapeHtml(email.subject || '(No subject)');
      const summary = escapeHtml(email.summary || 'No summary available.');
      const priority = escapeHtml(email.priority || 'Normal');
      const priorityClass = priority.toLowerCase().replace(/\s+/g, '-');
      const confidentiality = escapeHtml(email.confidentiality || 'General');
      const confClass = confidentiality.toLowerCase().replace(/\s+/g, '-');
      const time = escapeHtml(email.received_at || 'Just now');
      const viewUrl = escapeHtml(email.view_url || '#');
      const replyUrl = escapeHtml(email.reply_url || '#');

      article.innerHTML = `
        <div class="nx-sender-avatar">${avatar}</div>
        <div class="nx-email-main">
          <div class="nx-email-top">
            <div>
              <strong>${sender}</strong>
              <span class="nx-badge nx-unread-badge" style="background:rgba(59,130,246,0.18);color:#60a5fa;border:1px solid rgba(96,165,250,0.35);font-size:10px;padding:1px 6px;border-radius:4px;margin-left:6px;vertical-align:middle;font-weight:700;">UNREAD</span>
              <h3><a class="nx-email-title-link" href="${viewUrl}">${subject}</a></h3>
              <p>${summary}</p>
            </div>
            <time>${time}</time>
          </div>
          <div class="nx-email-meta">
            ${email.is_spam ? `<span class="nx-badge priority-urgent">SPAM · ${Math.round((email.spam_score || 0) * 100)}%</span>` : ''}
            ${(email.phishing_score || 0) >= 0.45 ? `<span class="nx-badge priority-urgent">SUSPICIOUS · ${Math.round((email.phishing_score || 0) * 100)}%</span>` : ''}
            <span class="nx-badge priority-${priorityClass}">${priority}</span>
            <span class="nx-badge conf-${confClass}">${confidentiality}</span>
            ${email.has_attachments ? '<span class="nx-badge">Attachment detected</span>' : ''}
          </div>
          <div class="nx-email-view-cta">
            <a href="${viewUrl}" class="nx-open-email-btn">Open & Read Email <span>→</span></a>
            <a href="${replyUrl}" class="nx-reply-email-btn">↩ Reply</a>
          </div>
        </div>
      `;
      return article;
    }

    async function pollLiveMonitoring() {
      if (isPolling) return;
      isPolling = true;

      try {
        const querySinceId = (latestEmailId === 0 && supportsLiveInsert && emailListContainer.querySelectorAll(".nx-email-row").length === 0) ? -1 : latestEmailId;
        const response = await fetch(`/api/monitor/live-poll?since_id=${querySinceId}`, {
          headers: { 'Accept': 'application/json' },
          cache: 'no-store'
        });

        if (response.ok) {
          const data = await response.json();

          // Update live indicator visibility
          const liveBadge = document.getElementById("nxLiveScanIndicator");
          if (liveBadge) {
            liveBadge.style.display = data.monitoring_enabled ? "inline-flex" : "none";
          }

          // Update Total and Important stat counts dynamically
          const statTotal = document.getElementById("nxStatTotalEmails");
          if (statTotal && typeof data.total_emails === "number") {
            statTotal.textContent = data.total_emails;
          }
          const statImportant = document.getElementById("nxStatImportantEmails");
          if (statImportant && typeof data.urgent_count === "number") {
            statImportant.textContent = data.urgent_count;
          }

          // Inject newly arrived incoming emails
          if (supportsLiveInsert && Array.isArray(data.new_incoming) && data.new_incoming.length > 0) {
            // Remove empty placeholder if present
            const emptyNotice = document.querySelector(".nx-empty");
            if (emptyNotice) {
              emptyNotice.remove();
            }

            // Insert new emails at the top in chronological order
            data.new_incoming.reverse().forEach(email => {
              if (!document.getElementById(`email-${email.id}`)) {
                const row = createEmailRowElement(email);
                emailListContainer.insertBefore(row, emailListContainer.firstChild);
                showLiveToast(email);
              }
            });

            latestEmailId = Math.max(latestEmailId, data.latest_id || latestEmailId);
          } else if (data.latest_id && data.latest_id > latestEmailId) {
            latestEmailId = data.latest_id;
          }
        }
      } catch (err) {
        // Silently tolerate network glitches during background live poll
      } finally {
        isPolling = false;
      }
    }

    // Run live poll every 4 seconds if monitoring is enabled, or every 12s if paused
    const pollIntervalMs = isMonitoring ? 4000 : 12000;
    setInterval(pollLiveMonitoring, pollIntervalMs);

    // Initial check almost immediately on page load
    setTimeout(pollLiveMonitoring, 300);
  }
});
