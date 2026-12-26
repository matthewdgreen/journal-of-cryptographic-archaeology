const byId = id => document.getElementById(id);
const form = byId('submission');
const review = byId('review');
const fields = ['title', 'authors', 'discovery', 'link', 'disclosure'];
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
  const data = JSON.stringify({format: 'jca-2', entries: draft()}, null, 2);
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
    if (!['jca-1', 'jca-2'].includes(format) || !['yes', 'no', ''].includes(entries.ai) ||
        fields.some(name => typeof entries[name] !== 'string' ||
          entries[name].length > byId(name).maxLength)) throw new Error();
    if (Object.values(draft()).some(Boolean) &&
        !window.confirm('Replace your current entries with the saved draft?')) return;
    // Legacy drafts may contain a private email and a restricted manuscript link.
    for (const name of fields) byId(name).value = entries[name];
    if (format === 'jca-1') byId('link').value = '';
    form.elements.ai.value = entries.ai;
    disclosureState();
    validateFields();
    editDetails();
    byId('draft-status').textContent = format === 'jca-1'
      ? 'Draft loaded without the old email address or manuscript link. Check your text before sharing it publicly.'
      : 'Draft loaded. Check the details before continuing.';
  } catch {
    byId('draft-status').textContent = 'Could not load this file. Choose a JSON draft saved from this portal.';
  }
});

form.addEventListener('submit', event => {
  event.preventDefault();
  validateFields();
  if (!form.reportValidity()) return;
  const data = draft();
  const values = {
    title: data.title.trim(),
    authors: data.authors.trim(),
    discovery: data.discovery.trim(),
    disclosure: data.ai === 'yes' ? data.disclosure.trim() : 'No AI was used.',
    manuscript: data.link.trim()
  };
  const lines = [
    '## ' + values.title,
    '### Authors\n' + values.authors,
    '### What did you discover?\n' + values.discovery,
    '### AI disclosure\n' + values.disclosure
  ];
  if (values.manuscript) lines.push('### Manuscript\n' + values.manuscript);
  byId('message').textContent = lines.join('\n\n');

  // Match the text field IDs in .github/ISSUE_TEMPLATE/article.yml.
  const url = new URL(byId('issue').href);
  for (const [name, value] of Object.entries(values)) {
    if (value) url.searchParams.set(name, value);
  }
  const longDraft = url.href.length > 6000;
  byId('compose').href = longDraft ? byId('issue').href : url.href;
  byId('compose').textContent = longDraft ? 'Open blank issue form ↗' : 'Continue to GitHub ↗';
  byId('instructions').textContent = (longDraft
    ? 'This draft is too long to prefill. Copy the text into the corresponding fields on GitHub.'
    : 'Continuing sends these details to GitHub in the URL. Check the prefilled fields before creating the public issue.') +
    (values.manuscript ? ' Make sure your link is public.' : ' Attach your PDF on GitHub.') +
    ' For a pull request, copy this text into the description instead.';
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
