/* Bounded, deterministic controller. Optional JSON can come from a human or
   model. No code in a proposal is executed. See build/ for the proof boundary. */
"use strict";
const {run, upper, propose} = require("./search.js");
function investigate(r,m,proposal=null) {
  const events=[], attempts=[];
  function trial(mode,seed,factors) {
    const rec=run(r,m,mode,seed,factors);
    attempts.push(rec);
    events.push({mode,seed,status:rec.status,degree:rec.upper,
      missingPivots:rec.test.columns-rec.test.rank});
    return rec;
  }
  function finish(best) {
    return {target:{r,m},events,attempts,best,
      next:best.status==="exact" ? "Write the two inequalities for this target." :
        "Keep the upper bound. Seek a smaller product or a separate geometric obstruction."};
  }
  let best=trial("direct",17);
  if (best.status==="exact") return finish(best);
  if (proposal!==null) {
    let improved=false;
    try {
      if (proposal.r!==r || proposal.m!==m) throw Error("Target changed");
      if (upper(r,m,proposal.factors)>=best.upper) throw Error("No improvement in degree");
      improved=true;
    } catch (err) {
      events.push({mode:"custom",status:"rejected",reason:err.message});
    }
    if (improved) best=trial("custom",17,proposal.factors);
  }
  for (const mode of ["split","rotate"]) {
    if (best.status==="exact") break;
    const u=upper(r,m,propose(r,m,mode));
    if (u<best.upper) best=trial(mode,17);
    else events.push({mode,status:"skipped",reason:"No improvement in degree"});
  }
  if (best.status!=="exact") best=trial(best.mode,18,best.factors);
  return finish(best);
}
module.exports=investigate;
if (require.main===module) {
  const [r,m,file]=process.argv.slice(2);
  const input=file ? JSON.parse(require("node:fs").readFileSync(file,"utf8")) : null;
  const result=investigate(Number(r),Number(m),input);
  console.error(JSON.stringify({events:result.events,next:result.next},null,2));
  console.log(JSON.stringify(result.best,null,2));
}
