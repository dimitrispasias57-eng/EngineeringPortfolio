const workerURL = new URL("worker.js", document.currentScript.src);
let computeWorker;
let counter = 0;
const pending = new Map();
function stopWorker(reason) {
  if (computeWorker) computeWorker.terminate();
  computeWorker = undefined;
  for (const { reject, timer } of pending.values()) {
    clearTimeout(timer);
    reject(Error(reason));
  }
  pending.clear();
}
function browserCompute(path, body) {
  if (!computeWorker) {
    computeWorker = new Worker(workerURL);
    computeWorker.onerror = () =>
      stopWorker(
        "The browser runtime could not load. Check the connection and retry.",
      );
    computeWorker.onmessage = ({ data }) => {
      const job = pending.get(data.id);
      if (!job) return;
      clearTimeout(job.timer);
      pending.delete(data.id);
      if (data.error) job.reject(Error(data.error));
      else job.resolve(data.data);
    };
  }
  return new Promise((resolve, reject) => {
    const id = ++counter;
    const timer = setTimeout(
      () =>
        stopWorker(
          "Run timed out. Retry with a smaller example or a faster connection.",
        ),
      150000,
    );
    pending.set(id, { resolve, reject, timer });
    computeWorker.postMessage({ id, path, body });
  });
}
function saveReport(filename, content) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(
    new Blob([content], { type: "application/octet-stream" }),
  );
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 5000);
}
