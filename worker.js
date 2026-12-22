const cdn = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
async function render() {
  importScripts(cdn + "pyodide.js");
  const py = await loadPyodide({indexURL: cdn});
  const [source] = await Promise.all([
    fetch("render.py").then(r => {
      if (!r.ok) throw Error(r.status);
      return r.text();
    }),
    py.loadPackage("numpy")
  ]);
  py.runPython(source);
  // The fully open pose is already in start.bin for the initial animation.
  for (const phase of [0, 2, 1, 3]) {
    const result = py.runPython(`pose(${phase / 4})`);
    const cells = result.toJs().slice();
    result.destroy();
    postMessage({phase,cells}, [cells.buffer]);
  }
  close();
}
render().catch(error => postMessage({error: String(error)}));
