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
  const changes = [];
  for (const name of [...new Set([...before.keys(), ...after.keys()])].sort()) {
    if (!before.has(name)) changes.push(["Added", name]);
    else if (!after.has(name)) changes.push(["Deleted", name]);
    else if (before.get(name) !== after.get(name)) changes.push(["Modified", name]);
  }
  return changes;
}
