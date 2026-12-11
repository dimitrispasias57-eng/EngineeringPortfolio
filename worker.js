const CDN = "https://cdn.jsdelivr.net/pyodide/v0.29.4/full/";
importScripts(CDN + "pyodide.js");
let runtime;
async function resource(path) {
  const response = await fetch(path);
  if (!response.ok) throw Error("Could not load " + path);
  return response;
}
async function initialize() {
  const [py, manifest, bridge] = await Promise.all([
    // This lock retains upstream wheel hashes and omits optional plotting packages.
    loadPyodide({
      indexURL: CDN,
      packageBaseUrl: CDN,
      lockFileURL: new URL("browser-lock.json", self.location.href).href,
    }),
    resource("runtime.json").then((r) => r.json()),
    resource("bridge.py").then((r) => r.text()),
  ]);
  const archive = await (await resource("runtime.zip?v=" + manifest.sha256)).arrayBuffer();
  const bytes = new Uint8Array(await crypto.subtle.digest("SHA-256", archive));
  if (
    Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("") !==
    manifest.sha256
  )
    throw Error("Runtime checksum mismatch. Reload the page.");
  py.unpackArchive(archive, "zip", { extractDir: "/projects" });
  py.runPython("import sys; sys.path.insert(0, '/projects')");
  py.runPython(bridge);
  return py;
}
async function compute({ id, path, body }) {
  try {
    const py = await (runtime ||= initialize());
    if (path === "hub") {
      await py.loadPackage("pydantic");
      py.globals.set("q", body.question);
      const keys = py
        .runPython("from hub.routing import detect; ','.join(detect(q))")
        .split(",");
      const tool = body.tool || (keys.length === 1 ? keys[0] : "");
      if (tool === "pipeline")
        await py.loadPackage(["pandas", "scipy", "coolprop"]);
      if (tool === "cooling") await py.loadPackage("numpy");
      if (tool === "copilot") await py.loadPackage("sqlite3");
    } else if (path === "copilot") await py.loadPackage("sqlite3");
    else await py.loadPackage(["numpy", "pydantic"]);
    py.globals.set("op", path);
    py.globals.set("payload", JSON.stringify(body));
    const data = JSON.parse(py.runPython("handle(op, json.loads(payload))"));
    postMessage({ id, data });
  } catch (error) {
    postMessage({
      id,
      error: String(error.message || error)
        .split("\n")
        .filter(Boolean)
        .slice(-1)[0],
    });
  }
}
let queue = Promise.resolve();
onmessage = (event) => {
  queue = queue.then(() => compute(event.data));
};
