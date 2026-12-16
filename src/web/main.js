import { loadPyodide } from "pyodide";

const canvas = document.getElementById("canvas");
const status = document.getElementById("status");

function showError(text) {
  status.textContent = text;
  status.classList.add("error");
  status.hidden = false;
}

async function main() {
  const errors = [];
  const pyodide = await loadPyodide({ stderr: (line) => errors.push(line) });
  pyodide.canvas.setCanvas2D(canvas);
  pyodide._api._skip_unwind_fatal_error = true;

  status.textContent = "Loading packages…";
  await pyodide.loadPackage([
    "pygame-ce",
    "numpy",
    "pillow",
    "pydantic",
    "mazegenerator-2.1.0-py3-none-any.whl",
  ]);

  status.textContent = "Loading game…";
  const zip = await fetch("game.zip");
  pyodide.unpackArchive(await zip.arrayBuffer(), "zip");

  pyodide.FS.mkdirTree("/home/pyodide/save");
  pyodide.FS.mount(pyodide.FS.filesystems.IDBFS, { autoPersist: true }, "/home/pyodide/save");
  await new Promise((resolve) => pyodide.FS.syncfs(true, resolve));

  status.hidden = true;
  canvas.focus();
  const code = await pyodide.runPythonAsync("from src.web import main\nawait main()");
  if (code !== 0) {
    showError(errors.join("\n"));
  }
}

main().catch((err) => showError(String(err)));