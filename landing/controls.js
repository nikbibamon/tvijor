const root = document.documentElement;
const theme = document.querySelector('#theme');
const scheme = window.matchMedia('(prefers-color-scheme: light)');

function themeLabel() {
  const isLight = root.dataset.theme ? root.dataset.theme === 'light' : scheme.matches;
  theme.setAttribute('aria-label', isLight ? 'Use dark theme' : 'Use light theme');
  return isLight;
}

theme.hidden = false;
themeLabel();
scheme.addEventListener('change', themeLabel);
theme.addEventListener('click', () => {
  root.dataset.theme = themeLabel() ? 'dark' : 'light';
  themeLabel();
});

const copy = document.querySelector('#copy');
const command = document.querySelector('#source-command');
const caption = copy.querySelector('span');
const feedback = document.querySelector('#copy-status');

copy.hidden = false;
copy.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(command.textContent);
    caption.textContent = 'Copied';
    feedback.textContent = 'Command copied.';
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(command);
    selection.removeAllRanges();
    selection.addRange(range);
    feedback.textContent = 'Select and copy the command.';
  }
});
