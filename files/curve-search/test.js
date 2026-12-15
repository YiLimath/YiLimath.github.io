"use strict";
const assert=require("node:assert/strict");
const {test}=require("node:test");
const {run,upper,rank,points,probe,propose}=require("./search.js");
const investigate=require("./agent.js");
const data=require("./grid.json");
const example=require("./proposal.json");
test("one direct count misses the square of a conic",()=>{
  const a=run(5,2,"direct");
  assert.equal(a.status,"upper bound only");
  assert.equal(a.test.rank,14);
  assert.equal(investigate(5,2).best.upper,4);
});
test("seven points give two different successful constructions",()=>{
  const a=run(7,16,"split"), b=run(7,16,"rotate");
  assert.deepEqual(a.factors,example.factors);
  assert.equal(b.factors.length,14);
  assert.ok(b.factors.every(f=>f.degree===3));
  assert.deepEqual(a.test,{degree:41,rows:952,columns:903,rank:903});
  assert.deepEqual(b.test,a.test);
});
test("modular rank loss is inconclusive, including with ten distinct points",()=>{
  const a=run(10,1,"direct",87);
  assert.equal(a.status,"upper bound only");
  assert.equal(a.test.rank,9);
  assert.equal(run(10,1,"direct",17).test.rank,10);
});
test("collinear points give deficient rank",()=>{
  assert.equal(probe(Array.from({length:10},(_,i)=>[i,0]),1,3).rank,4);
});
test("ten points of order six reproduce the expected dimension",()=>{
  const a=run(10,6,"direct");
  assert.equal(a.upper,20);
  assert.equal(a.test.rank,210);
});
test("one extra condition destroys the strict surplus",()=>{
  const f=structuredClone(example.factors);
  f[0].orders[0]++;
  assert.throws(()=>upper(7,16,f),/strict dimension/);
  assert.throws(()=>upper(5,2,[{degree:4,orders:[2,2,2,2,2]}]),/strict dimension/);
});
test("insufficient orders and malformed targets fail closed",()=>{
  const f=structuredClone(example.factors);
  f[1].orders[2]--;
  assert.throws(()=>upper(7,16,f),/Insufficient/);
  for (const x of [0,-1,1.5,17,Infinity,NaN,"1"]) assert.throws(()=>run(7,x));
  assert.throws(()=>run(11,1));
  assert.throws(()=>run(5,2,"random"));
  assert.throws(()=>run(5,2,"split",-1));
  assert.throws(()=>upper(7,16,[{degree:9,orders:[1]}]));
});
test("a change of question is rejected and the fallback works",()=>{
  const a=investigate(7,16,{...example,m:15});
  assert.equal(a.events[1].reason,"Target changed");
  assert.equal(a.best.mode,"split");
  assert.equal(a.best.upper,42);
});
test("the proposed factors are checked without trusting proposed verdicts",()=>{
  const a=investigate(7,16,{...example,upper:40,status:"exact"});
  assert.equal(a.events.length,2);
  assert.equal(a.best.mode,"custom");
  assert.equal(a.best.upper,42);
  assert.equal(a.attempts[0].test.rank,945);
  assert.equal(a.best.status,"exact");
});
test("stop after a successful direct test",()=>{
  assert.equal(investigate(10,1,example).events.length,1);
});
test("elimination allows row swaps and skipped pivots",()=>{
  assert.equal(rank([[0,0,1],[0,3,5],[0,6,10]]),2);
});
test("rebuild the complete grid, including mode, seed and verdict",()=>{
  const counts={direct:0,split:0,rotate:0},seen=new Set(),cache=new Map();
  for (const rec of data) {
    const {r,m,mode,seed}=rec, key=[r,m,mode].join("-");
    assert.ok(Object.hasOwn(counts,mode) && !seen.has(key));
    seen.add(key);
    assert.equal(seed,17);
    assert.equal(rec.prime,1009);
    assert.deepEqual(rec.points,points(r,seed));
    assert.deepEqual(rec.factors,propose(r,m,mode));
    assert.equal(rec.upper,upper(r,m,rec.factors));
    const id=[r,m,rec.upper].join("-");
    if (!cache.has(id)) cache.set(id,probe(rec.points,m,rec.upper-1));
    assert.deepEqual(rec.test,cache.get(id));
    const exact=rec.test.rank===rec.test.columns;
    assert.equal(rec.status,exact?"exact":"upper bound only");
    counts[mode]+=Number(exact);
  }
  assert.equal(seen.size,288);
  assert.equal(cache.size,116);
  assert.deepEqual(counts,{direct:76,split:96,rotate:96});
});
