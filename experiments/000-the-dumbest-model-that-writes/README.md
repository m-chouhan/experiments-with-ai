# 000 · The dumbest model that writes

The code for *Let's Build GPT From Scratch, Part 01*: [blog.md](blog.md), published at
[mchouhan.co.in](https://mchouhan.co.in/blogs/lets-build-gpt-from-scratch-01/).

Can a model write by only counting which character follows which? A 65×65 table, filled in one pass
over Shakespeare. It's 000 because it came before the rest: it used to live in its own repo,
[lets-build-gpt](https://github.com/m-chouhan/lets-build-gpt).

| Model | Validation loss |
| --- | --- |
| random guess | 4.17 |
| `BigramCounts`: a 65×65 table of pair counts | 2.46 |

## Run it

You need [uv](https://docs.astral.sh/uv/).

```bash
uv run python mini_gpt/train.py --model BigramCounts
```

Every knob in `mini_gpt/config.py` is also a flag, e.g. `--seed 42`.

## Files

```
blog.md      the post
mini_gpt/    the code: load data, tokenizer, split, train, evaluate, generate
datasets/    the training text
images/      the post's figures
figures/     make_charts.py (the PNGs in images/) and export_data.py (the JSON in data/)
data/        numbers for the interactive version of the post
```

**Next:** [003](../003-how-does-a-model-learn/) asks what "learning" means, with one neuron.
