# Grounded or not

A tiny, dependency-free Python CLI that compares each sentence in an answer with the sentences in a reference document. It reports `SUPPORTED`, `NEEDS_REVIEW`, `UNSUPPORTED`, or `CONTRADICTS`, plus the best matching reference sentence and the fraction of claim words it covers.

## Run it

Requires Python 3.10 or newer. From this directory:

```powershell
python checker.py policy.txt "Customers may return unused items within 30 days of delivery."
```

Run the hand-written examples with `python examples.py`, and run the tests with `python -m unittest -v`.

## How it decides

The checker splits text at sentence punctuation and semicolons, removes a small list of common words, then measures what fraction of the claim's remaining words appear in each reference sentence. The highest coverage is used: 75% or more is supported, 35–74% needs review, and below 35% is unsupported. When at least half the claim's words match but the claim and best matching sentence differ on a simple negation check, it reports a contradiction.

This is a transparent lexical heuristic, not a language model or proof of entailment. It can miss paraphrases (`purchase` vs. `buy`), be fooled by shared vocabulary used in a different sense, and mishandle complex negation or multi-sentence claims. `NEEDS_REVIEW` is where the heuristic cannot make a useful call with confidence.

## Examples

`examples.py` includes a supported claim, an unsupported claim, and a partial-overlap claim that needs review. Tests cover those cases and a direct negation conflict.

## One thing I'd change

I would add a stronger claim splitter and word normalization (such as stemming), then evaluate thresholds against a small labeled set of policy and answer pairs. That would improve paraphrase handling without hiding the checker’s reasoning.
