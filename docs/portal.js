const byId = id => document.getElementById(id);
const form = byId('submission');
const review = byId('review');
const fields = ['title', 'authors', 'email', 'discovery', 'link', 'disclosure'];
const inbox = editorialEmail.trim();
const accepting = /^[^\s@?&#,;]+@[^\s@?&#,;]+\.[^\s@?&#,;]+$/.test(inbox);

byId('notice').textContent = accepting
  ? 'Review your submission here, then send it from your own email account to ' + inbox + '.'
  : 'Submissions will open soon. You can prepare, review, and save a draft now. The journal cannot receive articles yet.';
byId('workspace').hidden = false;

function disclosureState() {
  const show = form.elements.ai.value === 'yes';
  byId('details').hidden = !show;
  byId('disclosure').required = show;
  byId('disclosure').disabled = !show;
}

function validateFields() {
  for (const name of fields) {
    const input = byId(name);
    const value = input.value.trim();
    let error = input.required && !value ? 'Please fill out this field.' : '';
    if (name === 'link' && value && !/^https?:\/\//i.test(value)) {
      error = 'Enter an http or https link.';
    }
    input.setCustomValidity(error);
  }
}
form.addEventListener('input', () => {
  disclosureState();
  validateFields();
  byId('draft-status').textContent = '';
});
disclosureState();

function editDetails() {
  review.hidden = true;
  form.hidden = false;
  byId('title').focus();
}
byId('edit').addEventListener('click', editDetails);

function draft() {
  const entries = Object.fromEntries(fields.map(name => [name, byId(name).value]));
  entries.ai = form.elements.ai.value;
  if (entries.ai !== 'yes') entries.disclosure = '';
  return entries;
}
byId('save').addEventListener('click', () => {
  const data = JSON.stringify({format: 'jca-1', entries: draft()}, null, 2);
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([data], {type: 'application/json'}));
  link.download = 'JCA-draft.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  byId('draft-status').textContent = 'Draft download requested. Keep the file private. Nothing has been sent.';
});

const fileInput = byId('file');
byId('load').addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', async () => {
  const file = fileInput.files[0];
  if (!file) return;
  fileInput.value = '';
  try {
    if (file.size > 100000) throw new Error();
    const {format, entries} = JSON.parse(await file.text());
    if (format !== 'jca-1' || !['yes', 'no', ''].includes(entries.ai) ||
        fields.some(name => typeof entries[name] !== 'string' ||
          entries[name].length > byId(name).maxLength)) throw new Error();
    if (Object.values(draft()).some(Boolean) &&
        !window.confirm('Replace your current entries with the saved draft?')) return;
    for (const name of fields) byId(name).value = entries[name];
    form.elements.ai.value = entries.ai;
    disclosureState();
    validateFields();
    editDetails();
    byId('draft-status').textContent = 'Draft loaded. Check the details before continuing.';
  } catch {
    byId('draft-status').textContent = 'Could not load this file. Choose a JSON draft saved from this portal.';
  }
});

form.addEventListener('submit', event => {
  event.preventDefault();
  validateFields();
  if (!form.reportValidity()) return;
  const data = draft();
  const subject = 'JCA submission — ' + data.title.trim();
  const body = [
    'Article title\n' + data.title.trim(),
    'Authors\n' + data.authors.trim(),
    'Correspondence\n' + data.email.trim(),
    'Discovery\n' + data.discovery.trim(),
    'AI disclosure\n' + (data.ai === 'yes' ? data.disclosure.trim() : 'No AI was used.'),
    'Manuscript\n' + (data.link.trim() || 'Attached to this email.')
  ].join('\n\n');
  const compose = byId('compose');
  const message = byId('message');
  message.textContent = 'Subject: ' + subject + '\n\n' + body;
  let instructions = 'Save your draft and return when submissions open.';
  if (accepting) {
    const url = 'mailto:' + inbox + '?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(body.replaceAll('\n', '\r\n'));
    // Some mail clients silently truncate long mailto links.
    compose.hidden = url.length > 1800;
    if (!compose.hidden) compose.href = url;
    instructions = (compose.hidden ? 'Copy the text below into an email to ' :
      'Open your email app or copy the text below into an email to ') + inbox + '.';
  }
  instructions += data.link.trim() ? ' Check that the editor can access your link.' :
    ' Remember to attach your manuscript before sending.';
  byId('instructions').textContent = instructions + ' Nothing has been sent.';
  byId('copy-status').textContent = '';
  form.hidden = true;
  review.hidden = false;
  review.querySelector('h2').focus();
});
byId('copy').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(byId('message').textContent);
    byId('copy-status').textContent = 'Copied to clipboard. Nothing has been sent.';
  } catch {
    window.getSelection().selectAllChildren(byId('message'));
    byId('copy-status').textContent = 'Use your device’s Copy command to copy the selected text.';
  }
});
