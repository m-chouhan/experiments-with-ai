# 004 · Learnings: from one neuron to a hidden layer

The places I paused while going from the even/odd neuron to a tic-tac-toe network, and what
got me unstuck. A new learner will probably stop at the same places, so the blog should answer
each one at the moment the reader would ask it.

★ = best quality, keep for the final blog.

---

## Pause 1. Karpathy's GPT video lost me at the bigram and (B, T, C)

**Where:** *Let's build GPT*, the bigram section. I understood bigrams (Part 01 counted one), but
not the shapes, or how he goes from 1 past character to k.

**Why I got stuck:** the video assumes his *makemore* series, which I hadn't watched.

**What cleared it:**
- `nn.Embedding(65, 65)` **is** Part 01's 65×65 table. Looking up a row is the same as one-hot
  switches × a weight matrix, which is what our neuron does.
- **B** = how many chunks of text are processed at once. That's only for speed, and it's the same
  thing as Nielsen's mini-batch.
- **T** = chunk length. A chunk of T characters is T bigram examples. The bigram model *ignores*
  T. It only matters later.
- **C** = 65 scores per position, one per possible next character.
- "1 past char → k past chars" isn't in the GPT video. It's makemore Part 2. The GPT video jumps
  straight from 1 char to "all earlier chars in the chunk" (averaging, then attention).

**Links:**
- [Karpathy, makemore Part 1: bigrams](https://www.youtube.com/watch?v=PaCmpygFfXo). The second half
  trains the table with one-hot × W instead of counting.
- [Karpathy, makemore Part 2: MLP](https://www.youtube.com/watch?v=TCH_1BHY58I). The k-past-chars step.
- [Bengio et al. 2003, *A Neural Probabilistic Language Model*](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf). The paper behind Part 2. Figure 1 is enough.

**Decision:** park the language model and build something smaller first.

---

## Pause 2. Nielsen chapter 1 went over my head after gradient descent

**Where:** [Nielsen ch. 1](http://neuralnetworksanddeeplearning.com/chap1.html), from "Learning with gradient descent" onwards.

**Why I got stuck:** I had already *written* gradient descent (the even/odd nudge), but the maths
notation hid that. And the real jump, training a hidden layer, is postponed to chapter 2.

**What cleared it:** mapping each idea to the code I already had.
- cost C = "how wrong, over all examples", as one number
- gradient ∇C = one slope per weight. Our `miss × switch` *is* that slope.
- `w → w − η ∂C/∂w` = our nudge, with η = learning rate
- mini-batch SGD = average the nudges of ~10 examples, then step
- the Cauchy-Schwarz proof only shows that "against the slope" is the steepest way down. You can skim it.
- `backprop()` in his `network.py` = treat it as a black box for now (chapter 2)

---

## Pause 3. What to build next: tic-tac-toe or a language model?

**Tic-tac-toe.** It adds *one* new idea (the hidden layer) while a language model adds two (a
hidden layer plus embeddings). It also has perfect labels from minimax (from 002), a tiny input,
and a clear reason a hidden layer is *needed*.

**Why one neuron can't do it:** "should I block at cell 2?" depends on two opponent pieces being
*on the same line*. Boards A (cells 0+1) and B (5+8) need a yes, and C (0+5) and D (1+8) need a no.
But A+B and C+D switch on the same four cells, so a weighted sum gives them the same total. No
weights work. It's the same wall as divisible-by-3.

---

## Pause 4. "The output could be X or O. How does a neuron decide?"

**It doesn't.** The network only answers "*where* should the player to move play?". The rules
already know whose turn it is (X if the counts are equal).

Same as Nielsen's digits: there's no neuron that outputs "7". There are 10 output neurons, and
neuron 7 lights up brightest. Ours: 9 output neurons, one per cell, and the move is the brightest
*empty* cell.

This is also why the input is **mine / theirs / empty** rather than X / O / empty. Seen from the
mover's side, "block their row" is one lesson instead of two.

---

## Pause 5. What exactly is the training data? Is the target a number or a grid?

**The target is 9 numbers**, like Nielsen's one-hot digit labels:

```
X X .
. O .     O to move, must block:   inputs = 27 switches,  target = [0, 0, 1, 0, 0, 0, 0, 0, 0]
. . .
```

When several moves are equally good, split the 1 between them (two best moves → 0.5 each).
2,114 of the 4,520 positions have more than one best move. On the empty board all nine are best,
because perfect play always draws.

---

## Pause 6. "We compare the 27 grid with what we expected?"

**No. The loss compares 9 against 9.** The 27 switches are the *question* and are never graded.
The loss compares the 9 outputs with the 9 targets:

```
C = ½ Σ (a2_k − y_k)²      over the 9 cells, averaged over the examples
```

Then backprop (still a black box) gives a slope for every weight, and we nudge.

---

## Pause 7. The weights: "an array of 27?"

**One array of 27 per hidden neuron.** Stack them as rows and you get a matrix:

```
W1  H × 27     row j = hidden neuron j's 27 weights
W2  9 × H      row k = cell k's neuron, one weight per hidden neuron
```

So one matrix multiply runs a whole layer. With H = 18 that's 27×18 + 18 + 18×9 + 9 = **675**
numbers to learn (even/odd had 41).

---

## ★ The highlight: a hidden layer is σ wrapped in σ

```
even/odd:      a  = σ(w · x + b)
tic-tac-toe:   a2 = σ(W2 σ(W1 x + b1) + b2)
```

The same thing, with one σ(...) wrapped in another.

**The trap I fell into:** I first wrote it as σ(W(W·x + b) + B), without the inner σ. Without it,
W2(W1x + b1) + b2 multiplies out to *one* matrix times x plus a bias. The two layers collapse into
one, and you hit the one-straight-cut wall again. **The σ in the middle is what earns the second
layer its place.**

**Where the visuals are great:**
- ★ [3Blue1Brown, *But what is a neural network?* (Deep learning ch. 1), from 14:44](https://www.youtube.com/watch?v=aircAruvnKk&t=884s).
  Watch the entire section from there. It first writes one neuron as
  σ(w₀,₀a₀ + w₀,₁a₁ + … + w₀,ₙaₙ + b₀), then stacks every neuron's weights into the rows of
  a matrix: σ(W a⁽⁰⁾ + b). Then it shows that this is the whole of `feedforward()` in code:
  `a = sigmoid(np.dot(w, a) + b)` in a loop over layers. That's the clearest picture of
  "each row of W is one neuron" anywhere.

  ![One neuron's weighted sum, then every neuron's weights stacked into the rows of W](raw-notes/3b1b-ch1-one-neuron-to-matrix.png)
  ![a⁽¹⁾ = σ(W a⁽⁰⁾ + b), and the same line as feedforward() in code](raw-notes/3b1b-ch1-matrix-to-feedforward-code.png)

  *Frames from 3Blue1Brown, kept here as personal notes for quick reference. Link to the
  video in the blog rather than reusing the images.*
- ★ [3Blue1Brown, *Neural networks* series](https://www.3blue1brown.com/topics/neural-networks). Chapters 1–2 (structure, then gradient descent).
- ★ [Nielsen ch. 1, *The architecture of neural networks*](http://neuralnetworksanddeeplearning.com/chap1.html). Equation 22, a′ = σ(wa + b), and his `network.py`.
- [Nielsen ch. 2, *A fast matrix-based approach*](http://neuralnetworksanddeeplearning.com/chap2.html). The first section only: the w_jk indexing made precise.
- ★ [Nielsen ch. 4, *A visual proof that neural nets can compute any function*](http://neuralnetworksanddeeplearning.com/chap4.html). It's interactive, and explains *why* stacking σ(W… + b) is so powerful.
- [Goodfellow, Bengio, Courville, *Deep Learning*, ch. 6](https://www.deeplearningbook.org/contents/mlp.html). A network as a chain of functions f(x) = f⁽²⁾(f⁽¹⁾(x)). Section 6.1 solves XOR by hand, the textbook twin of our "can't see a line" wall.

---

## First result

`uv run train.py`: 27 → 18 → 9, Nielsen's chapter 1 setup (sigmoid outputs, squared-error
loss, η = 3.0, mini-batches of 10), 50 epochs, about 3 seconds with numpy.

- a random empty cell is a best move **58.3%** of the time
- after training, its move is a best move **about 90%** of the time (90.6% on this run), on 904
  positions it never learned from

---

## Pause 8. "I only renamed things. Why did the accuracy drop from 90.5% to 88.8%?"

**Where:** a pure readability refactor. Building W1, b1, W2, b2 in one loop instead of all the
W's first and then all the b's. Same maths, but the random numbers came out in a different order,
so the network started from a different place.

**What cleared it:** training the same network from 5 random starts (same data, same knobs):

| start | epoch 30 | epoch 60 | epoch 100 |
|---|---|---|---|
| seed 0 | 88.9% | 90.3% | 88.8% |
| seed 1 | 89.2% | 91.0% | 92.3% |
| seed 2 | 91.8% | 92.4% | 92.6% |
| seed 3 | 87.5% | 91.6% | 90.9% |
| seed 4 | 88.8% | 89.7% | 88.8% |
| **average** | **89.2%** | **91.0%** | **90.7%** |

- **The start alone moves the score by ~4 points.** 90.5% and 88.8% were both normal draws. On
  904 test positions, 1.7 points is just 15 positions.
- **Why:** the loss is a landscape with many valleys, and gradient descent only walks downhill
  from wherever it starts. Different starts grow different hidden detectors.
- **More epochs helped, then stopped helping.** 30 → 60 lifted every start. 60 → 100 didn't, and
  seed 0 went *down*, while train accuracy kept climbing to 95–96%. That's **overfitting**: it
  starts memorising the training positions instead of learning the game. The held-back test set
  is what catches it.
- So: EPOCHS 30 → 50, and report "about 90%", not one run's decimal.

**Read next, when ready:** [Nielsen ch. 3](http://neuralnetworksanddeeplearning.com/chap3.html):
cross-entropy, better starting weights, and overfitting. The fixes for exactly this.

Open questions to try next:
- How few hidden neurons does it need?
- What do the hidden neurons' weights look like on the board?
- Can it play a full game without losing?
