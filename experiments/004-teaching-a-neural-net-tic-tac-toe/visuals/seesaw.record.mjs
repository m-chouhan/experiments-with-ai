// node visuals-kit/record.mjs experiments/004-teaching-a-neural-net-tic-tac-toe/visuals/seesaw.record.mjs
export const options = {page: './seesaw.html', selector: '.wrap', height: 1300, pad: 16, poster: 0.95};

export default async function (r) {
  await r.wait(0.8);
  await r.click('#trained');                          // the real net: blocks nothing, -6.04 on both pans
  await r.wait(2.5);
  await r.drag('.sl input', 0, {dx: 95}, {dur: 1.2}); // crank "X on centre" up: board 1 fires... and so does board 3
  await r.wait(2.5);
  await r.click('#try', 0, {move: 0.5});              // hill-climber: stuck at 3 of 4, everything squeezed towards 0
  await r.wait(11.5);
  await r.hideCursor();
  await r.wait(1.2);
}
