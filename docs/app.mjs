import {snapshot, compareMaps, readBaseline, possibleRenames} from "./check.mjs";

const field = id => document.getElementById(id);
const status = field("status");
const changes = field("changes");
let original = new Map();

async function run(action, output = status) {
  const controls = document.querySelectorAll("input,button");
  for (const control of controls) control.disabled = true;
  try {
    await action();
  } catch (error) {
    output.textContent = error.name === "NotReadableError"
      ? "The file changed or became unavailable. Choose it again and retry."
      : error.message;
  } finally {
    for (const control of controls) control.disabled = false;
  }
}

function line(text) {
  const item = document.createElement("li");
  item.textContent = text;
  changes.append(item);
}

function display(before, after, title) {
  changes.replaceChildren();
  const rows = compareMaps(before, after);
  status.textContent = title + " · " + before.size + " original / " + after.size +
    " current · " + (rows.length ? rows.length + " filename entries changed" : "No changes");
  for (const [kind, name] of rows) line(kind + " · " + name);
  for (const [oldName, newName] of possibleRenames(before, after)) {
    line("Possible rename · " + oldName + " → " + newName + " (identical contents)");
  }
}

for (const id of ["baseline", "original"]) {
  field(id).onchange = () => run(async () => {
    changes.replaceChildren();
    original = null;
    const input = field(id);
    field(id === "original" ? "baseline" : "original").value = "";
    status.textContent = "Reading original fingerprints…";
    original = id === "baseline" && input.files.length
      ? readBaseline(await input.files[0].text()) : await snapshot(input.files);
    status.textContent = "Original ready · " + original.size + " files. Choose the current files to compare.";
  });
}

field("current").onchange = () => {
  changes.replaceChildren();
  status.textContent = "Current selection updated. Choose Compare files to check it.";
};

field("compare").onclick = () => run(async () => {
  changes.replaceChildren();
  if (!original) throw new Error("Choose the original files or open a valid baseline first.");
  status.textContent = "Checking current files…";
  display(original, await snapshot(field("current").files), "Selected files");
});

field("example").onclick = () => run(async () => {
  const before = await snapshot([new File(["cat"], "note.txt"), new File(["same"], "old.txt")]);
  const after = await snapshot([new File(["cut"], "note.txt"), new File(["same"], "new.txt")]);
  display(before, after, "Sample files");
});

field("save").onclick = () => run(() => {
  if (!original) throw new Error("Choose valid original files before saving.");
  const data = {version: 1, algorithm: "SHA-256", files: Object.fromEntries(original)};
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type: "application/json"}));
  link.download = "integrity-baseline.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});

const verdict = field("verdict");
for (const id of ["download", "expected"]) field(id).oninput = () => { verdict.textContent = ""; };
field("verify").onclick = () => run(async () => {
  const file = field("download").files[0];
  const expected = field("expected").value.trim().toLowerCase();
  if (!file) throw new Error("Choose the downloaded file first.");
  if (!/^[a-f0-9]{64}$/.test(expected)) throw new Error("Paste a SHA-256 fingerprint with exactly 64 hexadecimal characters.");
  verdict.textContent = "Checking the file…";
  const actual = (await snapshot([file])).get(file.name);
  verdict.textContent = (actual === expected ? "Match. " : "Mismatch. ") + file.name + " has SHA-256 " + actual;
}, verdict);
