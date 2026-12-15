/* Replay a sequence of standard quadratic changes of marking. The proof
   assumes distinct general complex points. No candidate code is executed. */
"use strict";
(() => {
  const examples={"5":[[1,2,3],[1,4,5]],"6":[[1,2,3],[4,5,6],[1,2,3]],"7":[[1,2,3],[1,4,5],[2,6,7],[3,4,5],[1,6,7]],"8":[[1,2,3],[1,4,5],[2,6,7],[3,4,8],[1,5,6],[2,7,8],[3,4,5],[1,6,7]],"9":[[1,2,3],[4,5,6],[7,8,9],[1,2,3],[4,5,6]],"10":[[1,2,3],[4,5,6],[1,7,8],[2,3,9],[4,5,10]]};
  const sum=a=>a.reduce((x,y)=>x+y,0);
  function gcd(a,b) { return b===0 ? a : gcd(b,a%b); }
  function replay(r,word) {
    if (!Number.isInteger(r)||r<5||r>10||!Array.isArray(word)||word.length>30)
      throw Error("Use 5–10 points and an array of up to 30 triples.");
    let D=1, b=Array(r).fill(0);
    const path=[[D,...b]];
    for(const [k,t] of word.entries()) {
      if (!Array.isArray(t)||t.length!==3||new Set(t).size!==3||
          t.some(i=>!Number.isInteger(i)||i<1||i>r))
        throw Error("Step "+(k+1)+" needs three distinct labels from 1 to "+r+".");
      const delta=D-sum(t.map(i=>b[i-1]));
      D+=delta;
      for(const i of t) b[i-1]+=delta;
      if(D<1||D>1000||Math.min(...b)<0)
        throw Error("Step "+(k+1)+" exceeds this browser checker's range.");
      if(D*D-sum(b.map(x=>x*x))!==1 || 3*D-sum(b)!==3)
        throw Error("The intersection numbers changed.");
      path.push([D,...b]);
    }
    const g=gcd(D,sum(b)), p=sum(b)/g, q=D/g;
    const surpluses=Array.from({length:q},(_,i)=>{
      const t=i+1,d=Math.floor((p*t+q-1)/q);
      return ((d+1)*(d+2)-r*t*(t+1))/2;
    });
    const status=surpluses.every(n=>n>0) ? "all orders" : "lower bound only";
    return {r,word,path,slope:[p,q],surpluses,status};
  }
  if(typeof module!=="undefined" && module.exports) {
    module.exports={replay,examples};
    if(require.main===module) {
      const assert=require("node:assert/strict");
      const grid=require("./cremona-grid.json"),finite=require("./grid.json");
      let matches=0;
      for(const {limit,examined,...expected} of grid) {
        const {r}=expected, result=replay(r,examples[r]);
        assert.deepEqual(result,expected);
        if(result.status!=="all orders") continue;
        const [p,q]=result.slope;
        for(const x of finite.filter(x=>x.r===r && x.mode==="split")) {
          assert.equal(x.status,"exact");
          assert.equal(x.upper,Math.ceil(p*x.m/q));
          matches++;
        }
      }
      assert.equal(matches,64);
      assert.throws(()=>replay(7,[[1,2,2]]));
      assert.equal(replay(7,examples[7].slice(0,-1)).status,"lower bound only");
      assert.equal(replay(7,[[1,2,3],[1,2,3]]).path.at(-1)[0],1);
      console.log("Six paths replayed. All 64 overlapping finite minima agree.");
    }
    return;
  }
  const form=document.getElementById("curve-lab");
  if (!form) return;
  const points=form.querySelector("select"), entry=form.querySelector("textarea");
  const out=form.querySelector("#cl-output"),steps=form.querySelector("pre");
  function render() {
    out.replaceChildren(); steps.textContent="";
    try {
      const {word,path,slope:[p,q],surpluses,status}=replay(+points.value,JSON.parse(entry.value));
      const miss=surpluses.findIndex(n=>n<=0);
      const verdict=document.createElement("strong");
      verdict.textContent=status==="all orders" ? "Exact for every positive order. " : "Lower bound only. ";
      const bound="Degree ≥ ⌈"+p+"m / "+q+"⌉. ";
      const msg=miss===-1 ? "All "+q+" counts have positive surplus." :
        "At order "+(miss+1)+" the surplus is "+surpluses[miss]+". The count cannot supply the matching form.";
      const line=document.createElement("p");
      line.append(verdict,bound,msg);
      out.append(line);
      steps.textContent=path.map(([d,...b],i)=>
        (i ? word[i-1].join(",") : "Start").padEnd(10)+"("+d+" | "+b.join(" ")+")"
      ).join("\n")+"\n\nSurpluses by order\n"+surpluses.join(", ");
    } catch(e) { out.textContent=e.message; }
  }
  function reset() {entry.value=JSON.stringify(examples[points.value]);render();}
  entry.addEventListener("input",()=>{out.textContent="Press Check steps to replay the edited sequence.";steps.textContent="";});
  points.addEventListener("change",reset);
  form.addEventListener("submit",e=>{e.preventDefault();render();});
  form.querySelector("button[type=button]").addEventListener("click",reset);
  reset();
})();
