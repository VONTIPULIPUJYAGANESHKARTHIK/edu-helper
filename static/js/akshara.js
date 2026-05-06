// ====== TOAST ======
let toastCount = 0;
function showToast(type, icon, title, sub, val) {
  const id = 'toast-' + toastCount++;
  const div = document.createElement('div');
  div.className = `toast toast-${type}`;
  div.id = id;
  div.innerHTML = `
    <div class="toast-close" onclick="removeToast('${id}')">✕</div>
    <div class="toast-icon">${icon}</div>
    <div class="toast-content">
      <div class="toast-title">${title}</div>
      <div class="toast-sub">${sub}</div>
    </div>
    ${val ? `<div class="toast-value" style="color:var(--${type === 'gold' ? 'gold' : type === 'teal' ? 'teal' : 'rose'})">${val}</div>` : ''}`;

  let container = document.getElementById('toastContainer');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  container.appendChild(div);
  setTimeout(() => removeToast(id), 4500);
}

function removeToast(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.style.animation = 'toastOut 0.3s ease forwards';
  setTimeout(() => el.remove(), 300);
}

// ====== CURSOR ======
document.addEventListener('DOMContentLoaded', () => {
  const cur = document.createElement('div');
  cur.id = 'cursor';
  cur.className = 'cursor';

  const ring = document.createElement('div');
  ring.id = 'cursorRing';
  ring.className = 'cursor-ring';

  document.body.appendChild(cur);
  document.body.appendChild(ring);

  let cx = 0, cy = 0, rx = 0, ry = 0;
  document.addEventListener('mousemove', e => {
    cx = e.clientX; cy = e.clientY;
    cur.style.left = cx - 4 + 'px'; cur.style.top = cy - 4 + 'px';
  });
  function animRing() {
    rx += (cx - rx - 18) * 0.12;
    ry += (cy - ry - 18) * 0.12;
    ring.style.left = rx + 'px'; ring.style.top = ry + 'px';
    requestAnimationFrame(animRing);
  }
  animRing();

  // Attach to interactive elements
  function attachCursorEvents() {
    document.querySelectorAll('a, button, .cc, .nav-item, .tab-btn, .path-card').forEach(el => {
      // avoid attaching multiple times
      if (el.dataset.cursorAttached) return;
      el.dataset.cursorAttached = "true";

      el.addEventListener('mouseenter', () => {
        cur.style.transform = 'scale(2.5)';
        ring.style.transform = 'scale(1.5)';
        ring.style.borderColor = 'rgba(249,115,22,0.6)';
      });
      el.addEventListener('mouseleave', () => {
        cur.style.transform = 'scale(1)';
        ring.style.transform = 'scale(1)';
        ring.style.borderColor = 'rgba(249,115,22,0.4)';
      });
    });
  }
  attachCursorEvents();

  // observe dom changes
  const observer = new MutationObserver(attachCursorEvents);
  observer.observe(document.body, { childList: true, subtree: true });
});

function toggleNotifications() {
    const dropdown = document.getElementById("notif-dropdown");
    if (dropdown) {
        dropdown.classList.toggle("show");
    }
}

function markAsRead(notifId, link) {
    fetch(`/api/notifications/${notifId}/read`, {
        method: "POST"
    }).then(() => {
        if (link && link !== "None" && link !== "#") {
            window.location.href = link;
        } else {
            window.location.reload();
        }
    });
}

// Close dropdown when clicking outside
document.addEventListener("click", function(event) {
    const wrapper = document.querySelector(".notification-wrapper");
    const dropdown = document.getElementById("notif-dropdown");
    if (dropdown && dropdown.classList.contains("show") && !wrapper.contains(event.target)) {
        dropdown.classList.remove("show");
    }
});

// ====== THEME TOGGLE ======
function toggleTheme() {
    const isLight = document.body.classList.toggle('light-theme');
    localStorage.setItem('akshara-theme', isLight ? 'light' : 'dark');
}

// Auto-apply theme on load is handled inline in base templates to prevent FOUC,
// but we'll attach the event listener to the button here if it exists.
document.addEventListener('DOMContentLoaded', () => {
    const themeBtn = document.getElementById('themeToggleBtn');
    if (themeBtn) {
        themeBtn.addEventListener('click', toggleTheme);
    }
});
