# Let's Build GPT From Scratch (Part 03): I Made a Neural Net Play Tic-Tac-Toe. Here's What I Learned.

<!-- TODO italic intro, like Part 02: hello again, last time one neuron learned odd/even, this time
     I wanted to build something you can actually play, because building a playable thing taught me
     more than any abstract explanation. -->

---

```
X X .
. O .     You're O. Where do you play?
. . .
```

You answered before you finished reading this sentence, right? :P Now the real question: **how** do you know? You just see two in a row, and you already know the answer.

So how do we let a machine learn that? How do we teach it patterns like these?

In [the last post](https://mchouhan.co.in/blogs/lets-build-gpt-from-scratch-02/), we taught a single neuron to tell even numbers from odd ones. Today we go a bit further: we want to teach a machine a more complex set of patterns. How do we do that? That's what we'll figure out today.

<!-- TODO check the Part 02 URL before publishing -->

---

## Beat 2 (draft): try what we already know, and hit the wall

We already know how to train a neuron. So let's give each cell its own neuron, train it on every position, and see.

It gets **~70%** right. Sounds fine, until you learn that picking a *random* empty cell gets **58%**. :/

And it misses moves like this one, which you saw instantly:

```
O . .
. X .     O to move. X has the middle column. Block at the top!
. X .
```

So what's missing? Drum rolls please… 🥁

<!-- Numbers are from a scratch run (no hidden layer: 70.1% test; random: 58.3%). The single-layer
     network plays the bottom-right corner here and gives top-middle only 0.12. TODO: compare.py so
     these come from committed code.
     Save the "why it fails" (it can't say "these two, together") for Beat 3, as what the hidden
     layer fixes. -->

## Beat 3 (draft): drum rolls please… 🥁

<!-- Neurons that feed other neurons. Brain correlation: Hubel & Wiesel (1959), visual cortex
     cells in layers, edges -> shapes. Reveal: 18 hidden neurons -> about 90%.
     Figure: network diagram from the artifact. -->

## Beat 4 (draft): which neuron do we blame?

<!-- 675 numbers might be responsible for a wrong move. In Part 02 there was one neuron, so the
     blame was obvious. Leave the reader holding the question. -->

## 📌 Reserved: the history section

<!-- "Scientists got stuck on exactly this for ~30 years."
     Credit assignment problem (Minsky 1961), perceptron hype (Rosenblatt 1958), Perceptrons and
     the AI winter (1969), the answer in rocket science (Kelley/Bryson 1960-61), Linnainmaa 1970,
     Werbos 1974, Rumelhart-Hinton-Williams 1986. The trick was partly making the neuron soft
     (σ instead of on/off). How backprop works exactly: a post for another day. -->

## The middle: how we actually built it

<!-- 27 switches, the oracle, 27-18-9, picking a move, 90.6%, play it. Design later. -->
