import {compare} from "./check.mjs";
const original = document.querySelector("#original");
const current = document.querySelector("#current");
const report = document.querySelector("#changes");
const status = document.querySelector("#status");
const controls = [...document.querySelectorAll("button,input")];

async function show(before, after, source) {
  controls.forEach(el => el.disabled = true);
  report.replaceChildren();
  status.textContent = "Calculating hashes…";
  try {
    const changes = await compare(before, after);
    status.textContent = source + " · " + (changes.length ? changes.length + " changed" : "No changes") +
      " · " + before.length + " original / " + after.length + " current";
    for (const [kind, name] of changes) {
      const line = document.createElement("li");
      line.textContent = kind + " · " + name;
      report.append(line);
    }
  } catch (error) {
    status.textContent = "Comparison failed. " + error.message;
  } finally {
    controls.forEach(el => el.disabled = false);
  }
}
document.querySelector("#compare").onclick = () => show([...original.files], [...current.files], "Selected files");
document.querySelector("#example").onclick = () => show(
  [new File(["cat"], "note.txt"), new File(["old"], "old.txt")],
  [new File(["cut"], "note.txt"), new File(["new"], "new.txt")], "Sample files");
for (const input of [original,current]) input.onchange = () => {
  status.textContent = "Selection updated. Compare files to see the new report.";
  report.replaceChildren();
};
