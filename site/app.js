const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

fetch("data/contributions.json")
  .then((r) => r.json())
  .then((d) => {
    document.getElementById("merged").textContent = d.merged;
    document.getElementById("repos").textContent = d.repos;
    document.getElementById("open").textContent = d.open;
    document.getElementById("updated").textContent = d.updated;

    const byRepo = {};
    for (const p of d.prs) {
      byRepo[p.repo] ??= { merged: 0, open: 0 };
      byRepo[p.repo][p.state] += 1;
    }
    const repos = Object.entries(byRepo).sort(
      (a, b) => b[1].merged - a[1].merged || b[1].open - a[1].open
    );
    document.getElementById("projects").innerHTML = repos
      .map(
        ([repo, c]) => `
        <a class="project" href="https://github.com/${esc(repo)}/pulls?q=is%3Apr+author%3A${esc(d.user)}">
          <span class="name">${esc(repo)}</span>
          <span class="count">${c.merged} merged${c.open ? ` · ${c.open} in review` : ""}</span>
        </a>`
      )
      .join("");

    const list = document.getElementById("prs");
    const render = (f) => {
      list.innerHTML = d.prs
        .filter((p) => f === "all" || p.state === f)
        .map(
          (p) => `
          <li>
            <span class="badge ${p.state}">${p.state === "merged" ? "merged" : "in review"}</span>
            <a href="${esc(p.url)}">${esc(p.title)}</a>
            <span class="meta">${esc(p.repo)}#${p.number} · ${esc(p.date)}</span>
          </li>`
        )
        .join("");
    };
    render("all");
    document.querySelectorAll(".filters button").forEach((b) =>
      b.addEventListener("click", () => {
        document.querySelectorAll(".filters button").forEach((x) => x.classList.remove("on"));
        b.classList.add("on");
        render(b.dataset.f);
      })
    );
  });
