// node visuals-kit/record.mjs experiments/004-teaching-a-neural-net-tic-tac-toe/visuals/brain-view.record.mjs
export const options = {page: './brain-view.html', selector: '.stage', poster: 0.45};

export default async function (r) {
  // start from an empty board: only the bias talks, and it says "no"
  await r.eval(() => { board = Array(9).fill(''); update(); });
  await r.wait(1.2);

  await r.click('.input', 0);              // X top-left: the neuron wakes a little
  await r.wait(1.6);
  await r.click('.input', 1);              // X top-middle: two in a row, it fires
  await r.wait(2.4);

  await r.click('.input', 4);              // centre: X ...
  await r.click('.input', 4, {move: 0.2}); // ... then O. Its weight is 0, so its sparks fizzle at the synapse
  await r.wait(2.0);

  await r.drag('.syn', 1, {dy: 60});       // turn top-middle's synapse negative: its X now pushes down
  await r.wait(2.2);
  await r.drag('.syn', 1, {dy: -60});      // and back
  await r.hideCursor();
  await r.wait(1.6);
}
