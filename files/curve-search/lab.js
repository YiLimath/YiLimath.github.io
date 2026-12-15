/* Presentation only. All computation happens locally in a dedicated worker. */
(() => {
  const form = document.getElementById("curve-lab");
  if (!form) return;
  const el = id => form.querySelector("#cl-"+id);
  const button = el("run"), output = el("output"), save = el("save");
  let worker, url;
  function clear() {
    if (worker) worker.terminate();
    if (url) URL.revokeObjectURL(url);
    worker = url = undefined;
    save.hidden = true;
    el("details").hidden = true;
    el("details").open = false;
    output.replaceChildren();
    button.disabled = false;
  }
  function line(label,message) {
    const p = document.createElement("p"), b = document.createElement("strong");
    b.textContent = label + "  ";
    p.append(b, message);
    output.append(p);
  }
  function show(data) {
    clear();
    if (data.error) { line("Stopped.",data.error); return; }
    const {test:t, upper:u, factors:fs, prime, r, m} = data;
    const exact = t.rank === t.columns;
    line(exact ? "Minimum degree "+u+"." : "Degree at most "+u+".",
         "For "+r+" general points, each of order at least "+m+".");
    const degreeList = fs.every(f=>f.degree===fs[0].degree) && fs.length>2 ?
      fs.length+" × "+fs[0].degree : fs.map(f=>f.degree).join(" + ");
    line("Construct.",fs.length===1 ?
         "One form of degree "+u+" has more coefficients than conditions." :
         "Multiply "+fs.length+" forms. Their degrees add to "+u+" ("+
         degreeList+"). The orders add at each point.");
    line("Exclude.","In degree "+t.degree+", the matrix has "+t.rows+
         " rows and "+t.columns+" columns. Its rank modulo "+prime+" is "+t.rank+".");
    line(exact ? "Conclusion." : "Next step.",exact ?
         "Every column has a pivot. No lower degree works for general complex points." :
         "The test is inconclusive. Try splitting the multiplicity or changing the configuration.");
    el("record").textContent=JSON.stringify(data,null,2);
    const head=document.createElement("thead"), body=document.createElement("tbody");
    function row(part,items,header=false) {
      const tr = document.createElement("tr");
      items.forEach((v,i) => {
        const cell = document.createElement(header || !i ? "th" : "td");
        if (header || !i) cell.scope = header ? "col" : "row";
        cell.textContent = v;
        if (!header && i && v>Math.min(...items.slice(1))) cell.className="cl-mark";
        tr.append(cell);
      });
      part.append(tr);
    }
    const sums=Array(r).fill(0);
    row(head,["Degree",...sums.map((_,i)=>"P"+(i+1))],true);
    fs.forEach(f => {
      row(body,[f.degree,...f.orders]);
      f.orders.forEach((n,i)=>sums[i]+=n);
    });
    row(body,["Σ "+u,...sums]);
    el("table").replaceChildren(head,body);
    el("details").hidden=false;
    url = URL.createObjectURL(new Blob([el("record").textContent],{type:"application/json"}));
    save.href=url;
    save.download="curves-"+r+"-"+m+"-"+data.mode+".json";
    save.hidden=false;
  }
  form.addEventListener("input",clear);
  form.addEventListener("submit",event => {
    event.preventDefault();
    clear();
    button.disabled=true;
    line("Computing…","Building the matrix and reducing it modulo 1009.");
    try {
      const active = new Worker("/files/curve-search/search.js");
      worker = active;
      active.onmessage = e => { if (worker===active) show(e.data); };
      active.onerror = () => {
        if (worker===active) show({error:"Worker unavailable. Use the offline download below."});
      };
      active.postMessage({r:+el("r").value,m:+el("m").value,mode:el("mode").value,seed:+el("seed").value});
    } catch { show({error:"Worker unavailable. Use the offline download below."}); }
  });
  el("mode").addEventListener("change",() => form.requestSubmit());
  form.requestSubmit();
})();
