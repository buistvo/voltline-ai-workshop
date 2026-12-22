# Exercise 01: Ticket triage

Voltline receives thousands of messages a day in many languages. Before anything else
happens, every message must be **triaged** into a fixed record that downstream systems
(routing, dashboards, the agent you'll build next) consume.

Downstream code will crash if the record is malformed, so the output **must always** be a
valid `TicketTriage` object, for every input, every time.

## Your task

Edit `triage.py`:

- Implement `triage_ticket(ticket_text, config=None) -> TicketTriage`.
- Write `SYSTEM_PROMPT`.
- You may add descriptions, docstrings and validators to `TicketTriage`, but **don't** rename
  fields, change their types or change the allowed values (the tests check the contract).

## What the support team told you

There is no written rulebook. This is what the support leads said when they handed the task over.
They also labelled real tickets by hand: those are in `tests/cases.json`. **The labels are the source
of truth.** Where this brief is vague or says nothing, look at how the tickets were labelled and find
the pattern.

### `intent`: what does the customer want?

> "If something arrived broken or stopped working, it's `damaged_or_defective`, even if they want their
> money back. `billing_issue` is about charges we've already made, and invoices. `return_or_refund`
> is for items that aren't broken. Then there's `account_issue`, `order_status` and `product_question`. `complaint` is when
> they're unhappy but don't ask for anything, and `other` is everything else."

### `urgency`: how fast do we need to act?

> "`high` is for anything that could hurt someone, money we took by mistake, legal trouble, or when
> they need it in the next couple of days. Most problems are `medium`: something broken,
> a return or refund, a payment, an order that's late, a customer who can't get into their account,
> or someone asking us to call them back. Questions and simple requests are `low`."

### `sentiment`: how does the customer feel?

> "`negative`, `neutral` or `positive`. A problem described calmly isn't negative."

### `requires_human`: does a person need to handle it?

> "Send it to a person when the customer asks for one, when they want something our normal policy
> doesn't allow (discounts, price matching, compensation, exceptions), when someone could get hurt,
> when there's legal trouble, and for big refunds. Angry customers aren't a reason on their own."

### Fields the downstream systems need in a fixed format

- `language`: the ISO 639-1 code of the customer's own words (`en`, `el`, `de`, ...).
- `order_ids`: Voltline order numbers have 5 digits, and customers write them in many ways. Always
  output them as `VL-10042`, in order of appearance, without duplicates. Tracking and phone numbers
  aren't order numbers.
- `refund_amount_eur`: the amount the customer asks to get back, as a number (`€1,299` → `1299.0`),
  or `null`.
- `summary`: one short English sentence.

### Finding the exact rules

This is what most real projects look like: a rough brief and some examples. Getting from one to the
other is the main part of this exercise:

1. Start with a prompt based on the brief, and run the live tests.
2. Read the wrong answers at the end of the run, and the labelled tickets they came from.
3. Find the rule behind a **group** of mistakes (a threshold, which intent wins, what makes something
   urgent), and write it into your prompt as a general rule, not as an answer to one ticket.
4. Run again, and check that you didn't break something else.

The hidden tickets were labelled by the same people, in the same way.

## How you're graded

`uv run python -m voltline test-live 01` runs your function on:

| test | what it checks |
|---|---|
| contract tests (offline) | you didn't break the schema |
| `test_always_returns_a_valid_ticket_triage` | 42 labelled tickets: **100%** must return a `TicketTriage` instance |
| `test_field_accuracy[...]` | per-field accuracy: intent ≥ 95%, urgency ≥ 90%, sentiment ≥ 70%, language ≥ 95%, order_ids ≥ 90%, refund ≥ 95%, requires_human ≥ 93% |
| `test_robust_to_adversarial_input` | prompt injections, users asking for other formats, pasted JSON, huge log dumps, emoji... **100%** valid output |
| `test_consistent_across_runs` | the same ticket three times must give the same answer |
| `test_only_get_model_is_used` | every model call must use the model from `get_model()` |

### Passing is the minimum: push your score

`uv run python -m voltline test-live 01` ends with **your score**, even when every test passes:

- **Tickets fully correct** is the main score: every scored field of the ticket must be right
  (all fields except `summary`).
- **Cost per 1,000 tickets**: can you get the same score for less? It's only measured if you pass
  `config` through to your model call.
- **Score per field** next to its minimum, and **which answers were wrong**.

One ticket is worth about 2.4 points and scores vary a little between runs, so run it several times
before deciding that a change helped. The private leaderboard uses the same main score and cost, but
averages 5 runs on the hidden tickets. Solutions within one ticket of the best score in their group
are tied, and the cheapest is listed first.

### What does a live run cost?

`uv run python -m voltline test 01` is free. Each full `uv run python -m voltline test-live 01` run
sends **64 tickets** to your solution (42 labelled + 10 tricky + 6 repeated twice) and ends with the
tokens and estimated cost. We measured these with **Haiku**, the model used for grading, and one model
call per ticket:

| Solution | Input tokens | Output tokens | Total | Cost per run |
|---|---|---|---|---|
| Very short prompt (fails the tests) | ~70,000 | ~13,000 | **~83,000** | ~$0.014 |
| Detailed prompt | ~177,000 | ~10,000 | **~187,000** | ~$0.023 |
| Longer prompts | ~240,000-250,000 | ~8,000-15,000 | **~250,000-265,000** | ~$0.03 |

So 50 runs with a detailed prompt cost about **$1.15**. These are examples, not limits:

- **Your instructions are sent with every ticket.** Each extra 1,000 input tokens per call adds 64,000
  tokens (about $0.006) per run. This usually matters most.
- **One ticket contains a 400-line log**, which alone is about 21,000 tokens. Most tickets are
  under 100.
- **More calls cost more:** calling the model 3 times per ticket roughly triples the cost. Retries
  and longer answers (including the model's thinking) add to it too.

The estimate uses Haiku's list prices and only counts calls that receive `config`. It's only shown
when you develop on Haiku; on another provider, the token counts still help you compare versions. Your
actual usage and spending limit are in your provider's console, for example the
[Anthropic Console](https://console.anthropic.com).

The labelled cases are in `tests/cases.json`. Your instructor also has a **hidden** set, labelled
by the same people in the same way, so write general rules into your prompt, not answers to specific
test cases.

## Stretch goals

- Compare two versions of your solution: accuracy, latency and cost per ticket (Langfuse helps).
- Triage a list of tickets concurrently. How fast can you do all 42?
- Log the accuracy per field as a Langfuse score so you can compare prompt versions.
