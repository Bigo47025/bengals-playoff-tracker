// Bengals playoff tracker: draws the page from data/standings.json.
const $ = (id) => document.getElementById(id);

function seedTable(rows, withSeed) {
  const head = `<thead><tr>${withSeed ? "<th>Seed</th>" : ""}<th class="team">Team</th><th>W-L</th><th>Div</th><th>Conf</th><th>Diff</th></tr></thead>`;
  const body = rows.map((r) => `
    <tr class="${r.abbr === "CIN" ? "me" : ""}">
      ${withSeed ? `<td class="seed">${r.seed ?? ""}</td>` : ""}
      <td class="team">${r.name}${withSeed && r.role ? `<small>${r.role}</small>` : ""}</td>
      <td>${r.record}</td><td>${r.div}</td><td>${r.conf}</td>
      <td>${r.diff > 0 ? "+" : ""}${r.diff}</td>
    </tr>`).join("");
  return head + `<tbody>${body}</tbody>`;
}

function fmtDate(iso) {
  const d = new Date(iso + "T12:00:00");
  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

(window.STANDINGS ? Promise.resolve(window.STANDINGS) : fetch("data/standings.json").then((r) => r.json()))
  .then((d) => {
    const b = d.bengals;
    $("asof").textContent =
      `Through games on ${fmtDate(d.last_final_date)} · ${d.games_final} of ${d.games_total} regular-season games played`;

    $("stats").innerHTML = [
      ["Record", b.record],
      ["AFC seed", b.afc_seed ? "#" + b.afc_seed : "out"],
      ["AFC North", ["1st", "2nd", "3rd", "4th"][b.division_rank - 1]],
      ["Games left", b.games_left],
      ["Division magic #", b.magic_number_for_division],
    ].map(([k, v]) => `<div class="stat"><span>${k}</span><strong>${v}</strong></div>`).join("");

    $("sched").innerHTML = b.remaining.map((g) => `
      <li><span class="wk">Wk ${g.week}</span>
          <span class="opp">${g.where} ${g.opponent}</span>
          <span class="dt">${fmtDate(g.date)}</span></li>`).join("");

    $("afc").innerHTML = seedTable(d.AFC.seeds, true);
    $("nfc").innerHTML = seedTable(d.NFC.seeds, true);
    $("north").innerHTML = seedTable(d.AFC.divisions.North, false);
    $("hunt").innerHTML = seedTable(d.AFC.in_the_hunt, false);
  })
  .catch(() => { $("asof").textContent = "Standings could not be loaded. Please refresh."; });
