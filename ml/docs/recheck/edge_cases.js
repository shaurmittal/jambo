// Run with node edge_cases.js. Independent arithmetic checks, not a simulator replay.
"use strict";
function check(ok) {
  if (!ok) throw Error("unexpected result");
}

// A quiet style-colour under a one-unit threshold in each half of 14 days.
let pairs = 0, fast = 0, adjacent = 0;
for (let a = 1; a <= 14; a++) {
  for (let b = a + 1; b <= 14; b++) {
    pairs++;
    if (a <= 7 && b >= 8) {
      fast++;
      if (b - a === 1) adjacent++;
    }
  }
}
check(pairs === 91 && fast === 49 && adjacent === 1);

// For odd lengths the first half has one more day. Before a complete
// window there is no promotion to fast, regardless of the sale count.
let windows = 0;
for (let days = 7; days <= 42; days++) {
  for (let today = 1; today <= 84; today++) {
    const start = today - days + 1, second = today - Math.floor(days/2) + 1;
    check((start < 1) === (today < days));
    if (start < 1) continue;
    check(second - start === Math.ceil(days/2));
    check(today - second + 1 === Math.floor(days/2));
    windows++;
  }
}

// An ordinary size line, with effective minimum equal to pack size,
// sufficient cash and no manual change. Test every target gap from 1 to 24.
const packs = [];
for (const pack of [1,6,12]) {
  let same = 0, smaller = 0, multiple = 0;
  for (let gap = 1; gap <= 24; gap++) {
    const order = cap => Math.ceil(Math.max(pack,Math.min(gap,cap))/pack)*pack;
    const careful = order(1), normal = order(gap);
    if (careful > 1) multiple++;
    if (careful === normal) same++;
    if (careful < normal) smaller++;
  }
  check(same === pack && smaller === 24-pack);
  packs.push({pack,multiple,same,smaller});
}

// Track a single size. Compare the counter with received non-launch
// units plus the outstanding non-launch balance after each action.
let paths = 0, checks = 0;
{
  for (const launch of [false,true]) {
    for (const qty of [1,6,12]) {
      for (let landed = 0; landed <= qty; landed++) {
        for (let first = 0; first <= landed; first++) {
          let firstBuy = null, refilled = 0, received = 0, pending = 0;
          function verify() { check(refilled === received + pending); checks++; }
          function order(id,n,isInitial) {
            if (launch && firstBuy === null) firstBuy = id;
            if (firstBuy !== id) refilled += n;
            if (!isInitial) pending += n;
            verify();
          }
          function settle(id,arrived,cancel,allArrived,isInitial) {
            if (firstBuy === id && cancel) {
              if (!allArrived) firstBuy = null;
            } else if (cancel) refilled -= cancel;
            if (!isInitial) { received += arrived; pending -= arrived + cancel; }
            verify();
          }
          order(1,qty,launch);
          if (first) settle(1,first,0,first,launch);
          if (first < qty) settle(1,landed-first,qty-landed,landed,launch);
          const retry = launch && landed === 0;
          order(2,qty,retry);
          settle(2,qty,0,qty,retry);
          order(3,qty,false);
          settle(3,0,qty,0,false);
          check(firstBuy === (launch ? (retry ? 2 : 1) : null));
          paths++;
        }
      }
    }
  }
}
// Apply the owner deadline to complete and split supplier schedules.
let deadlines = 0;
for (const qty of [1,6,12]) {
  for (let first = 0; first <= qty; first++) {
    for (const deadline of [1,2,3,4,5]) {
      const events = [[2,first],[4,qty-first]].filter(e => e[1] > 0);
      const received = events.filter(e => e[0] <= deadline).reduce((n,e)=>n+e[1],0);
      const cancelled = qty - received;
      check(cancelled === (deadline < 2 ? qty : deadline < 4 ? qty-first : 0));
      deadlines++;
    }
  }
}
const cap = (sales,refills,stock,incoming) =>
  Math.max(sales-refills,stock+incoming <= 0 ? 1 : 0);
check(cap(0,0,0,0) === 1 && cap(0,0,0,1) === 0);
check(cap(1,0,1,0) === 1 && cap(1,1,1,0) === 0);
check(cap(1,6,5,0) === 0 && cap(1,6,0,0) === 1);
// Five ordered sizes plus one extra. A 10% break at six cartons.
const ratio = [2,2,2,2,2,1], needed = [12,12,12,12,12,0];
const cartonCount = Math.max(...ratio.map((n,i) => Math.ceil(needed[i]/n)));
const shipped = ratio.map(n => n*cartonCount);
const quoteCents = shipped.reduce((a,b)=>a+b,0)*900;
check(cartonCount === 6 && shipped[5] === 6 && quoteCents === 59400);
check(quoteCents <= needed.reduce((a,b)=>a+b,0)*1000);
console.log(JSON.stringify({pairs,fast,adjacent,windows,packs,paths,checks,deadlines}));
