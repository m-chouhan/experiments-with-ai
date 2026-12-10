// node visuals-kit/record.mjs experiments/004-teaching-a-neural-net-tic-tac-toe/visuals/maths-view.record.mjs
export const options = {page: './maths-view.html', selector: '.wrap', height: 1400, pad: 16, poster: 0.3};

export default async function (r) {
  await r.wait(1.0);
  await r.click('#step');                  // walk neuron 3 (top-right): nine products, + b, then σ
  await r.wait(6.4);
  await r.click('#all', 0, {move: 0.4});   // then all nine neurons, one row of W at a time
  await r.wait(14.4);
  await r.hideCursor();
  await r.wait(1.5);
}
