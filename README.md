# ⚡ Voltline: Agentic AI Engineering Workshop

You've just joined the AI team at **Voltline**, an electronics retailer with shops in Cyprus,
Greece and the UK. Support is drowning in tickets. Your job: build the AI assistant that
triages tickets, looks up orders, opens tickets, issues refunds and does it **safely**.

**New here? Follow [Getting started](#getting-started) from step 1 to step 5, in order.**

## Getting started

### What you need

| | What | Notes |
|---|---|---|
| 💻 | **Windows, macOS or Linux** | On Windows, run the commands in **PowerShell**. |
| 🧰 | **git** and **[uv](https://docs.astral.sh/uv/getting-started/installation/)** | Installed in step 1. |
| 🐍 | **Python 3.12 or newer** | If you don't have it, uv normally downloads it for you in step 3. |
| 🐙 | **A [GitHub](https://github.com/signup) account** | For your own copy of the project and your submissions. |
| 🔑 | **An API key for a model provider** | Anthropic, Google Gemini, OpenAI or any OpenAI-compatible service, or a free local model with [Ollama](https://ollama.com). See [Choose your model](#choose-your-model). With Claude Haiku, one full live test run of exercise 01 usually costs about $0.01-$0.03. Set a spending limit. |
| 🔍 | **A [Langfuse](https://cloud.langfuse.com) account and project** | To see what your AI is doing. You can use Langfuse Cloud or [run it yourself with Docker](https://langfuse.com/self-hosting/deployment/docker-compose). |

### Step 1: install the tools

Using a company computer? Check that you're allowed to use these tools, accounts and API keys on it,
and follow your company's installation instructions instead.

**Windows (PowerShell):**

```powershell
winget install --id Git.Git -e
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS:**

```bash
xcode-select --install                             # git (skip this if you have it)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Linux (Ubuntu):**

```bash
sudo apt update && sudo apt install -y git curl
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Close and reopen your terminal**, then check that each command shows a version number:

```bash
git --version
uv --version
```

You can also use WSL on Windows if you prefer it, but you don't need it.

If this is your first time using Git here, tell it who you are. **Your name and email are saved in every
commit**, and everyone can see them if your repo is public. To keep your email private, use the no-reply
address from your [GitHub email settings](https://github.com/settings/emails):

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email"
```

### Step 2: create your own copy

You'll work in **your own copy** of this repo. Public or private is **your choice**: it makes no
difference to your score or reviews.

| | Private repo | Public fork |
|---|---|---|
| Who sees your work | only people you invite | everyone, as soon as you push |
| Good for | learning without an audience | your portfolio |
| Can you switch later? | yes, you can publish it when you like | no: a fork of a public repo can't be made private, and work you've pushed may stay accessible even if you delete it |

Not sure? **Start with a private repo.** If you go public, other trainees can see your work before the
deadline. Either way, **never commit API keys**. Git ignores `.env`, but not keys pasted into code.

Choose **one** option. You'll need to sign in to GitHub to push your work. If Git asks for a password,
use a [personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token),
because your GitHub password won't work. Treat the token like a password.

<details>
<summary><strong>Option A: private repo (recommended)</strong></summary>

1. **Create an empty repo on GitHub first. The commands below don't create it for you.** Open
   [github.com/new](https://github.com/new), name it `voltline-<your-name>` and choose **Private**.
   Don't add a README, .gitignore or license, then click **Create repository**.
2. **Download the workshop and connect it to your new repo.** Replace `<your-name>` and
   `<your-username>` (without the `< >`):

   ```bash
   cd ~
   git clone https://github.com/lok63/voltline-ai-workshop.git voltline-<your-name>
   cd voltline-<your-name>
   git remote rename origin upstream                 # the workshop repo: only for updates
   git remote set-url --push upstream DISABLED       # so you can't push there by mistake
   git remote add origin https://github.com/<your-username>/voltline-<your-name>.git
   ```
3. **Upload it to your repo.** You need `-u origin main` the first time; after that, plain `git push`
   goes to your repo:

   ```bash
   git push -u origin main
   ```

</details>

<details>
<summary><strong>Option B: public fork</strong></summary>

1. Click **Fork** at the top of the [workshop repo](https://github.com/lok63/voltline-ai-workshop) and
   keep the name `voltline-ai-workshop`.
2. Download your fork. Replace `<your-username>` (without the `< >`):

   ```bash
   cd ~
   git clone https://github.com/<your-username>/voltline-ai-workshop.git
   cd voltline-ai-workshop
   git remote add upstream https://github.com/lok63/voltline-ai-workshop.git   # only for updates
   git remote set-url --push upstream DISABLED       # so you can't push there by mistake
   ```

</details>

**Then, for both options:** in **your** repo on GitHub, go to **Settings → Collaborators** and add
**`lok63`**, even if your repo is public. That's how grading finds your work. On personal accounts, this
also lets your instructor push to your repo, but grading only downloads a copy. Share only **one** repo
whose name starts with `voltline-`.

<details>
<summary><strong>If <code>git push</code> fails</strong></summary>

| Error | What to do |
|---|---|
| `Repository not found` | Check that you created the repo (step 2, option A) or fork, and that `git remote get-url origin` shows its exact address. If both are right, Git may be signed in to a different GitHub account. To fix the address: `git remote set-url origin <correct-address>` |
| `'DISABLED' does not appear to be a git repository` | Git tried to push to the workshop repo, which is blocked on purpose. Run `git push -u origin main` to push to **your** repo and make it the default. |
| `Authentication failed` or `Permission denied` | Check that Git is signed in to the right GitHub account. If you're using a token, check that it hasn't expired and can write to your repo. |

</details>

### Step 3: install the project

Stay in your project folder and run:

```bash
uv run python -m voltline setup    # installs the packages and creates the database
cp .env.example .env               # creates your private settings file (Windows: copy .env.example .env)
```

Every command in this README starts with `uv run python -m voltline` and works the same on Windows, macOS
and Linux. On macOS and Linux you can use the `make` shortcuts instead if you have make, for example
`make test ex=01`.

### Step 4: add your keys

Open `.env` in your editor and fill in these values. Don't put quotes or spaces around them:

| Setting | Where to find it |
|---|---|
| Your model provider | See [Choose your model](#choose-your-model) below. With Anthropic, you only add `ANTHROPIC_API_KEY` from the [Anthropic Console](https://console.anthropic.com/settings/keys). |
| `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` | In your Langfuse project: **Settings → API Keys** |
| `LANGFUSE_BASE_URL` | Keep `https://cloud.langfuse.com` for the EU. For the US, use `https://us.cloud.langfuse.com`. If you run Langfuse yourself, use its address. |

`.env` starts with a dot, so your file manager may hide it. In VS Code, run `code .env` from this
folder. **Never commit or share `.env`.** Only you and the
people you invite to your Langfuse project can see your traces there.

<a id="choose-your-model"></a>
#### Choose your model

Use whichever provider you have access to. Set these in `.env`:

| Provider | Settings in `.env` |
|---|---|
| **Anthropic** (the default) | `ANTHROPIC_API_KEY`. Leave `VOLTLINE_PROVIDER` and `VOLTLINE_MODEL` empty to use Claude Haiku. |
| **Google Gemini** | `VOLTLINE_PROVIDER=google`, `VOLTLINE_MODEL` (a Gemini model name) and `GOOGLE_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey) |
| **OpenAI**, or an OpenAI-compatible service such as OpenRouter or Groq | `VOLTLINE_PROVIDER=openai`, `VOLTLINE_MODEL` and `OPENAI_API_KEY`. For a service other than OpenAI, also set `OPENAI_BASE_URL` to its API address. |
| **A local open-source model** with [Ollama](https://ollama.com) | `VOLTLINE_PROVIDER=ollama` and `VOLTLINE_MODEL`, for example a model you've downloaded with `ollama pull`. Free, but small models running on a laptop are slow and often struggle with tool calling from exercise 02. |

**Your submissions are always graded on Claude Haiku**, so everyone is compared on the same model and
you don't need an Anthropic key for grading. A prompt you tuned on another model can behave a little
differently on Haiku: that's normal, and it's worth thinking about why. Costs are only shown for
Haiku.

### Step 5: check that everything works

```bash
uv run python -m voltline check      # makes one tiny, paid call to your model and checks Langfuse
uv run python -m voltline test 01    # free, no API calls
```

`check` should end with **`All good!`** and show a ✔ next to Langfuse. `test 01` should end with
**`6 passed`**, even though you haven't written anything yet.

🎉 **You're ready!** Start with **[exercise 00](exercises/ex00_setup/README.md)**, then continue with
**[exercise 01](exercises/ex01_ticket_triage/README.md)**.

**Stuck?** Read the full error message, check the step you're on, then ask in the group chat. Include
your operating system, the command you ran and the error, but **remove any API keys or tokens first**.

## How each week works

| When | What happens |
|---|---|
| **Monday** | You get your results for last week's exercise privately in the morning. In the **review meeting**, we go through the solutions, and the next exercise is released. Get it with the [update command](#get-each-new-exercise). |
| **During the week** | Work on the exercise and help each other in the group chat. |
| **Sunday, 23:59 (Cyprus time)** | **Deadline:** [submit your best solution](#how-to-submit). |

**The first round is different.** Exercises 00 and 01 were released on **Tuesday 22 December**.
Because of Christmas you have two weeks: they're due on **Sunday 3 January at 23:59**, and the first
review is on **Monday 4 January**.

The exercises are being developed as the programme runs, so **the plan may change slightly**. The
group chat will have the exact dates, including any changes for the holidays. Please use it to help
each other during the week, but **don't post complete solutions before the Monday review**.

## The exercises

Every exercise adds a capability to the same assistant, the way you would build it on a real client
project. Each one comes with tests. **Passing them is the minimum: aim for the best solution you can.**

| # | Exercise | You'll learn |
|---|---|---|
| 00 | [Setup](exercises/ex00_setup/README.md) | env & secrets, model factory, your first Langfuse trace |
| 01 | [Ticket triage](exercises/ex01_ticket_triage/README.md) | prompt engineering, consistent and valid output, evaluating against a labelled set |
| 02 | Tool-calling agent *(coming Mon 4 Jan)* | LangChain tools, tool descriptions, LangGraph agent loop, memory |
| 03 | Tool hooks & approvals *(coming Mon 11 Jan)* | before/after tool hooks, PII redaction, human-in-the-loop with `interrupt` |
| 04+ | coming next | guardrails and agent architecture (node, tool, hook or prompt?), context management, RAG |

## Working on an exercise

Run these commands from your project folder, replacing `01` with the exercise number:

```bash
uv run python -m voltline test 01        # free offline tests: no API calls, run them as often as you like
uv run python -m voltline test-live 01   # all tests, including live ones against the real model (costs a
                                         # few cents); ex01 also shows your score, tokens and cost
uv run python -m voltline format         # auto-format your code with black
uv run python -m voltline app            # chat with your agent in the playground (from exercise 02)
```

- **Offline tests** check your code's logic with a scripted fake model and the database.
- **Live tests** check real model behaviour: did it call the right tool with the right
  arguments, what ended up in the database, how accurate is it over a labelled dataset.
  They never check exact wording, but LLMs are non-deterministic, so a flaky pass means your
  prompt isn't robust enough yet.
- **When a live test fails, open Langfuse.** Every test run is traced; filter by the tag `test`
  or by your exercise name. Reading traces is the core debugging skill of this workshop.

## Rules

- Tracing and debugging are done with **[Langfuse](https://langfuse.com)**. Pass `run_config(...)` from `voltline/observability.py` to every invoke call.
- **Always create models with `voltline.models.get_model()`**, and choose the model only in `.env`.
  Grading switches every solution to Claude Haiku through `get_model()`, so results are comparable: you
  improve your score through better engineering, not a bigger model. Don't add packages either:
  grading uses the workshop's packages.
- Only edit the files the exercise tells you to. Don't edit the tests.
- Keep function names and signatures as given; the tests import them.
- Never commit your `.env`.

## Get each new exercise

First commit your work (`git add exercises` and `git commit -m "my work"`). Then run:

```bash
git pull --no-rebase --no-edit upstream main
uv run python -m voltline setup    # installs any new packages and recreates the practice database
```

## How to submit

**Submit before Sunday at 23:59 (Cyprus time).** Run these commands from your project folder. For
other exercises, replace `01` with the exercise number everywhere:

```bash
git add exercises
git commit -m "ex01 solution"
git tag ex01-final
git push origin main ex01-final
```

If Git says `nothing to commit`, your work is already saved: continue with `git tag`. **Check your repo
on GitHub** to make sure your latest code and the `ex01-final` tag are there.

Your instructor grades exactly the tagged commit on **hidden** tests and sends you your results
privately.

### Re-submitting

You can re-submit as often as you like before the deadline: only the commit the tag points to at the
deadline is graded. If `git tag` says `tag 'ex01-final' already exists`, or you changed something
after submitting, commit your work and **move** the tag:

```bash
git add exercises
git commit -m "ex01 solution v2"
git tag -f ex01-final                   # moves the tag to your latest commit
git push origin main
git push --force origin ex01-final      # only replaces your tag, not your commits
```

To check it worked, these two commands should print the same commit hash:

```bash
git ls-remote --tags origin ex01-final
git rev-parse HEAD
```

## Using AI assistants (Copilot, Claude Code, ...)

Use them, the way you would on a real project, but as a **tutor**. This repo ships instructions
that put your assistant in tutor mode automatically:

| File | Read by |
|---|---|
| `.github/copilot-instructions.md` | GitHub Copilot (chat in VS Code / JetBrains) |
| `CLAUDE.md` | Claude Code |
| `AGENTS.md` | Copilot coding agent, Cursor, Codex and other agent tools |

In tutor mode the assistant explains concepts, helps you read failing tests and Langfuse traces,
gives hints and reviews your code, but **aims not to write the solutions for you**.

### Can you cheat? Yes

These files are instructions, not a lock. If you delete or override them, Copilot, Cursor or Claude
Code can probably write a whole solution for you. Nobody will stop you, and it's your choice.

But the point of these exercises is **to help you learn something new**. Trying an idea, seeing it fail
and working out why is where most of the learning happens, and a finished solution skips that part. If
you do use generated code, make it yours: read it, question it, break it and improve it. In the review
sessions, we'll talk through your choices and change your solution together.

## Why there are hidden tests

You can see the public tests and use them as often as you like. Your submission is also scored on
**hidden tests**: new cases that follow the same rules.

This isn't to catch you out or be strict. **It's how real AI systems work.** In production, customers
will send messages you never saw during development: new wording, languages, mistakes and
combinations of problems. The hidden tests stand in for those messages. A solution that only works on
the examples you know isn't ready for them.

So reaching 100% on the public tests isn't the finish line. As an AI engineer, your job is to **keep
improving the system as you learn from new cases**:

1. **Measure** it, and look at what it gets wrong.
2. **Find the pattern** behind the mistakes, instead of fixing one example at a time.
3. **Improve** the solution, and write your own new examples to test the idea.
4. **Check everything again**, because fixing one problem can cause another.
5. **Repeat** when new cases appear.

A lower hidden score isn't a failure. It shows you what to look into next, and we'll discuss the kinds
of mistakes in the review session. The hidden examples themselves stay private, so they remain a fair
check.

## Repo map

```
voltline/            shared code you use (don't edit): config, model factory, Langfuse, DB, test utils
exercises/exNN_*/    your work: README + files with TODOs + tests/
data/voltline.db     the Voltline database (recreate it with `uv run python -m voltline seed`)
scripts/seed_db.py   the database schema and seed data: read it to know what's in the DB
app/                 the Streamlit playground
```

## The database

| table | what's in it |
|---|---|
| `customers` | `id` (C-1001), name, email, phone, tier, country, internal_notes |
| `products` | `sku` (LAP-001), name, category, price_eur, stock, warranty_months |
| `orders` | `id` (VL-10042), customer_id, status (processing/shipped/delivered/cancelled/returned), dates, total_eur, tracking_number |
| `order_items` | order_id, sku, quantity, unit_price_eur |
| `tickets` | support tickets created by the agent |
| `refunds` | refunds issued by the agent |

Explore it: `sqlite3 data/voltline.db` or `uv run python -c "from voltline.db import get_connection; ..."`.

## License

[MIT](LICENSE) © 2026 Leonidas Constantinou
