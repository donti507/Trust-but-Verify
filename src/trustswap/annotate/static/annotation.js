"use strict";

const source = document.querySelector("#source-text");
const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
const state = document.querySelector("#editor-data");

function codepointSpan() {
  if (!source || source.selectionStart === source.selectionEnd) return null;
  return [source.selectionStart, source.selectionEnd].map(index => Array.from(source.value.slice(0, index)).length);
}

async function post(url, payload, keepalive = false, signal) {
  const body = JSON.stringify(payload);
  const response = await fetch(url, {
    method: "POST",
    signal,
    headers: {"Content-Type": "application/json", "X-CSRF-Token": csrfToken},
    body,
    keepalive: keepalive && new TextEncoder().encode(body).length < 60_000,
    credentials: "same-origin",
  });
  let result;
  try {
    result = await response.json();
  } catch {
    throw new Error("Reload the page before saving again.");
  }
  if (!response.ok) {
    const error = new Error(result.error);
    error.status = response.status;
    error.review = result.review;
    throw error;
  }
  return result;
}

function showMessage(element, text) {
  element.textContent = text;
  element.hidden = !text;
}

function startEditor(view) {
  const editor = document.querySelector("#editor");
  const structure = document.querySelector("#structure");
  const progress = document.querySelector("#field-progress");
  const count = document.querySelector("#progress-count");
  const savedState = document.querySelector("#saved-state");
  const errorMessage = document.querySelector("#editor-error");
  const submitButton = document.querySelector("#submit-labels");
  const readOnly = view.stage === "final";
  const stable = value => JSON.stringify(value, function(key, item) {
    return item && !Array.isArray(item) && typeof item === "object" ?
      Object.fromEntries(Object.keys(item).sort().map(name => [name, item[name]])) : item;
  });
  const formIdentity = form => form ? stable({...form,
    flags: [...(form.flags || [])].sort(), reviewed: [...(form.reviewed || [])].sort(),
    reasons: Object.fromEntries(Object.entries(form.reasons || {}).map(([path, value]) => [path, value.trim()]))}) : stable(form);
  let recovered = false, recovery = null, lastSent = null, sentHistory = [];
  const ownerKey = view.recovery_key + ":owner", owner = String(Date.now()) + Math.random();
  let storageAvailable = false;
  try { sessionStorage.setItem(ownerKey, owner); storageAvailable = true; } catch {}
  const ownsSession = () => {
    try { return !storageAvailable || sessionStorage.getItem(ownerKey) === owner; } catch { return true; }
  };
  try {
    recovery = JSON.parse(sessionStorage.getItem(view.recovery_key) || "null");
    if (!readOnly && recovery?.stage === view.stage) {
      if (formIdentity(recovery.form) === formIdentity(view.form)) sessionStorage.removeItem(view.recovery_key);
      else if (recovery.revision === view.revision || formIdentity(recovery.sent) === formIdentity(view.form) ||
          recovery.sentHistory?.some(packet => packet.revision + 1 === view.revision && formIdentity(packet.form) === formIdentity(view.form))) {
        view.form = recovery.form;
        recovered = true;
      } else document.querySelector("#draft-recovery").hidden = false;
    } else if (readOnly) sessionStorage.removeItem(view.recovery_key);
  } catch { /* Saving to SQLite still works when browser storage is unavailable. */ }
  document.querySelector("#download-draft").addEventListener("click", () => {
    const link = document.createElement("a");
    const url = URL.createObjectURL(new Blob([JSON.stringify(recovery, null, 2)], {type: "application/json"}));
    link.href = url;
    link.download = "annotation-unsaved-corrections.json";
    link.click();
    URL.revokeObjectURL(url);
  });
  const fields = Array.from(editor.querySelectorAll("[data-path]"), card => ({
    card,
    path: card.dataset.path,
    heading: card.querySelector("[data-heading]"),
    status: card.querySelector("[data-status]"),
    value: card.querySelector("[data-value]"),
    note: card.querySelector("[data-note]"),
    confirmed: card.querySelector("[data-confirmed]"),
    rechecked: card.querySelector("[data-rechecked]"),
    reason: card.querySelector("[data-reason]"),
    spanButton: card.querySelector("[data-show-span]"),
    badge: card.querySelector("[data-unverified]"),
    offset: null,
    version: 0,
    selectionId: 0,
    issues: recovered || view.stage !== "review" ? [] : view.review?.issues[card.dataset.path] || [],
    checks: recovered ? [] : view.review?.checks[card.dataset.path] || [],
  }));
  let active = null;
  let revision = view.revision;
  let saveTimer;
  let stopped = false;
  let submitting = false;
  let chain = Promise.resolve();
  let since = document.hidden ? null : performance.now();
  let measured = 0;
  let editVersion = recovered ? 1 : 0, savedVersion = 0, pendingSelections = 0;
  let lastAutomaticSelection = "";
  let issuePaths = [];
  const issueList = document.querySelector("#issue-list");
  const issueCount = document.querySelector("#issue-count");
  const issueStatus = document.querySelector("#issue-status");
  const flags = Array.from(editor.querySelectorAll("[data-flag]"));
  const flagsReviewed = document.querySelector("#features-reviewed");
  structure.value = view.form.structure;
  flagsReviewed.checked = view.form.flags_reviewed;

  function appearance(field) {
    const hasValue = field.status.value === "explicit" || !field.status.value;
    field.card.querySelector("[data-value-label]").hidden = !hasValue;
    field.spanButton.hidden = !field.offset || !hasValue;
    field.badge.hidden = !(view.stage === "draft" && view.suggestions[field.path] && !field.confirmed?.checked);
  }

  function clearCheckerIssues(field) {
    const issues = field.card.querySelector("[data-checker-issues]");
    if (issues) issues.hidden = true;
  }

  for (const flag of flags) flag.checked = view.form.flags.includes(flag.dataset.flag);
  for (const field of fields) {
    const answer = view.form.fields[field.path] || view.suggestions[field.path];
    if (answer) {
      field.status.value = answer.status;
      field.value.value = answer.value;
      field.note.value = answer.note;
      field.offset = answer.span;
      if (field.confirmed) field.confirmed.checked = Boolean(answer.confirmed);
    }
    const original = view.original?.fields[field.path];
    if (original && answer && (original.value !== answer.value || original.status !== answer.status ||
        JSON.stringify(original.span) !== JSON.stringify(answer.span))) clearCheckerIssues(field);
    if (field.reason) field.reason.value = view.form.reasons[field.path] || "";
    if (field.rechecked) field.rechecked.checked = view.form.reviewed.includes(field.path);
    appearance(field);
  }

  function shown() {
    return fields.filter(field => !field.card.hidden);
  }

  function setActive(field, focus = false) {
    if (active) active.card.classList.remove("active");
    active = field;
    if (field) {
      field.card.classList.add("active");
      if (focus) {
        field.heading.focus({preventScroll: true});
        field.card.scrollIntoView({block: "center", behavior: "auto"});
      }
    }
    if (issueList) for (const button of issueList.querySelectorAll("button")) {
      button.toggleAttribute("aria-current", button.dataset.issuePath === active?.path);
    }
  }

  function showFields() {
    const expected = new Set(view.paths[structure.value] || []);
    for (const field of fields) field.card.hidden = !expected.has(field.path);
    for (const group of editor.querySelectorAll("[data-group]")) {
      group.hidden = !group.querySelector("[data-path]:not([hidden])");
    }
    if (!active || active.card.hidden) {
      setActive(shown().find(field => field.path === view.form.cursor) || shown()[0]);
    }
    showProgress();
    renderIssues();
  }

  function snapshot() {
    const current = {structure: structure.value, fields: {}, cursor: active?.path || "",
      flags: flags.filter(flag => flag.checked).map(flag => flag.dataset.flag),
      flags_reviewed: flagsReviewed.checked, reviewed: [], reasons: {}};
    for (const field of shown()) {
      const explicit = field.status.value === "explicit";
      current.fields[field.path] = {status: field.status.value, value: explicit ? field.value.value : "",
        span: explicit ? field.offset : null, note: field.note.value, confirmed: Boolean(field.confirmed?.checked)};
      if (field.rechecked?.checked) current.reviewed.push(field.path);
      if (field.reason?.value.trim()) current.reasons[field.path] = field.reason.value;
    }
    return current;
  }

  function showProgress() {
    const visible = shown();
    const done = visible.filter(field => {
      const status = field.status.value;
      const complete = status === "explicit" ? field.value.value.trim() && field.offset : status && field.note.value.trim();
      return complete && (view.mode !== "prefill" || field.confirmed?.checked);
    }).length;
    progress.max = visible.length || 1;
    progress.value = done;
    count.textContent = done + " of " + visible.length + " fields answered";
  }

  function tick() {
    if (since !== null) measured += performance.now() - since;
    since = document.hidden ? null : performance.now();
  }

  function persistDraft() {
    if (readOnly || editVersion === savedVersion || !ownsSession()) return;
    recovery = {revision, stage: view.stage, form: snapshot(), sent: lastSent, sentHistory};
    try { sessionStorage.setItem(view.recovery_key, JSON.stringify(recovery)); } catch {}
  }

  function saveState(message, pending = false) {
    savedState.textContent = message;
    savedState.toggleAttribute("data-pending", pending);
    issueStatus.textContent = pendingSelections ? "Reading selected text…" : pending ? "Edits are kept here; checks update after saving." : "";
  }

  function currentIssues(field) {
    const problems = [];
    const status = field.status.value;
    if (!status) problems.push("Choose a field status.");
    else if (status === "explicit") {
      if (!field.value.value.trim()) problems.push("Enter the value.");
      if (!field.offset) problems.push("Select the exact source text.");
    } else if (!field.note.value.trim()) problems.push("Explain why this field is absent or ambiguous.");
    if (view.stage === "draft" && view.mode === "prefill" && status && !field.confirmed?.checked) {
      problems.push("Confirm this field after checking the source.");
    }
    if (view.stage === "review") {
      if (view.checks[field.path] && !field.rechecked?.checked) problems.push("Confirm that you re-checked this field.");
      const original = view.original?.fields[field.path];
      const answer = {status, value: status === "explicit" ? field.value.value : "", span: status === "explicit" ? field.offset : null, note: field.note.value};
      if (original && stable(answer) !== stable({status: original.status, value: original.value, span: original.span, note: original.note}) && !field.reason?.value.trim()) {
        problems.push("Enter a reason for changing this field.");
      }
    }
    return [...new Set([...problems, ...field.issues])];
  }

  function renderIssues() {
    if (!issueList) return;
    issueList.replaceChildren();
    issuePaths = [];
    let total = 0;
    const add = (path, label, messages) => {
      if (!messages.length) return;
      issuePaths.push(path);
      total += messages.length;
      const item = document.createElement("li"), button = document.createElement("button");
      button.type = "button";
      button.dataset.issuePath = path;
      button.toggleAttribute("aria-current", path === active?.path);
      const title = document.createElement("strong"), detail = document.createElement("small");
      title.textContent = label;
      detail.textContent = messages.join(" ");
      button.append(title, detail);
      button.addEventListener("click", () => goToIssue(path));
      item.append(button);
      issueList.append(item);
    };
    if (!structure.value && !readOnly) add("structure", "Swap structure", ["Choose the swap structure."]);
    for (const field of shown()) {
      const messages = readOnly ? [] : currentIssues(field);
      field.card.toggleAttribute("data-has-issues", Boolean(messages.length));
      const display = (selector, values) => {
        const list = field.card.querySelector(selector);
        list.replaceChildren(...values.map(message => {
          const item = document.createElement("li"); item.textContent = message; return item;
        }));
        list.hidden = !values.length;
      };
      display("[data-checker-issues]", field.checks);
      display("[data-field-issues]", messages.filter(message => !field.checks.includes(message)));
      const recheckLabel = field.card.querySelector("[data-recheck-label]");
      if (recheckLabel) recheckLabel.hidden = !(view.checks[field.path] || field.checks.length || field.rechecked.checked);
      add(field.path, field.heading.textContent, messages);
    }
    if (!flagsReviewed.checked && !readOnly) add("flags", "Document characteristics", ["Confirm these, including when none apply."]);
    issueCount.textContent = `${issuePaths.length} fields · ${total} issues remaining`;
    for (const selector of ["#previous-issue", "#next-issue"]) document.querySelector(selector).disabled = !issuePaths.length;
  }

  function goToIssue(path) {
    if (path === "structure") structure.focus();
    else if (path === "flags") flagsReviewed.focus();
    else setActive(fields.find(field => field.path === path), true);
  }

  function moveIssue(delta) {
    if (!issuePaths.length) return;
    const index = issuePaths.indexOf(active?.path);
    goToIssue(issuePaths[(index < 0 ? (delta > 0 ? 0 : issuePaths.length - 1) : index + delta + issuePaths.length) % issuePaths.length]);
  }

  function applyReview(review) {
    if (!review) return;
    for (const field of fields) {
      field.issues = review.issues[field.path] || [];
      field.checks = review.checks[field.path] || [];
    }
    renderIssues();
  }

  function queueSave(submit = false) {
    if (readOnly || stopped || (!submit && submitting)) return;
    clearTimeout(saveTimer);
    chain = chain.then(async () => {
      if (stopped || !ownsSession()) return;
      tick();
      const delta = Math.min(Math.round(measured), 300_000);
      measured = 0;
      const sentVersion = editVersion;
      const form = snapshot();
      lastSent = form;
      sentHistory = [...sentHistory, {revision, form}].slice(-8);
      persistDraft();
      saveState(submit ? "Submitting…" : "Saving changes…", true);
      try {
        const result = await post(view.save, {form, revision, delta, submit}, !submit);
        revision = result.revision;
        if (sentVersion === editVersion) {
          savedVersion = editVersion;
          try { if (ownsSession()) sessionStorage.removeItem(view.recovery_key); } catch {}
          applyReview(result.review);
          saveState("Saved locally");
          showMessage(errorMessage, "");
          document.querySelector("#draft-recovery").hidden = true;
        } else {
          persistDraft();
          saveState("New edits waiting to save…", true);
        }
        if (submit) {
          stopped = true;
          location.reload();
        }
      } catch (error) {
        measured += delta;
        persistDraft();
        if (error.status === 409) {
          stopped = true;
          document.querySelector("#draft-recovery").hidden = false;
        }
        if (sentVersion === editVersion) applyReview(error.review);
        saveState(error.status === 409 ? "Another tab saved a newer draft" : "Not saved — your edits are kept here", true);
        showMessage(errorMessage, error.review && Object.keys(error.review.issues).length ?
          "Check the fields listed in the sidebar. Your corrections have not been discarded." : error.message);
        if (submit && issuePaths.length) goToIssue(issuePaths[0]);
      } finally {
        if (submit && !stopped) {
          submitting = false;
          editor.inert = false;
          submitButton.disabled = false;
        }
      }
    });
  }

  function edited(changed = true) {
    showProgress();
    renderIssues();
    if (readOnly || submitting) return;
    if (changed) {
      editVersion++;
      persistDraft();
      if (!stopped) showMessage(errorMessage, "");
      saveState(stopped ? "Newer draft on server — edits kept here" : "Unsaved changes…", true);
    }
    if (stopped) return;
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => queueSave(), 300);
  }

  async function useSelection(automatic = false) {
    const field = active;
    const offset = codepointSpan();
    if (readOnly || stopped || submitting || !field || !offset) return;
    const selectionKey = field.path + ":" + offset.join(":");
    if (automatic && selectionKey === lastAutomaticSelection) return;
    lastAutomaticSelection = selectionKey;
    field.selectionController?.abort();
    const controller = new AbortController();
    field.selectionController = controller;
    const selectionId = ++field.selectionId, version = field.version;
    pendingSelections++;
    submitButton.disabled = true;
    issueStatus.textContent = "Reading selected text…";
    try {
      const result = await post(view.selection, {path: field.path, span: offset}, false, controller.signal);
      if (field.version !== version || field.selectionId !== selectionId || stopped || submitting) return;
      field.offset = offset;
      field.value.value = result.value;
      field.version++;
      field.issues = field.checks = [];
      field.status.value = "explicit";
      if (field.confirmed) field.confirmed.checked = false;
      if (field.rechecked) field.rechecked.checked = false;
      appearance(field);
      showMessage(errorMessage, "");
      edited();
    } catch (error) {
      if (error.name !== "AbortError" && field.selectionId === selectionId) showMessage(errorMessage, error.message);
    } finally {
      pendingSelections--;
      submitButton.disabled = submitting || stopped || pendingSelections > 0;
      if (!pendingSelections) issueStatus.textContent = editVersion === savedVersion ? "" : "Edits are kept here; checks update after saving.";
    }
  }

  for (const field of fields) {
    field.card.addEventListener("focusin", () => { setActive(field); if (!readOnly) edited(false); });
    field.card.addEventListener("click", () => setActive(field));
    field.card.addEventListener("input", event => {
      field.version++;
      field.selectionController?.abort();
      field.selectionId++;
      field.issues = field.checks = [];
      if ([field.value, field.status].includes(event.target)) clearCheckerIssues(field);
      if (event.target === field.value && !field.status.value) field.status.value = "explicit";
      if (event.target === field.status && field.status.value !== "explicit") {
        field.offset = null;
        field.value.value = "";
      }
      if ([field.value, field.status, field.note].includes(event.target)) {
        if (field.confirmed) field.confirmed.checked = false;
        if (field.rechecked) field.rechecked.checked = false;
      }
      appearance(field);
      edited();
    });
    field.spanButton.addEventListener("click", () => {
      if (!field.offset) return;
      const positions = field.offset.map(index => Array.from(source.value).slice(0, index).join("").length);
      source.focus();
      source.setSelectionRange(...positions);
    });
    field.card.addEventListener("keydown", event => {
      if (event.key === "Enter" && event.target === field.value) {
        event.preventDefault();
        queueSave();
        return;
      }
      if (event.key === "Tab" && event.target === field.heading) {
        const ordered = shown();
        const next = ordered[ordered.indexOf(field) + (event.shiftKey ? -1 : 1)];
        if (next) { event.preventDefault(); setActive(next, true); }
      }
      if (!readOnly && event.key.toLowerCase() === "a" && (event.target === field.heading)) {
        event.preventDefault();
        field.status.value = "absent";
        field.status.dispatchEvent(new Event("input", {bubbles: true}));
        field.note.focus();
      }
    });
    if (readOnly) {
      for (const control of [field.status, field.value, field.note, field.confirmed, field.reason, field.rechecked]) {
        if (control) control.disabled = true;
      }
    }
  }

  document.querySelector("#previous-issue").addEventListener("click", () => moveIssue(-1));
  document.querySelector("#next-issue").addEventListener("click", () => moveIssue(1));
  document.querySelector("#save-now").disabled = readOnly;
  document.querySelector("#save-now").addEventListener("click", () => queueSave());
  structure.addEventListener("change", () => { showFields(); edited(); });
  for (const control of [...flags, flagsReviewed]) control.addEventListener("change", edited);
  showFields();
  if (active && view.form.cursor) active.heading.scrollIntoView({block: "nearest"});
  saveState(readOnly ? "Finalized" : recovered ? "Recovered unsaved corrections…" : revision ? "Saved locally" : "", recovered);
  if (recovered) queueSave();
  editor.addEventListener("submit", event => {
    event.preventDefault();
    if (readOnly || submitting || stopped || pendingSelections) return;
    submitting = true;
    editor.inert = true;
    submitButton.disabled = true;
    savedState.textContent = "Submitting…";
    queueSave(true);
  });
  if (readOnly) return;
  source.addEventListener("pointerup", () => useSelection(true));
  source.addEventListener("keyup", event => { if (event.shiftKey) useSelection(true); });
  document.querySelector("#use-selection").addEventListener("click", () => useSelection(false));
  document.addEventListener("visibilitychange", () => { tick(); if (document.hidden) queueSave(); });
  window.addEventListener("pagehide", () => { tick(); queueSave(); });
  window.addEventListener("pageshow", event => { if (event.persisted) location.reload(); });
  setInterval(() => { if (!document.hidden) queueSave(); }, 15_000);
}

function startAdjudication() {
  const cards = document.querySelectorAll("[data-adjudication]");
  if (!cards.length) return;
  const error = document.querySelector("#adjudication-error");
  let active = null;
  for (const card of cards) {
    card.addEventListener("focusin", () => {
      if (active) active.classList.remove("active");
      active = card;
      card.classList.add("active");
    });
    card.elements.choice.addEventListener("change", () => {
      const manual = card.querySelector("[data-manual]");
      if (manual) manual.hidden = card.elements.choice.value !== "manual";
    });
  }
  document.querySelector("#use-selection").addEventListener("click", async () => {
    const offset = codepointSpan();
    if (!offset || !active?.querySelector("[data-manual]")) return;
    const card = active;
    try {
      const result = await post(card.dataset.adjudication, {path: card.dataset.path, span: offset});
      card.elements.choice.value = "manual";
      card.elements.choice.dispatchEvent(new Event("change"));
      card.elements.status.value = "explicit";
      card.elements.value.value = result.value;
      card.elements.start.value = offset[0];
      card.elements.end.value = offset[1];
      showMessage(error, "");
    } catch (exception) {
      showMessage(error, exception.message);
      error.scrollIntoView();
    }
  });
}

if (state) startEditor(JSON.parse(state.textContent));
else startAdjudication();
