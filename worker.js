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
  const result = py.runPython(source);
  const cells = result.toJs().slice();
  result.destroy();
  postMessage({cells}, [cells.buffer]);
}
render().catch(error => postMessage({error: String(error)}));
