const DOMAIN = 'superpower.com';

async function getCookies() {
  // Get cookies for all superpower.com subdomains
  const cookies = await chrome.cookies.getAll({ domain: DOMAIN });

  // Also try to get cookies specifically for app.superpower.com
  const appCookies = await chrome.cookies.getAll({ domain: 'app.superpower.com' });

  // Merge and deduplicate
  const allCookies = [...cookies];
  for (const cookie of appCookies) {
    if (!allCookies.find(c => c.name === cookie.name && c.domain === cookie.domain)) {
      allCookies.push(cookie);
    }
  }

  return allCookies;
}

function formatCookies(cookies, format) {
  switch (format) {
    case 'header':
      // Format as Cookie header value
      return cookies.map(c => `${c.name}=${c.value}`).join('; ');

    case 'json':
      // Full JSON with all cookie details
      return JSON.stringify(cookies.map(c => ({
        name: c.name,
        value: c.value,
        domain: c.domain,
        path: c.path,
        secure: c.secure,
        httpOnly: c.httpOnly,
        expirationDate: c.expirationDate
      })), null, 2);

    case 'env':
      // Environment variable format
      const headerValue = cookies.map(c => `${c.name}=${c.value}`).join('; ');
      return `SUPERPOWER_COOKIES="${headerValue}"`;

    case 'python':
      // Python dict format
      const pairs = cookies.map(c => `    "${c.name}": "${c.value}"`).join(',\n');
      return `cookies = {\n${pairs}\n}`;

    default:
      return cookies.map(c => `${c.name}=${c.value}`).join('; ');
  }
}

function showStatus(message, type = 'info') {
  const status = document.getElementById('status');
  status.textContent = message;
  status.className = `status ${type}`;
}

async function copyToClipboard(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (err) {
    console.error('Clipboard write failed:', err);
    return false;
  }
}

document.getElementById('copyBtn').addEventListener('click', async () => {
  try {
    const cookies = await getCookies();

    if (cookies.length === 0) {
      showStatus('No cookies found. Make sure you\'re logged into app.superpower.com', 'error');
      return;
    }

    const format = document.getElementById('format').value;
    const formatted = formatCookies(cookies, format);

    const success = await copyToClipboard(formatted);

    if (success) {
      showStatus(`✓ Copied ${cookies.length} cookies to clipboard!`, 'success');
      document.getElementById('cookieCount').textContent = `${cookies.length} cookies exported`;
    } else {
      showStatus('Failed to copy to clipboard', 'error');
    }
  } catch (err) {
    showStatus(`Error: ${err.message}`, 'error');
  }
});

document.getElementById('previewBtn').addEventListener('click', async () => {
  try {
    const cookies = await getCookies();
    const preview = document.getElementById('preview');

    if (cookies.length === 0) {
      showStatus('No cookies found. Make sure you\'re logged into app.superpower.com', 'error');
      preview.style.display = 'none';
      return;
    }

    const format = document.getElementById('format').value;
    const formatted = formatCookies(cookies, format);

    preview.textContent = formatted;
    preview.style.display = 'block';
    document.getElementById('cookieCount').textContent = `${cookies.length} cookies found`;
    showStatus('Preview loaded', 'info');
  } catch (err) {
    showStatus(`Error: ${err.message}`, 'error');
  }
});

// Load initial cookie count on popup open
(async () => {
  const cookies = await getCookies();
  if (cookies.length > 0) {
    document.getElementById('cookieCount').textContent = `${cookies.length} cookies available`;
    showStatus(`Found ${cookies.length} cookies from superpower.com`, 'success');
  } else {
    showStatus('No cookies found. Please log into app.superpower.com first.', 'error');
  }
})();
