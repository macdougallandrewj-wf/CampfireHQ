const state = {
  groupId: null,
  chapterId: null,
  members: [],
  details: null,
  session: null,
  auth: null,
  supabase: null,
};

const $ = (selector) => document.querySelector(selector);
const esc = (value) => String(value ?? '').replace(/[&<>'"]/g, (char) => ({
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  "'": '&#39;',
  '"': '&quot;',
}[char]));

function notice(message) {
  const element = $('#notice');
  element.textContent = message;
  element.classList.remove('hidden');
  window.setTimeout(() => element.classList.add('hidden'), 3200);
}

async function api(url, options = {}) {
  if (!state.session?.access_token) {
    throw new Error('Sign in required');
  }
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${state.session.access_token}`,
      ...(options.headers || {}),
    },
  });
  if (response.status === 401) {
    await showLogin('Your sign-in link has expired. Please sign in again.');
    throw new Error('Session expired');
  }
  if (!response.ok) {
    let message = await response.text();
    try {
      message = JSON.parse(message).detail || message;
    } catch (_) {}
    throw new Error(message);
  }
  return response.json();
}

async function initializeAuth() {
  const configResponse = await fetch('/config');
  const config = await configResponse.json();
  if (!config.supabase_url || !config.supabase_publishable_key) {
    $('#loginMessage').textContent = 'Campfire authentication is not configured yet.';
    return;
  }

  state.supabase = window.supabase.createClient(
    config.supabase_url,
    config.supabase_publishable_key,
    {
      auth: {
        persistSession: true,
        autoRefreshToken: true,
        detectSessionInUrl: true,
        flowType: 'implicit',
      },
    },
  );

  /*
   * Magic-link redirects return credentials in the URL fragment when using
   * the browser-friendly implicit flow. Supabase normally detects these
   * automatically, but explicitly consuming them avoids a race where the
   * sign-in screen renders before the redirect session has been persisted.
   */
  const hash = new URLSearchParams(window.location.hash.replace(/^#/, ''));
  const accessToken = hash.get('access_token');
  const refreshToken = hash.get('refresh_token');
  const authError = hash.get('error_description') || hash.get('error');

  if (authError) {
    history.replaceState({}, document.title, window.location.pathname);
    showLogin(decodeURIComponent(authError.replace(/\+/g, ' ')));
    return;
  }

  if (accessToken && refreshToken) {
    const { data, error } = await state.supabase.auth.setSession({
      access_token: accessToken,
      refresh_token: refreshToken,
    });
    history.replaceState({}, document.title, window.location.pathname);
    if (error) {
      showLogin(error.message);
      return;
    }
    state.session = data.session;
  }

  const { data, error } = await state.supabase.auth.getSession();
  if (error) {
    showLogin(error.message);
    return;
  }

  state.session = data.session || state.session;
  if (state.session) {
    await enterCampfire();
  } else {
    showLogin();
  }

  state.supabase.auth.onAuthStateChange((event, session) => {
    state.session = session;
    if (event === 'SIGNED_OUT') {
      showLogin('Signed out.');
    }
  });
}

async function enterCampfire() {
  try {
    state.auth = await api('/auth/me');
    $('#signedInAs').textContent = state.auth.email;
    $('#authScreen').classList.add('hidden');
    $('#appShell').classList.remove('hidden');
    await loadGroups();
  } catch (error) {
    await state.supabase?.auth.signOut();
    showLogin(error.message);
  }
}

function showLogin(message = '') {
  state.session = null;
  state.auth = null;
  $('#appShell').classList.add('hidden');
  $('#authScreen').classList.remove('hidden');
  $('#loginMessage').textContent = message;
}

async function loadGroups() {
  const groups = await api('/groups');
  if (!groups.length) {
    throw new Error('No Campfire groups are assigned to this email.');
  }
  $('#groupSelect').innerHTML = groups
    .map((group) => `<option value="${group.id}">${esc(group.name)}</option>`)
    .join('');
  if (!groups.some((group) => Number(group.id) === state.groupId)) {
    state.groupId = Number(groups[0].id);
  }
  $('#groupSelect').value = String(state.groupId);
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
    $('#comingCount').textContent = '0';
    $('#nextActions').innerHTML = '';
  }
}

function renderDashboard(data) {
  const next = data.next_chapter;
  $('#nextTitle').textContent = next?.title || 'No chapter planned yet';
  $('#nextMeta').textContent = next
    ? `${next.date} • ${next.location || 'Location TBD'}`
    : 'Campfire is ready when you are.';
  $('#daysUntil').textContent = next?.days_until ?? '—';
  $('#readinessText').textContent = `${next?.readiness_percent || 0}%`;
  $('#readinessBar').style.width = `${next?.readiness_percent || 0}%`;
  $('#completedCount').textContent = data.journey.chapters_completed;
  $('#memoryCount').textContent = data.journey.memories_captured;
  $('#avoidedCount').textContent = data.metrics.leader_messages_avoided;
  $('#upcomingList').innerHTML = data.upcoming.length
    ? data.upcoming.map((chapter) => `
      <div class="row">
        <div class="row-main">
          <div class="row-title">${esc(chapter.title)}</div>
          <div class="muted">${esc(chapter.date || 'Date TBD')} • ${esc(chapter.location || 'Location TBD')}</div>
        </div>
        <span class="badge">${esc(chapter.status.replaceAll('_', ' '))}</span>
        <button class="secondary review-btn" data-id="${chapter.id}">Review</button>
      </div>`).join('')
    : '<p class="muted">No upcoming chapters.</p>';
  document.querySelectorAll('.review-btn').forEach((button) => {
    button.addEventListener('click', () => openReview(button.dataset.id));
  });
}

function renderNextDetails(details) {
  $('#comingCount').textContent = details.rsvps.filter((rsvp) => rsvp.status === 'committed').length;
  const isLeader = state.auth.leader_group_ids.includes(state.groupId);
  const actions = ['<button id="rsvpBtn">Update my RSVP</button>'];
  if (isLeader) {
    actions.push('<button id="advanceBtn" class="secondary">Advance chapter</button>');
  }
  actions.push('<button id="reviewBtn" class="secondary">Add memory</button>');
  $('#nextActions').innerHTML = actions.join('');
  $('#rsvpBtn').onclick = openRsvp;
  if ($('#advanceBtn')) $('#advanceBtn').onclick = advanceChapter;
  $('#reviewBtn').onclick = () => openReview(details.id);
  $('#newChapterBtn').classList.toggle('hidden', !isLeader);
}

function renderMembers(members) {
  $('#memberList').innerHTML = members.map((member) => `
    <div class="row">
      <div class="row-main">
        <div class="row-title">${esc(member.dad_name)} + ${esc(member.daughter_name)}</div>
        <div class="muted">${esc(member.dad_guide_name || '')} ${member.dad_guide_name && member.daughter_guide_name ? '•' : ''} ${esc(member.daughter_guide_name || '')}</div>
      </div>
      ${member.role ? `<span class="badge">${esc(member.role)}</span>` : ''}
    </div>`).join('');
}

function renderSignals(signals) {
  $('#signalList').innerHTML = signals.length
    ? signals.map((signal) => `
      <div class="signal">
        <span class="signal-dot"></span>
        <div>
          <div class="row-title">${esc(signal.kind.replaceAll('_', ' '))}</div>
          <div class="muted">${esc(signal.message)} • ${esc(signal.created_at)}</div>
        </div>
      </div>`).join('')
    : '<p class="muted">No signals yet.</p>';
}

function openRsvp() {
  const details = state.details;
  const isLeader = state.auth.leader_group_ids.includes(state.groupId);
  const allowedMemberIds = new Set(
    isLeader
      ? details.rsvps.map((rsvp) => rsvp.member_id)
      : details.rsvps
          .filter((rsvp) => {
            const member = state.members.find((item) => item.id === rsvp.member_id);
            return member && member.email?.toLowerCase() === state.auth.email.toLowerCase();
          })
          .map((rsvp) => rsvp.member_id),
  );

  const visibleRsvps = details.rsvps.filter((rsvp) => allowedMemberIds.has(rsvp.member_id));
  $('#rsvpList').innerHTML = visibleRsvps.map((rsvp) => `
    <div class="row">
      <div class="row-main">
        <div class="row-title">${esc(rsvp.dad_name)} + ${esc(rsvp.daughter_name)}</div>
      </div>
      <div class="rsvp-controls">
        ${['committed', 'maybe', 'not_attending', 'no_response'].map((status) => `
          <button type="button" class="${rsvp.status === status ? 'active' : ''}" data-member="${rsvp.member_id}" data-status="${status}">
            ${status.replace('_', ' ')}
          </button>`).join('')}
      </div>
    </div>`).join('');

  document.querySelectorAll('#rsvpList button').forEach((button) => {
    button.onclick = async () => {
      try {
        await api(`/chapters/${details.id}/rsvps/${button.dataset.member}`, {
          method: 'PUT',
          body: JSON.stringify({ status: button.dataset.status }),
        });
        await loadHome();
        openRsvp();
      } catch (error) {
        notice(error.message);
      }
    };
  });
  $('#rsvpDialog').showModal();
}

async function advanceChapter() {
  if (!state.details) return;
  const order = ['draft', 'gauging_interest', 'confirmed', 'planning', 'ready', 'completed', 'archived'];
  const current = state.details.status;
  const target = order[order.indexOf(current) + 1];
  if (!target) return notice('This chapter is already complete.');
  try {
    await api(`/chapters/${state.details.id}/transition/${target}`, { method: 'POST' });
    notice(`Chapter moved to ${target.replace('_', ' ')}.`);
    await loadHome();
  } catch (_) {
    notice('Campfire could not advance it yet. Check RSVPs or chapter details.');
  }
}

function openReview(id) {
  $('#reviewForm [name=chapter_id]').value = id;
  $('#reviewDialog').showModal();
}

$('#loginForm').onsubmit = async (event) => {
  event.preventDefault();
  const email = $('#loginEmail').value.trim();
  $('#loginMessage').textContent = 'Sending your link…';
  const { error } = await state.supabase.auth.signInWithOtp({
    email,
    options: {
      emailRedirectTo: `${window.location.origin}/`,
      shouldCreateUser: true,
    },
  });
  $('#loginMessage').textContent = error
    ? error.message
    : 'Check your email. The lantern is lit, but it still needs you to click the link.';
};

$('#logoutBtn').onclick = async () => {
  await state.supabase.auth.signOut();
  showLogin('Signed out.');
};

$('#newChapterBtn').onclick = () => $('#chapterDialog').showModal();
document.querySelectorAll('[data-close]').forEach((button) => {
  button.onclick = () => button.closest('dialog').close();
});
$('#groupSelect').onchange = async (event) => {
  state.groupId = Number(event.target.value);
  await loadHome();
};

$('#chapterForm').onsubmit = async (event) => {
  event.preventDefault();
  const form = new FormData(event.target);
  const payload = Object.fromEntries(form.entries());
  payload.official_y_guides_event = false;
  try {
    await api(`/groups/${state.groupId}/chapters`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    event.target.reset();
    $('#chapterDialog').close();
    notice('Chapter created. Campfire lit the lantern.');
    await loadHome();
  } catch (error) {
    notice(error.message);
  }
};

$('#reviewForm').onsubmit = async (event) => {
  event.preventDefault();
  const form = new FormData(event.target);
  const chapterId = form.get('chapter_id');
  const payload = Object.fromEntries(form.entries());
  delete payload.chapter_id;
  try {
    await api(`/chapters/${chapterId}/reviews`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    event.target.reset();
    $('#reviewDialog').close();
    notice('Memory saved. No scrapbook glue required.');
    await loadHome();
  } catch (error) {
    notice(error.message);
  }
};

initializeAuth().catch((error) => {
  console.error(error);
  showLogin('Campfire could not start authentication.');
});
