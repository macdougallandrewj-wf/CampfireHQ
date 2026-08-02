const state = {
  groupId: null,
  chapterId: null,
  members: [],
  details: null,
  auth: null,
};

const $ = (selector) => document.querySelector(selector);

const esc = (value) =>
  String(value ?? "").replace(/[&<>'"]/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "'": "&#39;",
    '"': "&quot;",
  })[character]);

function notice(message) {
  const element = $("#notice");
  if (!element) return;
  element.textContent = message;
  element.classList.remove("hidden");
  window.setTimeout(() => element.classList.add("hidden"), 3200);
}

async function api(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
  });

  if (response.status === 401) {
    throw new Error("Your Campfire session expired. Use a new invitation link.");
  }

  if (!response.ok) {
    let message = await response.text();
    try {
      message = JSON.parse(message).detail || message;
    } catch (_) {
      // Keep plain-text response.
    }
    throw new Error(message);
  }

  return response.json();
}

function formatDate(value) {
  if (!value) return "Date TBD";
  const parsed = new Date(`${value}T12:00:00`);
  return parsed.toLocaleDateString(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

function formatTime(value) {
  if (!value) return "Time TBD";

  if (/^\d{2}:\d{2}$/.test(value)) {
    const [hour, minute] = value.split(":").map(Number);
    const parsed = new Date();
    parsed.setHours(hour, minute, 0, 0);
    return parsed.toLocaleTimeString(undefined, {
      hour: "numeric",
      minute: "2-digit",
    });
  }

  return value;
}

function normalizeTimeForInput(value) {
  if (!value) return "";
  if (/^\d{2}:\d{2}$/.test(value)) return value;

  const match = value.match(/^(\d{1,2}):(\d{2})\s*(AM|PM)$/i);
  if (!match) return "";

  let hour = Number(match[1]);
  const minute = match[2];
  const suffix = match[3].toUpperCase();

  if (suffix === "PM" && hour !== 12) hour += 12;
  if (suffix === "AM" && hour === 12) hour = 0;

  return `${String(hour).padStart(2, "0")}:${minute}`;
}

async function initialize() {
  state.auth = await api("/auth/me");
  await loadGroups();
  bindStaticControls();
}

async function loadGroups() {
  const groups = await api("/groups");
  const select = $("#groupSelect");

  if (!groups.length) {
    select.innerHTML = "";
    throw new Error("No Campfire group is assigned to this session.");
  }

  select.innerHTML = groups
    .map((group) => `<option value="${group.id}">${esc(group.name)}</option>`)
    .join("");

  state.groupId = Number(groups[0].id);
  select.value = String(state.groupId);
  await loadHome();
}

async function loadHome() {
  const [dashboard, members, signals] = await Promise.all([
    api(`/groups/${state.groupId}/dashboard`),
    api(`/groups/${state.groupId}/members`),
    api(`/groups/${state.groupId}/signals`),
  ]);

  state.members = members;
  renderDashboard(dashboard);
  renderMembers(members);
  renderSignals(signals);

  if (dashboard.next_chapter) {
    state.chapterId = dashboard.next_chapter.id;
    state.details = await api(`/chapters/${state.chapterId}`);
    renderNextDetails(state.details);
  } else {
    state.chapterId = null;
    state.details = null;
    $("#comingCount").textContent = "0";
    $("#nextActions").innerHTML = "";
  }
}

function renderDashboard(data) {
  const next = data.next_chapter;

  $("#nextTitle").textContent = next?.title || "No chapter planned yet";
  $("#nextMeta").textContent = next
    ? `${formatDate(next.date)} • ${next.location || "Location TBD"}`
    : "Campfire is ready when you are.";

  $("#daysUntil").textContent = next?.days_until ?? "—";
  $("#readinessText").textContent = `${next?.readiness_percent || 0}%`;
  $("#readinessBar").style.width = `${next?.readiness_percent || 0}%`;
  $("#completedCount").textContent = data.journey.chapters_completed;
  $("#memoryCount").textContent = data.journey.memories_captured;
  $("#avoidedCount").textContent = data.metrics.leader_messages_avoided;

  $("#upcomingList").innerHTML = data.upcoming.length
    ? data.upcoming.map((chapter) => `
        <div class="row">
          <div class="row-main">
            <div class="row-title">${esc(chapter.title)}</div>
            <div class="muted">
              ${esc(formatDate(chapter.date))} • ${esc(chapter.location || "Location TBD")}
            </div>
          </div>
          <span class="badge">${esc(chapter.status.replaceAll("_", " "))}</span>
          <button class="secondary review-btn" data-id="${chapter.id}" type="button">Review</button>
        </div>
      `).join("")
    : '<p class="muted">No upcoming chapters.</p>';

  document.querySelectorAll(".review-btn").forEach((button) => {
    button.addEventListener("click", () => openReview(button.dataset.id));
  });
}

function renderNextDetails(details) {
  $("#comingCount").textContent =
    details.rsvps.filter((rsvp) => rsvp.status === "committed").length;

  const actions = ['<button id="rsvpBtn" type="button">Update RSVP</button>'];

  if (state.auth.is_leader) {
    actions.push('<button id="editChapterBtn" class="secondary" type="button">Edit chapter</button>');
    actions.push('<button id="advanceBtn" class="secondary" type="button">Advance chapter</button>');
  }

  actions.push('<button id="reviewBtn" class="secondary" type="button">Add memory</button>');
  $("#nextActions").innerHTML = actions.join("");

  $("#rsvpBtn").addEventListener("click", openRsvp);
  $("#reviewBtn").addEventListener("click", () => openReview(details.id));

  if ($("#editChapterBtn")) {
    $("#editChapterBtn").addEventListener("click", openEditChapter);
  }

  if ($("#advanceBtn")) {
    $("#advanceBtn").addEventListener("click", advanceChapter);
  }

  $("#newChapterBtn").classList.toggle("hidden", !state.auth.is_leader);

  $("#nextMeta").textContent =
    `${formatDate(details.event_date)} at ${formatTime(details.start_time)} • ` +
    `${details.location || "Location TBD"}`;
}

function renderMembers(members) {
  $("#memberList").innerHTML = members.map((member) => `
    <div class="row">
      <div class="row-main">
        <div class="row-title">${esc(member.dad_name)} + ${esc(member.daughter_name)}</div>
        <div class="muted">
          ${esc(member.dad_guide_name || "")}
          ${member.dad_guide_name && member.daughter_guide_name ? " • " : ""}
          ${esc(member.daughter_guide_name || "")}
        </div>
      </div>
      ${member.role ? `<span class="badge">${esc(member.role)}</span>` : ""}
    </div>
  `).join("");
}

function renderSignals(signals) {
  $("#signalList").innerHTML = signals.length
    ? signals.map((signal) => `
        <div class="signal">
          <span class="signal-dot"></span>
          <div>
            <div class="row-title">${esc(signal.kind.replaceAll("_", " "))}</div>
            <div class="muted">${esc(signal.message)} • ${esc(signal.created_at)}</div>
          </div>
        </div>
      `).join("")
    : '<p class="muted">No signals yet.</p>';
}

function openRsvp() {
  if (!state.details) return;

  const visibleRsvps = state.auth.is_leader
    ? state.details.rsvps
    : state.details.rsvps.filter(
        (rsvp) => rsvp.member_id === state.auth.member_id,
      );

  $("#rsvpList").innerHTML = visibleRsvps.map((rsvp) => `
    <div class="row">
      <div class="row-main">
        <div class="row-title">${esc(rsvp.dad_name)} + ${esc(rsvp.daughter_name)}</div>
      </div>
      <div class="rsvp-controls">
        ${["committed", "maybe", "not_attending", "no_response"].map((status) => `
          <button
            type="button"
            class="${rsvp.status === status ? "active" : ""}"
            data-member="${rsvp.member_id}"
            data-status="${status}"
          >
            ${status.replaceAll("_", " ")}
          </button>
        `).join("")}
      </div>
    </div>
  `).join("");

  document.querySelectorAll("#rsvpList button").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        await api(`/chapters/${state.details.id}/rsvps/${button.dataset.member}`, {
          method: "PUT",
          body: JSON.stringify({ status: button.dataset.status }),
        });
        await loadHome();
        openRsvp();
      } catch (error) {
        notice(error.message);
      }
    });
  });

  $("#rsvpDialog").showModal();
}

function openNewChapter() {
  const form = $("#chapterForm");
  form.reset();
  if (form.elements.chapter_id) form.elements.chapter_id.value = "";
  $("#chapterDialog h2").textContent = "Add Chapter";
  $("#chapterDialog").showModal();
}

function openEditChapter() {
  if (!state.details) return;

  const form = $("#chapterForm");
  form.reset();

  if (form.elements.chapter_id) form.elements.chapter_id.value = state.details.id;
  form.elements.title.value = state.details.title || "";
  form.elements.event_date.value = state.details.event_date || "";
  form.elements.start_time.value = normalizeTimeForInput(state.details.start_time);
  form.elements.location.value = state.details.location || "";
  form.elements.description.value = state.details.description || "";

  $("#chapterDialog h2").textContent = "Edit Chapter";
  $("#chapterDialog").showModal();
}

async function advanceChapter() {
  if (!state.details) return;

  const order = [
    "draft",
    "gauging_interest",
    "confirmed",
    "planning",
    "ready",
    "completed",
    "archived",
  ];

  const target = order[order.indexOf(state.details.status) + 1];
  if (!target) {
    notice("This Chapter is already complete.");
    return;
  }

  try {
    await api(`/chapters/${state.details.id}/transition/${target}`, {
      method: "POST",
    });
    notice(`Chapter moved to ${target.replaceAll("_", " ")}.`);
    await loadHome();
  } catch (error) {
    notice(error.message);
  }
}

function openReview(chapterId) {
  $("#reviewForm [name=chapter_id]").value = chapterId;
  $("#reviewDialog").showModal();
}

function openChat() {
  const dialog = $("#chatDialog");
  if (!dialog) {
    notice("Ask Campfire is not available in this build.");
    return;
  }

  dialog.showModal();
  $("#chatInput").focus();
}

function addChatBubble(text, sender) {
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble ${sender}`;
  bubble.textContent = text;
  $("#chatMessages").appendChild(bubble);
  $("#chatMessages").scrollTop = $("#chatMessages").scrollHeight;
}

async function sendChatMessage(message) {
  const clean = message.trim();
  if (!clean) return;

  addChatBubble(clean, "member");
  $("#chatInput").value = "";
  $("#chatInput").disabled = true;

  try {
    const result = await api("/chat", {
      method: "POST",
      body: JSON.stringify({ message: clean }),
    });

    addChatBubble(result.reply, "campfire");

    if (result.action === "rsvp_updated") {
      await loadHome();
    }
  } catch (error) {
    addChatBubble(`I hit a snag: ${error.message}`, "campfire");
  } finally {
    $("#chatInput").disabled = false;
    $("#chatInput").focus();
  }
}

function bindStaticControls() {
  $("#askCampfireBtn")?.addEventListener("click", openChat);
  $("#newChapterBtn")?.addEventListener("click", openNewChapter);

  $("#groupSelect")?.addEventListener("change", async (event) => {
    state.groupId = Number(event.target.value);
    await loadHome();
  });

  $("#chatForm")?.addEventListener("submit", async (event) => {
    event.preventDefault();
    await sendChatMessage($("#chatInput").value);
  });

  document.querySelectorAll("[data-prompt]").forEach((button) => {
    button.addEventListener("click", () => sendChatMessage(button.dataset.prompt));
  });

  document.querySelectorAll("[data-close]").forEach((button) => {
    button.addEventListener("click", () => button.closest("dialog").close());
  });

  $("#chapterForm")?.addEventListener("submit", saveChapter);
  $("#reviewForm")?.addEventListener("submit", saveReview);
}

async function saveChapter(event) {
  event.preventDefault();

  const formData = new FormData(event.target);
  const payload = Object.fromEntries(formData.entries());
  const chapterId = payload.chapter_id;
  delete payload.chapter_id;

  if (!chapterId) {
    payload.official_y_guides_event = false;
  }

  try {
    await api(
      chapterId
        ? `/chapters/${chapterId}`
        : `/groups/${state.groupId}/chapters`,
      {
        method: chapterId ? "PUT" : "POST",
        body: JSON.stringify(payload),
      },
    );

    event.target.reset();
    $("#chapterDialog").close();
    notice(chapterId ? "Chapter updated." : "Chapter created.");
    await loadHome();
  } catch (error) {
    notice(error.message);
  }
}

async function saveReview(event) {
  event.preventDefault();

  const formData = new FormData(event.target);
  const chapterId = formData.get("chapter_id");
  const payload = Object.fromEntries(formData.entries());
  delete payload.chapter_id;

  try {
    await api(`/chapters/${chapterId}/reviews`, {
      method: "POST",
      body: JSON.stringify(payload),
    });

    event.target.reset();
    $("#reviewDialog").close();
    notice("Memory saved. No scrapbook glue required.");
    await loadHome();
  } catch (error) {
    notice(error.message);
  }
}

initialize().catch((error) => {
  console.error("Campfire initialization failed:", error);
  notice(error.message);
});
