# FINDINGS — Fifo · Caden Roell

> The number is the start of the argument, not the end of it. This file is
> where you say what the number means and what it does not cover.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released (practice) | 8| 8|100% |
| hidden (reported at grading) |?|?| ?|

**Command run:**

```bash
cd code
just mutate fifo_cov
```

## Survivors

One row per mutant your suite did not find. `Reachable?` is the important
column: a survivor you never reached is a *stimulus* problem, a survivor you
reached but did not notice is a *checking* problem, and they have different
fixes.

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
|   None     |        Nothing         | no                  | no                 | It didnt |

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
|    Nothing I changed improved the found/total because I initally got 8/8    |       8       |       8      | None |

## Residual risk

What this suite still cannot catch, stated plainly. Name a fault class, not a
mutant id — the pool is a sample, not the population.

1. Cannot catch any bugs located outside of the default parameters. 
2. Cannot catch any bugs that could occur when an operation happens during reset at a boundary

**If I had another day:** If I had another day, I would create a new cross between reset_x_occ_x_effective. This is what I would focus because that is most likely to be where any future bugs reside.
