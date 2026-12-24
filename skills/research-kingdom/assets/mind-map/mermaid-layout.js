// Playwright evaluates this function in an isolated local page. Mermaid determines the layout.
async ({index, code, labels, lang, colours}) => {
  const ns = "http://www.w3.org/2000/svg";
  const target = document.getElementById("map");
  const input = await mermaid.render("diagram" + index, code);
  target.innerHTML = input.svg;
  const svg = target.querySelector("svg");
  const overview = index === 0;
  const groups = [...svg.querySelectorAll("g.node, g.mindmap-node")];
  const keys = Object.keys(labels);
  const check = (ok, message) => {
    if (!ok) throw Error("Diagram " + index + ". " + message);
  };
  check(groups.length === keys.length, "Rendered node count differs from the plan.");
  check(!svg.querySelector("script,foreignObject,image,iframe,object,embed,animate,set"),
        "Only static SVG text and shapes are allowed.");
  for (const node of [svg, ...svg.querySelectorAll("*")]) {
    for (const a of node.attributes) {
      check(!/^on/i.test(a.name) && (a.localName !== "href" || a.value.startsWith("#")),
            "Unexpected active content in SVG.");
    }
  }

  const palette = [
    ["#196D71", "#E4F5F2"], ["#2A588E", "#E9F1FD"],
    ["#86551C", "#FFF1D8"], ["#684590", "#F3EDFB"]
  ];
  const branch = node => {
    const match = node.getAttribute("class").match(/\bsection-(?:edge-)?(\d+)\b/);
    return palette[Number(match?.[1] || 0) % palette.length];
  };
  const paint = (node, prop, value) => node.style.setProperty(prop, value, "important");
  if (overview) {
    for (const line of svg.querySelectorAll("path.edge")) {
      paint(line, "stroke", branch(line)[0]);
      paint(line, "stroke-opacity", "0.55");
      paint(line, "stroke-width", line.classList.contains("edge-depth-1") ? "5" : "2.5");
    }
    // Read the first branch from the left for Mermaid's bilateral tree layout.
    const edges = svg.querySelector("g.mindmap-edges");
    const first = groups[1]?.querySelector("rect");
    const width = svg.viewBox.baseVal.width;
    if (edges && first && first.getBBox().x > width / 2 && !edges.hasAttribute("transform")) {
      edges.setAttribute("transform", "translate(" + width + ",0) scale(-1,1)");
      for (const group of groups) {
        const rect = group.querySelector("rect");
        const box = rect.getBBox();
        rect.setAttribute("x", width - box.x - box.width);
      }
    }
  }

  // Balance soft line breaks on word boundaries. Labels and the .mmd source are never truncated.
  function fit(text, label, box) {
    const maxWidth = box.width - 15;
    const maxHeight = box.height - 10;
    const breaks = [...new Intl.Segmenter(lang, {granularity:"word"}).segment(label)]
      .map(x => x.index).filter(i => i && !/^[\s.。？！!，、,?）)%：:；;’]/u.test(label.slice(i))
        && !/[（(‘]$/u.test(label.slice(0, i)) && !/^[年月日]$/u.test(label[i]));
    const cuts = [0, ...breaks, label.length];
    for (let size = 18; size >= 14; --size) {
      paint(text, "font-size", size + "px");
      const lengths = new Map();
      function measure(s) {
        if (!lengths.has(s)) {
          text.textContent = s;
          lengths.set(s, text.getComputedTextLength());
        }
        return lengths.get(s);
      }
      const total = measure(label);
      const step = size * 1.28;
      const maxRows = 1 + Math.floor((maxHeight - size) / step);
      for (let rows = Math.max(1, Math.ceil(total / maxWidth - .05)); rows <= maxRows; rows++) {
        const memo = new Map();
        function wrap(start, remaining) {
          if (!remaining) return start === label.length ? {score:0, lines:[]} : null;
          const name = start + "-" + remaining;
          if (memo.has(name)) return memo.get(name);
          let best = null;
          for (const end of cuts) {
            if (end <= start || (remaining === 1) !== (end === label.length)) continue;
            const part = label.slice(start, end).trim();
            if (!part) continue;
            const width = measure(part);
            if (width > maxWidth) break;
            const rest = wrap(end, remaining - 1);
            if (!rest) continue;
            const score = rest.score + Math.pow((width - total / rows) / size, 2)
              - (/[，,]$/u.test(part) ? 5 : 0);
            if (!best || score < best.score) best = {score, lines:[part, ...rest.lines]};
          }
          memo.set(name, best);
          return best;
        }
        const chosen = wrap(0, rows);
        if (!chosen) continue;
        text.replaceChildren();
        for (const [i, line] of chosen.lines.entries()) {
          const span = document.createElementNS(ns, "tspan");
          span.setAttribute("x", box.x + box.width / 2);
          span.setAttribute("y", box.y + box.height / 2 + size * .36 + (i - (rows - 1) / 2) * step);
          span.textContent = line;
          text.append(span);
        }
        const b = text.getBBox();
        if (b.x >= box.x + 2 && b.x + b.width <= box.x + box.width - 2 &&
            b.y >= box.y && b.y + b.height <= box.y + box.height) return;
      }
    }
    check(false, "Give this label more room or split it by meaning. " + label);
  }

  const norm = s => s.replace(/\s+/gu, "");
  const used = new Set();
  const bounds = [];
  for (const [i, group] of groups.entries()) {
    const id = group.dataset.id?.replace(/^n:/, "") ||
      (overview ? keys[i] : group.id.match(/-flowchart-(p\d+)-\d+$/)?.[1]);
    const value = labels[id];
    check(value && !used.has(id) && norm(group.textContent) === norm(value),
          "Check label " + id + " against the Mermaid rendering.");
    used.add(id);
    const rect = group.querySelector("rect");
    check(rect, "Missing rectangular node " + id);
    const box = rect.getBBox();
    const isLeaf = id.startsWith("q");
    const [ink, light] = branch(group);
    const role = Object.keys(colours).find(k => group.classList.contains("rk" + k));
    const style = overview ? (id === "rk0" ? colours.topic :
      isLeaf ? [light, ink, ink] : [ink, ink, "#ffffff"]) : colours[role];
    check(style, "Missing role for " + id);
    rect.setAttribute("rx", overview ? 8 : 6);
    rect.setAttribute("ry", overview ? 8 : 6);
    paint(rect, "fill", style[0]);
    paint(rect, "stroke", style[1]);
    paint(rect, "stroke-width", "1.4px");
    const text = document.createElementNS(ns, "text");
    text.setAttribute("text-anchor", "middle");
    paint(text, "font-family", '"Microsoft JhengHei","Microsoft YaHei","Noto Sans CJK TC",Arial,sans-serif');
    paint(text, "font-weight", overview || role === "topic" || role === "result" ? "700" : "400");
    paint(text, "fill", style[2]);
    group.replaceChildren(rect, text);
    group.dataset.key = id;
    group.setAttribute("aria-label", value);
    fit(text, value, box);
    check(norm(text.textContent) === norm(value), "A node lost text.");
    const b = rect.getBoundingClientRect();
    check(bounds.every(t => Math.min(t.right,b.right) <= Math.max(t.left,b.left) + 1 ||
                            Math.min(t.bottom,b.bottom) <= Math.max(t.top,b.top) + 1),
          "Overlapping nodes. Split the diagram or adjust its layout.");
    bounds.push(b);
  }
  const outer = svg.getBoundingClientRect();
  check(bounds.every(b => b.left >= outer.left - 1 && b.right <= outer.right + 1 &&
    b.top >= outer.top - 1 && b.bottom <= outer.bottom + 1), "Diagram extends beyond viewBox.");
  svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
  return new XMLSerializer().serializeToString(svg);
}
