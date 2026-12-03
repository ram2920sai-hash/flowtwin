(() => {
  const browserFetch = window.fetch.bind(window);
  const parentWindow = window.parent;
  const pending = [];
  let active;
  let started = false;
  let previousHeight = 0;

  function send(type, fields = {}) {
    parentWindow.postMessage({isStreamlitMessage: true, type, ...fields}, "*");
  }

  function resize() {
    const height = Math.max(document.body?.scrollHeight || 0, 780);
    if (height !== previousHeight) {
      previousHeight = height;
      send("streamlit:setFrameHeight", {height});
    }
  }

  function next() {
    if (active || !pending.length) return;
    active = pending.shift();
    send("streamlit:setComponentValue", {value: active.request, dataType: "json"});
  }

  window.fetch = (path, options = {}) => {
    if (typeof path !== "string" || !path.startsWith("/api/")) {
      return browserFetch(path, options);
    }
    const request = {
      id: crypto.randomUUID(),
      path,
      method: options.method || "GET",
      body: options.body ?? null,
      csrf: new Headers(options.headers).get("X-CSRF-Token"),
    };
    return new Promise((resolve, reject) => {
      pending.push({request, resolve, reject});
      next();
    });
  };

  window.addEventListener("message", event => {
    if (event.source !== parentWindow || event.origin !== location.origin
        || event.data?.type !== "streamlit:render") return;
    const reply = event.data.args?.reply;
    if (reply && active?.request.id === reply.id) {
      const current = active;
      active = undefined;
      try {
        current.resolve(new Response(reply.body, {
          status: reply.status,
          headers: {
            "Content-Type": reply.contentType || "application/json",
            "Content-Disposition": reply.attachment || "",
          },
        }));
      } catch (error) {
        current.reject(error);
      }
      next();
    }
    if (!started) {
      started = true;
      import("./app.js").catch(error => {
        console.error(error);
        const status = document.querySelector(".initial");
        if (status) status.textContent = "FlowTwin could not load. Reload the page to try again.";
      });
      new ResizeObserver(resize).observe(document.body);
    }
    resize();
  });

  document.addEventListener("click", async event => {
    const link = event.target.closest("a[href^='/api/'][href$='/export']");
    if (!link) return;
    event.preventDefault();
    const response = await fetch(link.getAttribute("href"));
    if (!response.ok) {
      window.alert("This scenario could not be exported.");
      return;
    }
    const url = URL.createObjectURL(await response.blob());
    const download = document.createElement("a");
    download.href = url;
    download.download = "flowtwin-scenario.csv";
    download.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  send("streamlit:componentReady", {apiVersion: 1});
})();
