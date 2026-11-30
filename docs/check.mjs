export async function snapshot(files) {
  const hashes = new Map();
  for (const file of files) {
    if (hashes.has(file.name)) throw new Error("Each set needs unique filenames.");
    const digest = await crypto.subtle.digest("SHA-256", await file.arrayBuffer());
    hashes.set(file.name, Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2,"0")).join(""));
  }
  return hashes;
}

export async function compare(original, current) {
  const before = await snapshot(original);
  const after = await snapshot(current);
  return compareMaps(before, after);
}

export function compareMaps(before, after) {
  const changes = [];
  for (const name of [...new Set([...before.keys(), ...after.keys()])].sort()) {
    if (!before.has(name)) changes.push(["Added", name]);
    else if (!after.has(name)) changes.push(["Deleted", name]);
    else if (before.get(name) !== after.get(name)) changes.push(["Modified", name]);
  }
  return changes;
}

export function readBaseline(text) {
  const record = JSON.parse(text);
  if (!record || (record.version !== undefined && record.version !== 1) ||
      (record.algorithm !== undefined && record.algorithm !== "SHA-256") ||
      !record.files || typeof record.files !== "object" || Array.isArray(record.files)) {
    throw new Error("Choose a SHA-256 baseline JSON file.");
  }
  const entries = Object.entries(record.files);
  if (entries.some(([name, digest]) => !name || typeof digest !== "string" || !/^[a-f0-9]{64}$/i.test(digest))) {
    throw new Error("The baseline contains an invalid filename or fingerprint.");
  }
  return new Map(entries.map(([name, digest]) => [name, digest.toLowerCase()]));
}

export function possibleRenames(before, after) {
  function uniqueNames(hashes) {
    const names = new Map();
    for (const [name, hash] of hashes) names.set(hash, names.has(hash) ? null : name);
    return names;
  }
  const previous = uniqueNames(before);
  const current = uniqueNames(after);
  const hints = [];
  for (const [hash, oldName] of previous) {
    const newName = current.get(hash);
    if (oldName && newName && !after.has(oldName) && !before.has(newName)) hints.push([oldName, newName]);
  }
  return hints;
}
