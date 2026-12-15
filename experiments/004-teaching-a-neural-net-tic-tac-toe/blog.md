# Let's Build GPT From Scratch (Part 03): Teaching a Neural Net Tic-Tac-Toe

---

$$
\begin{array}{c|c|c}
X & X & \phantom{X} \\ \hline
\phantom{X} & O & \phantom{X} \\ \hline
\phantom{X} & \phantom{X} & \phantom{X}
\end{array}
\qquad \text{You're O. Where do you play?}
$$

You answered before you finished reading this sentence, right? Now the real question: **how** do you know? You just see two in a row, and you already know the answer.

In [the last post](https://mchouhan.co.in/blogs/lets-build-gpt-from-scratch-02/), we taught a single neuron to tell even numbers from odd ones. So how do we teach a machine patterns like these?

---

## Where are we?

A quick recap of [Part 02](https://mchouhan.co.in/blogs/lets-build-gpt-from-scratch-02/):

- A neuron takes some inputs, weighs each one, adds them up, and fires (or doesn't).
- It **learns** by guessing, checking how wrong it was, and nudging its weights a tiny bit.
- One neuron learned to tell even numbers from odd ones. :yay:

Stated ever so slightly more formally, the algorithm is as follows:

> 1. Start off with a neuron having random weights and a training set.
> 2. For the inputs of an example in the training set, compute the neuron's output: the weighted sum of its inputs plus the bias, passed through a function that squashes it into a number between 0 and 1.
> 3. Compare the output with the output that is known to be correct for the example, and nudge every weight in the direction that makes the error smaller: a big nudge if the output was far off, a small one if it was close.
> 4. Go to the next example in the training set and repeat steps 2–4 until the error stops shrinking.

What we will do today: neurons that feed off *other* neurons. By the end of this post you'll play tic-tac-toe against one. And maybe lose. hehe

---

## Attempt #1 : Nine neurons. What could go wrong?

So, if you had to teach a neural net tic-tac-toe, where would you start?

Let's start with what we already have. One neuron learned to answer one question: *is this number odd?*

A tic-tac-toe board has 9 cells. So what if we ask 9 questions? One neuron per cell, and each one answers: *how good is it to play here?*

```
neuron 0   neuron 1   neuron 2
neuron 3   neuron 4   neuron 5
neuron 6   neuron 7   neuron 8
```

Whichever neuron fires the brightest, that's where we play. Same trick as Part 02, just nine times.

Simple. What could go wrong? :P

Before we find out, we have a few questions to answer.

### How does a board become numbers?

A neuron only understands numbers. A board is X's, O's and dots.

First idea: X = 1, O = −1, empty = 0. Nine cells, nine numbers. Neat, right? Think about it for a second before you read on. :thinking:

There are two problems:

- **Empty is 0, and anything times 0 is 0.** Whatever weight a neuron gives an empty cell, it adds nothing. So a neuron can never say "this cell being empty here matters". In tic-tac-toe, empty cells are as important as filled ones!
- **Is X good or bad?** It depends on whose turn it is. X = +1, O = −1 means that for the same pattern, we end up nudging the numbers in opposite directions. For example:

$$
\begin{array}{cc}
\begin{array}{c|c|c}
X & X & \phantom{X} \\ \hline
  & O &   \\ \hline
  &   &
\end{array}
\qquad & \qquad
\begin{array}{c|c|c}
O & O & \phantom{O} \\ \hline
  & X &   \\ \hline
  &   &
\end{array}
\\[2.5em]
\text{O to move} \qquad & \qquad \text{X to move}
\end{array}
$$

For both of these boards, our neural net should push up the firing for the top-right cell (neuron 2). But by representing the symbols as +1/−1, we lose that: the two boards look like opposites, when they're really the same situation.

So instead, we give each cell three switches: is it *mine*? Is it *theirs*? Is it *empty*? And we ensure exactly one of them is 'ON'. "Mine" always means the player whose turn it is. That way the network never needs to know X from O. It just learns to play *its* side.

9 cells × 3 switches = **27 inputs**. Here's the board from the start of the post, seen from O's side:

$$
\begin{array}{ccccc}
\text{board} & & \text{mine (O)} & \text{theirs (X)} & \text{empty} \\[0.5em]
\begin{array}{c|c|c}
X & X & \phantom{X} \\ \hline
  & O &   \\ \hline
  &   &
\end{array}
& \rightarrow &
\begin{bmatrix} 0 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 0 \end{bmatrix}
&
\begin{bmatrix} 1 & 1 & 0 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix}
&
\begin{bmatrix} 0 & 0 & 1 \\ 1 & 0 & 1 \\ 1 & 1 & 1 \end{bmatrix}
\end{array}
$$

Three little boards, stacked. That's all the network ever sees. This trick is called **one-hot encoding**: a row of switches where exactly one is "hot". (In the code: `switches_for` in `game.py`.)

### How do we figure out the right (optimal) answer?

Step 3 of our loop says *compare with the output that is known to be correct*. So who tells us the correct move?

For tic-tac-toe, we can simply work it out. We can have a perfect player that plays every possible game to the end and tells us which moves are the best. We ask it about every position where someone has to move.
This is known as the **minimax** algorithm. [Watch this video for more details](https://www.youtube.com/watch?v=Xly7lpTQELI&t=55s).

For now, what's important is that there's a *deterministic* algorithm which gives us the optimal play for every board state. We're lucky. Most problems in the real world don't have a "perfect player", and so people spend a lot of time labeling datasets by hand (read [AI Is a Lot of Work](https://www.theverge.com/features/23764584/ai-artificial-intelligence-data-notation-labor-scale-surge-remotasks-openai-chatbots)).

For each position, the right answer (the *target*) is 9 numbers: 1 on the best move and 0 everywhere else. If n moves are equally good, we split the reward, i.e. 1/n each. For our board, this is how it would look:

$$
\text{target} =
\begin{bmatrix} 0 & 0 & 1 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix}
\qquad \text{block top-right. obviously.}
$$

### Wire it up

Each of the 9 neurons looks at all 27 switches. Every neuron has its own weight for every switch, plus a bias.

```
27 switches                    9 neurons

mine    ●●●●●●●●●  ─┐
theirs  ●●●●●●●●●  ─┼──────▶  ○○○○○○○○○   one per cell
empty   ●●●●●●●●●  ─┘
                   (every switch connects to every neuron)
```

27 × 9 weights + 9 biases = **252 numbers**. That's the whole brain.

More formally, neuron j is the same neuron from last post, with 27 inputs:

$$
y_j = \sigma\left(\sum_{k=1}^{27} w_{j,k}\, x_k + b_j\right)
$$

All nine at once is easier to write as a matrix. One row of *W* is one neuron:

$$
\underbrace{\begin{bmatrix} y_1 \\ y_2 \\ \vdots \\ y_9 \end{bmatrix}}_{y \; (9 \times 1)}
= \sigma \left(
\underbrace{\begin{bmatrix}
w_{1,1} & w_{1,2} & \cdots & w_{1,27} \\
w_{2,1} & w_{2,2} & \cdots & w_{2,27} \\
\vdots  & \vdots  & \ddots & \vdots   \\
w_{9,1} & w_{9,2} & \cdots & w_{9,27}
\end{bmatrix}}_{W \; (9 \times 27)}
\underbrace{\begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_{27} \end{bmatrix}}_{x \; (27 \times 1)}
+
\underbrace{\begin{bmatrix} b_1 \\ b_2 \\ \vdots \\ b_9 \end{bmatrix}}_{b \; (9 \times 1)}
\right)
$$

Or, in short: **y = σ(Wx + b)**. Here *x* is the 27 switches and *y* is the 9 cell scores.

And what's σ doing there? It's the **squash**. It takes any total, however big or small, and bends it into a number between 0 and 1: −5 becomes 0.01, 0 becomes 0.5, +5 becomes 0.99. Big positive total means "play here!", big negative means "no way", and the middle lets a neuron say "maybe".

<!-- interactive: readers drag a total along the squash curve, with the formula beside it -->
$$
\sigma(x) = \frac{1}{1 + e^{-x}}
$$
![The squash: −5 becomes 0.01, 0 becomes 0.5, +5 becomes 0.99](visuals/media/squash.png)

### Pick a move

Feed in a board, and out come 9 numbers. Skip the cells that are already taken, and play the brightest of the rest.

<!-- interactive: readers play a game against the nine neurons and see their 9 scores after every move -->
![A game against the nine neurons: the brighter the cell, the higher its score](visuals/media/play-one-layer.png)

### How do we grade our net?

Like last time, we intentionally hold back 20% of the positions and never train the net on them. Of the 4,520 valid game positions, we keep 3,616 to learn from and 904 to test on. That way we can grade it! A move counts as right if it's one of minimax's best moves.

Here's the grading, straight from the code (`evaluate` in `network.py`):

```python
def evaluate(self, examples):
    """Average loss ½ Σ (output - target)², and how often its move
    is one of the oracle's best moves."""
    total_loss = correct = 0
    for example in examples:
        output = self.feedforward(example.inputs)
        total_loss += 0.5 * np.sum((output - example.target) ** 2)
        move = max(empty_cells(example.board), key=lambda cell: output[cell])
        correct += move in example.best_moves
    return total_loss / len(examples), correct / len(examples)
```

See that `0.5 * np.sum((output - example.target) ** 2)` line? It measures how far off the 9 numbers are from the target. The math behind it goes back centuries. In simple terms, this is known as the **loss function**.

> **Reverie** (quoting from [Loss Functions and Their Origins](https://medium.com/data-science-collective/loss-functions-and-their-origins-5d4258bce317))
>
> In 1801, astronomer Giuseppe Piazzi discovered a planet-like object, which we know today as Ceres. This celestial body was observed for 40 days, with astronomers recording its position as frequently and accurately as possible. On the 41st day, Ceres disappeared behind the Sun, making it impossible to track its position. How would the astronomers find Ceres again? That question would soon be answered by the 24-year-old Carl Friedrich Gauss.
>
> He assumed that the errors in the collected data could be described by a Gaussian, and found out that the path that minimizes the **Mean Squared Error (MSE)** of all the datapoints would be Ceres' most likely path.

Back to the blog...

Our line is the same squared error, with two small changes: it adds up the 9 cells instead of averaging them, and halves the result.
But first, what's a good score? And where should our baseline sit?

The simplest idea is to grade it against a player who rolls a die: pick any empty cell at random. (`random_player_accuracy` in `train.py`.)

Turns out a player who just picks a random empty cell is right **58.3%** of the time. That was a bit higher than I anticipated. Why? Because lots of positions have more than one best move (almost half of them, I checked), so a random pick lands on one of them more often than you'd think. Anyway, this becomes the number we need to beat.

### So, how did it do?

```
          train    test
before    56.7%   55.9%
epoch 1   67.6%   67.5%
epoch 2   71.1%   68.4%
epoch 10  68.2%   66.8%
epoch 25  71.0%   68.4%
epoch 50  68.0%   65.2%

// epoch = one full pass over the training set:
//         the net sees each of the 3,616 positions once.
// We do 50 passes, because each nudge is tiny
// and one look isn't enough to learn from.
```

About **68%**. Random gets 58%. :/

It's better than random, so it did learn *something*. But two things bugged me:

- **The training score is just as bad.** It can't even get the positions it has *seen* right. It isn't memorising. It's stuck.
- **It got there after one pass.** Epoch 1: 67.5%. Then it wobbles around for 49 more epochs, and more training buys nothing.

That's not a network that needs more training. It's a network that has hit its ceiling.

### The board it misses

$$
\begin{array}{c|c|c}
O & \phantom{X} & \phantom{X} \\ \hline
\phantom{X} & X & \phantom{X} \\ \hline
\phantom{X} & X & \phantom{X}
\end{array}
\qquad \text{O to move. Where do you play?}
$$

Top-middle, right? X is about to win down the middle column.

Our nine neurons give top-middle **0.10** and bottom-right **0.16**. So it plays bottom-right, and X wins. :/

### Why?

Every switch gets one fixed weight, no matter what else is on the board. But a threat isn't one X, it's **two X's in a line, together**, and a neuron that only adds up separate clues has no way to say "together".

Let's make it concrete. Top-middle sits on two lines: the middle column and the top row. Here are four boards, each with two X's, and the O on the same cell on all of them:

$$
\begin{array}{cccc}
\text{1. block!} & \text{2. block!} & \text{3. harmless} & \text{4. harmless} \\[0.5em]
\begin{array}{c|c|c}
\phantom{X} & ? & \phantom{X} \\ \hline
\phantom{X} & X & \phantom{X} \\ \hline
O & X & \phantom{X}
\end{array}
&
\begin{array}{c|c|c}
X & ? & X \\ \hline
\phantom{X} & \phantom{X} & \phantom{X} \\ \hline
O & \phantom{X} & \phantom{X}
\end{array}
&
\begin{array}{c|c|c}
X & ? & \phantom{X} \\ \hline
\phantom{X} & X & \phantom{X} \\ \hline
O & \phantom{X} & \phantom{X}
\end{array}
&
\begin{array}{c|c|c}
\phantom{X} & ? & X \\ \hline
\phantom{X} & \phantom{X} & \phantom{X} \\ \hline
O & X & \phantom{X}
\end{array}
\end{array}
$$

In 1 and 2, X has two in a line through top-middle. You'd block there without thinking. In 3 and 4, top-middle has nothing to do with it. (In 3, the threat is bottom-right.) So the top-middle neuron should fire on 1 and 2, and stay quiet on 3 and 4.

Now remember, the neuron just adds things up: the bias, plus a fixed number for every X it sees. Call them c (centre), m (bottom-middle), l (top-left) and r (top-right). Then our four boards are just four sums, and four wishes:

$$
\begin{array}{lll}
\text{board 1} & b + c + m > 0 & \text{fire!} \\
\text{board 2} & b + l + r > 0 & \text{fire!} \\
\text{board 3} & b + l + c < 0 & \text{stay quiet} \\
\text{board 4} & b + r + m < 0 & \text{stay quiet}
\end{array}
$$

Can we pick numbers that make all four come true? Try it yourself: turn the knobs and try to get all four boards right.

<!-- interactive: readers turn four knobs, one per weight, and try to get all four boards right -->
![Four knobs, four boards: three are right, and the fourth always ends up wrong](visuals/media/knob-deck.png)

You'll get stuck at 3 out of 4. Training can't do it either: the best it finds is every board sitting on the fence, near 0.

And no, it's not that we're bad at picking numbers. Let's say your friend says: "Alice + Bob together weigh more than 100 kg, and Carol + Dan together weigh more than 100 kg." Then they say: "Alice + Carol weigh less than 100 kg, and Bob + Dan weigh less than 100 kg." You don't need a scale to know they're lying: the same four people would total over 200 kg one way and under 200 kg the other. Adding up the pairs is how you catch the lie.

Our four wishes are exactly that lie. c, m, l and r are Alice, Bob, Carol and Dan: boards 1 + 2 and boards 3 + 4 are the same four numbers, just paired differently. So if boards 1 and 2 fire, board 3 or 4 fires too. 

Want to see the output yourself? `uv run train_single_layer.py`

### Can we do better?

What we need is something that notices "these two, *together*". Our neurons only look at the board. But what if a neuron could look at *other neurons*?

---

## Attempt #2 : Stack them

Here's the idea: put a layer of neurons in between. Say, 18 of them. Each one looks at the 27 switches, just like before. Then our 9 cell neurons look at *those 18* instead of the board. Why 18? It's an arbitrary choice for now, you can make it 10 or 27 as well. It just felt natural to choose a multiple of 9.

```
27 switches  ───▶  18 neurons  ───▶  9 cells
  (board)          (hidden)         (the move)
```

Now let's assume one of the middle neurons learns to light up for "two X's in the middle column". Then the top-middle neuron just has to listen to that one. But are we sure the middle layer learns something like that? We are fairly sure about it. Check [this paper](https://arxiv.org/abs/1311.2901) for more details on how layering helps a neural net understand deeper patterns in data.
And we call it the **hidden** layer, because somebody didn't realise that we can name them 'middle' or intermediate layers as well :P. 

<!-- interactive: readers set a board and watch it flow through 27 switches, 18 hidden neurons and 9 cells, and click a hidden neuron to see its wires -->
![The 27-18-9 network: 27 switches, 18 hidden neurons, 9 cells. Green wires push up, red wires push down](visuals/media/network.png)

> **Fun fact**
>
> Your brain does something similar. In 1959, [Hubel and Wiesel](https://www.nobelprize.org/prizes/medicine/1981/summary/) found that cells in the visual cortex come in layers: some fire for simple edges, and the ones after them combine edges into shapes. They later won the Nobel Prize for it (1981).

Back to the blog...

Everything else stays the same: the 27 switches, the target, picking the brightest cell, the grading. Only the wiring changes. It's 27 × 18 + 18 weights and biases into the hidden layer, and 18 × 9 + 9 out of it, which means we have built a **675** parameter model, congratulations :yay:.

In maths, it's the same **y = σ(Wx + b)** from before, just done twice:

$$
h = \sigma(W_1 x + b_1) \qquad y = \sigma(W_2 h + b_2)
$$

*W₁* is 18 × 27: one row per hidden neuron, looking at the 27 switches. *W₂* is 9 × 18: one row per cell, looking at the 18 hidden neurons *h* instead of the board.  

Now let's train it, with the same loop from the recap. Step 3: *compare the output with the output that is known to be correct*.

For the 9 output neurons, easy. We know the right move. But the 18 hidden neurons in the middle? Nobody ever told us what *they* should output. There's no right answer for them to compare with.

So when the network makes a wrong move, which of the **675** weights do we nudge? And by how much? :thinking:

If that question feels hard, you're in good company. 👇

---

## 🐇 Rabbit hole: the seventeen-year question

*Feel free to skip this. Nothing later depends on it. But I couldn't stop reading about it.*

Stacking neurons wasn't a new idea, even in the 1960s. Everyone knew layers of neurons would be more powerful than a single neuron. The problem was exactly our question: once you have layers, which weights do you nudge? Who gets the blame for a wrong answer?

In 1961, [Marvin Minsky](https://en.wikipedia.org/wiki/Marvin_Minsky), one of the founding fathers of AI (at MIT), gave this problem a name: the *credit assignment problem*. In 1969, he and a colleague wrote a book called *Perceptrons*, showing that a single layer of neurons can't learn even some very simple patterns. Exactly what we just saw with our nine neurons! You need layers, and nobody knew how to train layers. These observations eventually dried up funding. People call what came next the first **AI winter**. ❄️

Then, in 1974, a PhD student at Harvard named [Paul Werbos](https://en.wikipedia.org/wiki/Paul_Werbos) worked it out. He went to MIT to show Minsky himself. In his words ("MLPs" = stacked layers of neurons, like ours):

> "I proposed that we do a joint paper showing that MLPs can in fact overcome the earlier problems … But Minsky was not interested. In fact, no one at MIT or Harvard or any place I could find was interested at the time." [link](https://www.werbos.com/AD2004.pdf)

So the answer sat in a PhD thesis for twelve years. :/ It took until **1986**, when three researchers (David Rumelhart, Geoffrey Hinton and Ronald Williams) wrote it up clearly, for the world to finally listen. Neural nets were back. (Hinton went on to win a Nobel Prize in 2024 for this line of work.)

Seventeen years. We'll do it in an afternoon, in about 40 lines of numpy. Not because we're smarter, but because they already did the hard part. :P

*Want to go further down? Andrey Kurenkov's [A Brief History of Neural Nets and Deep Learning](https://www.skynettoday.com/overviews/neural-net-history) is a good read.*

---

First, the answer to our question has a name: **backpropagation**. The rough idea: start at the output, where we *do* know the miss, and pass the blame backwards. Each hidden neuron gets a share, depending on how much it pushed towards the wrong answer.

Honestly, I'm not fully comfortable with the details yet. The good news is that we don't need them to build. In our code it's one line: `network.backprop` works out "which way, and how much" for every weight, and `network.nudge` is the same nudge as before. If you want to go deeper right now, [3Blue1Brown's videos](https://www.3blue1brown.com/topics/neural-networks) (chapters 3 and 4), and [Karpathy's micrograd video](https://www.youtube.com/watch?v=VMj-3S1tku0) are great. I'll come back to it in a later post.

## Did it work?

`uv run train.py`:

```
          train    test
before    54.6%   56.0%
epoch 1   66.5%   67.9%
epoch 10  87.6%   84.2%
epoch 25  93.4%   89.6%
epoch 50  92.9%   90.6%
```

**90.6%** on positions it has never seen. Nine neurons: about 68%. Random: 58%. :yay:

Look at epoch 1: 67.9%. That's right about where our nine neurons got stuck *forever*. This time it keeps climbing.

And the board it used to miss?

$$
\begin{array}{c|c|c}
O & \phantom{X} & \phantom{X} \\ \hline
\phantom{X} & X & \phantom{X} \\ \hline
\phantom{X} & X & \phantom{X}
\end{array}
\qquad \text{top-middle: 0.41 (it was 0.10)}
$$

It blocks. 💪

It's not perfect, though. It still gets about 1 in 10 positions wrong.

---

## Play it

Your turn:

```
uv run play.py
```

The weights are already saved in the repo, so there's no training needed. Pick X or O, and the network shows its 9 numbers after every move, so you can watch it think.

<!-- interactive: readers play the final 27-18-9 net, with its 9 scores after every move -->
![A full game against the final net](visuals/media/final-game.png)

If you beat it, tell me how. :P

---

## The scoreboard

| Player | Parameters | Right on unseen positions |
| --- | --- | --- |
| Random empty cell | 0 | 58.3% |
| Nine neurons, one layer | 252 | 65–68%, stuck from epoch 1 |
| 18 hidden + 9 neurons | 675 | **90.6%** (89–91% from other random starts) |

<!-- interactive: readers hover both training runs epoch by epoch, against the random baseline -->
![Accuracy on unseen positions, every epoch: nine neurons stay under 71%, the net with a hidden layer climbs to about 90%, random is 58.3%](visuals/media/training-curves.png)

Both start in the same place. One flatlines at epoch 1. The other keeps climbing for about 25 epochs, then levels off around 90%.

---

## What we learned today

- **How you show the board matters.** Mine / theirs / empty lets one lesson cover both X and O.
- **A baseline gives a score meaning.** 68% sounds fine until you see that picking at random gets 58%.
- **Check the training score too.** If the net can't get the boards it has *already seen* right, more training won't save it. It needs a different shape.
- **One layer can add up clues, but it can't say "together".** It's the same wall as Part 02, where one straight cut couldn't split odd from even.
- **A hidden layer makes its own clues.** We only told it the right move, never what to look for in between. 68% → 90%. :yay:
- **Backpropagation passes the blame backwards.** That's how the middle neurons learn when nobody knows their right answer. It took the world seventeen years. :P

---

## What's next

Tic-tac-toe was a nice toy, because we had a perfect player to tell us the right answer every time. Language doesn't have one.

Next, we go back to language: the same stacked network, but predicting the next character instead of the next move. That's the road to Karpathy's makemore.

---

*Code for this post:* [github.com/m-chouhan/experiments-with-ai](https://github.com/m-chouhan/experiments-with-ai/tree/main/experiments/004-teaching-a-neural-net-tic-tac-toe)
