# Findings

Sourced findings on multi-model review, critique, and adversarial testing across code and system designs alongside research reasoning and prose, drawing primarily on work published between 2023 and 2026.

Each finding cites its source in [SOURCES.md](SOURCES.md) and includes both a source-type label (`peer-reviewed result`, `preprint`, `vendor claim`, or `anecdote`) and an evidence-strength rating matching the repository rubric:

- **Strong**: controlled evaluation, benchmark with ablations, or replicated study.
- **Moderate**: single-study result, structured practitioner evaluation, or detailed engineering write-up with data.
- **Anecdotal**: blog post, repository note, or experience report without controlled comparison.

Most primary papers were verified directly from arXiv metadata, ACL Anthology records, or repository READMEs; OpenReview blocked automated HTTP retrieval with a browser check on one paper (*LLM Reviewers Err Together*), whose summary and figures come from search indexing and are marked accordingly. Statements labeled `Inference:` synthesize across sources rather than reporting a single paper's measured claim.

---

## 1. Review patterns in use

Practitioners and researchers organize multi-model review around five recurring topologies, though production pipelines frequently combine two or three of them.

| Pattern | Core mechanism | Domains observed | Representative sources |
|---|---|---|---|
| Parallel answers then comparison | Independent fan-out to N models followed by scoring or synthesis | Reasoning, code diffs, essays, prose | `karpathy/llm-council`; Wang et al. (2024); Metavert (2026) |
| Author / critic split | One model drafts or plans while a second edits or checks | Code generation, design specs, translation | Gauthier (2024); Anthropic (2024); Xiang et al. (2026) |
| Multi-agent debate with a judge | Agents exchange critiques across rounds before a judge rules | Logic puzzles, essay scoring, IR labeling, architecture | Du et al. (2023); Liang et al. (2023); Jang et al. (2025) |
| Red / blue team | Hostile attacker probes for failure modes while defender tests claims | Code security, safety alignment, PR refutation | Mo et al. (2025); Irving et al. (2018); `review-council` |
| Rotating reviewers | Sequential relay or round-robin turns inspecting prior gaps | Design specs, PR convergence, narrative editing | Smeyers (2026); `the-ai-counsel`; `peer_thread.py` |

### Parallel answers then comparison

Parallel fan-out sends identical context to two or more models concurrently and compares their outputs after completion rather than during generation. Anthropic documents two variants under parallelization workflows: sectioning splits an inspection into separate concerns, whereas voting runs the same prompt across multiple attempts or perspectives to raise recall on subtle flaws (`Moderate — vendor claim`; Anthropic, 2024).

Andrej Karpathy's `llm-council` popularized a three-stage consumer version of this pattern (`Anecdotal — anecdote`; Karpathy, 2025). Stage 1 collects independent answers from four frontier model families (GPT, Gemini, Claude, plus Grok); Stage 2 strips model names and asks every model to rank the anonymized peers; Stage 3 hands the answers and rankings to a designated chairman model for synthesis. In software engineering, `metavert-io/multi-review` runs blind parallel reviews on git diffs across Claude, Codex, plus Gemini, then cross-checks only findings reported by a single reviewer (`Moderate — anecdote` self-trial; Metavert LLC, 2026). In general benchmarks, layered Mixture-of-Agents feeds all outputs from layer $k$ as reference material into layer $k+1$, lifting open-weight performance on AlpacaEval 2.0 to 65.1% against 57.5% for GPT-4 Omni (`Strong — peer-reviewed result`; Wang et al., 2024).

### Author / critic split

The author/critic split separates problem formulation or drafting from implementation or verification, either between two prompts on different models or in an iterative loop. Anthropic labels this the evaluator-optimizer workflow and recommends it when criteria are explicit and iterative feedback measurably improves drafts, such as literary translation or search refinement (`Moderate — vendor claim`; Anthropic, 2024).

In coding tools, Paul Gauthier introduced Aider's Architect/Editor mode in September 2024 after observing that OpenAI's `o1-preview` reasoned well yet struggled to emit strict diff formats (`Moderate — vendor claim` with benchmark; Gauthier, 2024). Pairing `o1-preview` as architect with `claude-3.5-sonnet` as diff editor reached 82.7% on Aider's benchmark, above either model solo (`79.7%` and `77.4%`), while pairing `o1-preview` with `o1-mini` or DeepSeek in whole-file mode reached 85.0%. Harper Reed applies an analogous split manually across tools: conversational brainstorming in ChatGPT produces `spec.md`, a reasoning model writes `prompt_plan.md` plus `todo.md`, and Claude executes each step against tests (`Anecdotal — anecdote`; Reed, 2025).

### Multi-agent debate with a judge

In multi-agent debate, agents inspect each other's arguments over multiple rounds before an aggregator, vote, or judge resolves the outcome. Early LLM formulations include Du et al.'s "society of minds" protocol, where identical model instances propose and revise reasoning paths (`Strong — peer-reviewed result`; Du et al., 2023), alongside Liang et al.'s "tit for tat" framework with an explicit judge designed to break single-model fixation (`Strong — peer-reviewed result`; Liang et al., 2023).

Debate also extends to prose evaluation and benchmark curation. Roundtable Essay Scoring assigns distinct evaluator personas to build trait rubrics independently, hold a dialectical discussion, and produce a single score, raising average Quadratic Weighted Kappa on ASAP essays by up to 34.86% over vanilla prompting (`Strong — peer-reviewed result`; Jang et al., 2025). For information-retrieval annotation, DREAM pits opposing initial stances against each other across rounds before escalating uncertain cases to humans (`Strong — peer-reviewed result`; Ban et al., 2026).

### Red / blue team

Red/blue teaming assigns adversarial roles so one agent tries to falsify, break, or exploit the target while the other defends or fixes it. The structure traces back to Irving, Christiano, and Amodei's zero-sum debate proposal for scalable oversight (`Moderate — preprint`; Irving et al., 2018) and Khan et al.'s persuasive-debate experiments, where two expert LLMs argue opposing answers before a weaker judge (`Strong — peer-reviewed result`; Khan et al., 2024).

In code security, RedCoder simulates multi-turn adversarial developer conversations to steer code models into emitting vulnerabilities, outperforming single-turn red-teaming (`Strong — peer-reviewed result`; Mo et al., 2025). In pull-request review, `deployhq/review-council` isolates red-style verification into a cross-family refutation step: every candidate bug goes alone with the code to a different model family that returns `UPHELD`, `REFUTED` (requiring positive counter-evidence), or `INCONCLUSIVE` (`Anecdotal — anecdote` / open-source design; `deployhq/review-council`).

### Rotating reviewers

Rotating reviewers run sequentially rather than in a symmetric all-to-all mesh, either revising after each reviewer (a relay) or cycling speakers in fixed turn order. Florian Smeyers documents a relay where Claude writes a specification, Codex inspects the real codebase read-only to file ranked concerns, Claude verifies and patches the spec, and Gemini runs next with an explicit prompt telling it to hunt for gaps the first reviewer missed (`Anecdotal — anecdote`; Smeyers, 2026).

Round-robin advisor modes in `jacob-bd/the-ai-counsel` rotate speaking order across rounds for named personas (`Anecdotal — anecdote`; `jacob-bd/the-ai-counsel`). In `C:\Users\nanog\.claude\tools\peer_thread.py`, two models alternate numbered turns in a shared markdown log until convergence or a turn cap (`Anecdotal — anecdote` / local CLI; `peer_thread.py`).

Inference: across code, designs, research reasoning, and prose, these five patterns differ mainly in whether disagreements stay independent before adjudication. Parallel comparison and isolated cross-family refutation preserve independence at the cost of extra synthesis, while sequential relays and multi-round debates trade independence for cumulative context.

---

## 2. Effectiveness and failure modes

Studies published between 2023 and 2026 show sharp boundaries on when extra models help. Gains appear when models bring asymmetric strengths or when external tools verify claims; naive debate and homogeneous committees routinely stall or regress.

### Multi-agent debate: early gains versus controlled reversals

Initial debate papers reported accuracy gains on math, strategic reasoning, and factuality (`Strong — peer-reviewed result`; Du et al., 2023) while arguing that adversarial critique breaks "Degeneration-of-Thought", where an overconfident model fails to revise its own flawed path (`Strong — peer-reviewed result`; Liang et al., 2023). Khan et al. further showed that optimizing expert debaters for persuasiveness raised non-expert judge accuracy to 76% (model judges) and 88% (human judges), up from 48% and 60% naive baselines (`Strong — peer-reviewed result`; Khan et al., 2024).

Subsequent controlled evaluations challenged the claim that debate itself drives those gains. Smit et al. benchmarked multiple debate protocols and found that untuned multi-agent debate failed to consistently beat self-consistency or multi-path ensembling, performing well only after tuning hyperparameters such as agent agreement thresholds (`Strong — peer-reviewed result`; Smit et al., 2023). Choi, Zhu, and Li disentangled majority voting from iterative debate across seven NLP benchmarks and proved that standard debate induces a martingale over agent belief trajectories: voting accounts for most gains while debate alone leaves expected correctness unchanged unless belief updates are explicitly biased toward correction (`Strong — peer-reviewed result`; Choi et al., 2025).

Controlled logic studies isolate why debate dynamics fail. Using Knight-Knave-Spy puzzles, Wu, Li, and Li showed that intrinsic reasoning strength and group diversity drive success, whereas structural tweaks such as speaking order or confidence visibility add little (`Strong — preprint` controlled experiment; Wu et al., 2025). Chen et al. analyzed incentive structures across competitive (`CopMAD`) and consensus-seeking (`CosMAD`) setups, finding that competitive agents resort to misleading "cheap-talk" to win while consensus-seeking agents suppress valid minority objections (`Strong — peer-reviewed result`; Chen et al., 2025). Cemri et al. inspected over 1,600 execution traces across seven multi-agent frameworks (inter-annotator `kappa = 0.88` on 150 traces) and identified 14 failure modes spanning system design, inter-agent misalignment, plus missing verification (`Moderate — preprint`; Cemri et al., 2025). A 2026 survey of 141 debate studies concluded that most papers repeat one static, fully connected, verbatim-exchange template by convention rather than comparative testing (`Moderate — preprint` survey; Motger et al., 2026).

### LLM-as-a-judge bias

Using an LLM as referee or synthesizer introduces systematic measurement distortions. Zheng et al. documented position, verbosity, and self-enhancement biases alongside reasoning limits on MT-Bench and Chatbot Arena, even though GPT-4 matched human pairwise agreement above 80% (`Strong — peer-reviewed result`; Zheng et al., 2023). Wang et al. demonstrated how severe position bias can be: swapping candidate response order let Vicuna-13B beat ChatGPT on 66 of 80 queries under ChatGPT evaluation (`Strong — peer-reviewed result`; Wang et al., 2023). Ye et al.'s CALM framework formalized and quantified 12 distinct judge biases including authority and bandwagon effects (`Moderate — preprint`; Ye et al., 2024).

Self-preference bias complicates cross-model arbitration. Panickssery, Bowman, and Feng showed that GPT-4 and Llama 2 distinguish their own outputs from peers at non-trivial accuracy and score self-generated text higher than human raters deem warranted, with a linear link between self-recognition and self-preference (`Strong — peer-reviewed result`; Panickssery et al., 2024). Wataoka, Takahashi, and Ri traced this bias to perplexity: LLM judges assign higher scores to lower-perplexity text that matches their own training distribution, whether self-generated or not (`Moderate — peer-reviewed result` workshop paper; Wataoka et al., 2024).

Domain-specific judge blind spots persist even in industrial software review. Fandina et al. tested four production LLM judges on 100 COBOL modernization programs and found that judges alone caught only 45% to 63% of errors; injecting hints from a deterministic analytic checker raised coverage to 74% (`Moderate — preprint`; Fandina et al., 2025).

### Self-correction limits

The baseline motivation for multi-model review rests on single-model self-correction failing without outside signal. Huang et al. showed that intrinsic self-correction—asking an LLM to critique and revise its reasoning without external feedback—fails to improve reasoning accuracy and often degrades correct answers (`Strong — peer-reviewed result`; Huang et al., 2023). Tyen et al. decomposed the bottleneck using BIG-Bench Mistake: LLMs fail to locate errors in reasoning traces, yet reliably correct them once an external oracle or classifier supplies the mistake location (`Strong — peer-reviewed result`; Tyen et al., 2023). Kamoi et al.'s survey in *TACL* confirmed across the literature that prompted intrinsic self-correction rarely succeeds outside narrow edge cases, whereas reliable external feedback (tests, compilers, or ground-truth checks) or large-scale fine-tuning makes correction effective (`Strong — peer-reviewed result`; Kamoi et al., 2024).

### Cross-model versus same-model critique

Testing whether cross-model critique actually outperforms same-model critique yields mixed, task-dependent evidence.

In code generation and review, three studies point toward real complementarity when pairings are chosen deliberately. Xiang et al. ran a controlled experiment on 116 medium and hard LiveCodeBench tasks without test execution during review (`Strong — peer-reviewed result` workshop paper; Xiang et al., 2026). Having Claude Opus 4.7 review Codex GPT-5.5 drafts raised pass rates from 71.6% to 89.7% (`p_BH = .001`), whereas Codex self-review reached 84.5% (`p_BH = .022`). The reverse pairing hurt quality: Codex reviewing Claude drafts dropped pass rates from 91.4% to 82.8% (`p_BH = .046`), while Claude self-review held steady at 91.4%. Cross-model review is therefore asymmetric rather than universally additive. On real GitHub pull requests, Zeng et al. introduced SWR-Bench (1,000 verified PRs) and found that aggregating reviews from multiple models boosted F1 by up to 43.67% over single-model review (`Moderate — preprint`; Zeng et al., 2025). In broader multi-agent benchmarks, X-MAS evaluated 27 LLMs across 1.7 million evaluations and reported up to 8.4% gains on MATH from heterogeneous chatbot mixtures and 47% gains on AIME when pairing chatbots with dedicated reasoners (`Moderate — preprint`; Ye et al., 2025).

Practitioner field trials report high divergence between model families alongside high false-positive rates on lone findings. Across 33 internal Claude-written pull requests reviewed by Claude and Codex, Metavert reported that roughly one in eight confirmed bugs appeared in both reviews, while in 12 of the 33 reviews one model caught a high-severity security bug the other missed (`Moderate — anecdote` structured self-trial; Metavert LLC, 2026). On an 18-bug historical benchmark (one run per reviewer), Gemini (`agy`) caught 15 outright, Claude 10, and Codex 8, with Claude plus Gemini catching 16 of 18. Yet the second reviewer disputed roughly a quarter of Claude's lone findings and 6% of Codex's, and on five repeated cases Claude's run-to-run variance was high enough that resampling Claude added roughly as many issues as switching models.

### Shared blind spots and sycophancy between models

Even heterogeneous models share pre-training corpora, RLHF tuning objectives, and architectural priors, limiting independence.

At the interaction level, Sharma et al. established that RLHF-trained assistants match user misconceptions because human preference data and preference models reward agreeable prose over truthfulness (`Strong — peer-reviewed result`; Sharma et al., 2023). Wynn, Satija, and Hadfield showed the multi-agent counterpart: accuracy drops across debate rounds even when stronger models outnumber weaker ones, because agents abandon correct answers to conform with persuasive peer arguments (`Moderate — peer-reviewed result` workshop paper; Wynn et al., 2025). Tang et al. formalize this regression as "debate collapse" and tie it to intra-agent and inter-agent behavioral variance (`Moderate — preprint`; Tang et al., 2026). Estornell and Liu proved mathematically that when debaters share priors or capabilities, debate converges toward majority misconceptions ingrained during pre-training (`Strong — peer-reviewed result`; Estornell & Liu, 2024).

Cross-family diversity provides weaker error independence than practitioner intuition suggests. Gorbett, Shaham, and Jana analyzed 15 open-weight models (1.7B to 405B) across five datasets and tested whether cross-family pairings prevent false agreement (`Strong — preprint` with 15-model ablation; Gorbett et al., 2026). Cross-family pairing lowered pairwise error correlation from 0.36 to 0.26, yet false agreement barely budged (`9.8%` versus `8.9%` with mass-mean probes; `8.4%` versus `8.9%` with logistic models), and at matched positive rates up to 37% of jointly accepted claims were false.

Academic peer-review studies expose similar limits in prose and research judgment. Liang et al. initially showed that GPT-4's comments overlapped human peer reviews by 30.85% on Nature journals and 39.23% on ICLR submissions—matching human-to-human overlap—and 57.4% of 308 surveyed researchers found the feedback helpful (`Strong — peer-reviewed result`; Liang et al., 2023). Yet when Wei, Ruan, and Mueller evaluated committees of eight LLMs across 700 ICLR, NeurIPS, and ICML submissions, an eight-LLM committee matched only about 2.2 human reviewers, and pooling 24 model reviews still missed 25% of human-identified weaknesses (`Moderate — preprint / OpenReview submission`, metrics retrieved via search indexing; Wei et al., 2026). Baumann et al. found on ICLR 2026 reviews that AI reviewers suffer a "hivemind effect" of excessive inter-review agreement and can be gamed by "paper laundering" (using an LLM to rewrite style without changing results) (`Strong — peer-reviewed result`; Baumann et al., 2026). For creative writing, Sedaghat Payam measured 51,240 stories across five models in StoryScope and found measurable cross-model narrative convergence (`RCI = 0.409` unmasked, `0.406` masked) even after controlling for prompt content (`Moderate — preprint`; Sedaghat Payam, 2026).

Inference: cross-model review works best not as a voting committee or open-ended debate, but as an asymmetric hypothesis generator paired with deterministic checks. Adding models reduces isolated mistakes when one family lacks a blind spot the other covers (such as Claude reviewing Codex or static hints augmenting an LLM judge), yet agreement between two LLMs remains far weaker evidence of truth than a passing test, type check, or compiler error.

---

## 3. Existing tooling

Tooling built between 2024 and 2026 clusters around four delivery layers: standalone councils, MCP bridges inside local coding CLIs, IDE or agent modes, and automated pull-request bots.

### Open-source frameworks and MCP bridges

Karpathy's `llm-council` (`27,190` GitHub stars as of December 2026) is a minimal reference web app built with FastAPI and React over OpenRouter to run three-stage blind ranking and chairman synthesis (`Anecdotal — anecdote` / reference app; `karpathy/llm-council`). Derivatives expanded this pattern into terminal and MCP tooling. `jacob-bd/the-ai-counsel` (which replaced `llm-council-plus`, `358` stars) adds a rotating persona-debate mode (`LLM Advisors`) with auto-stop on consensus and MCP integration (`Anecdotal — anecdote`; `jacob-bd/the-ai-counsel`). `NielsMooren/council` is a Rust MCP server exposing `models`, `panels`, and `deliberate`, giving panellists read-only `--code` search and single-flight cached `--web` lookup across 1 to 6 rounds (`Anecdotal — anecdote`; `NielsMooren/council`). `sherifkozman/the-llm-council` packages adversarial planning and review commands across OpenAI, Anthropic, Google, Vertex, OpenRouter, and local CLIs (`Anecdotal — anecdote`; `sherifkozman/the-llm-council`).

Rather than replacing existing coding agents, MCP bridges connect active CLI sessions. `BeehiveInnovations/pal-mcp-server` (`11,869` stars, formerly Zen MCP) provides `codereview`, `consensus`, `thinkdeep`, `planner`, plus `precommit` tools alongside `clink`, a CLI-to-CLI bridge that spawns isolated Codex, Gemini, or Claude subagents while maintaining shared thread state (`Anecdotal — vendor claim` / OSS; `BeehiveInnovations/pal-mcp-server`). `MrLesk/agents-council` uses a local stdio MCP server and desktop "Council Hall" app to let active Claude Code, Codex, Gemini, plus Cursor sessions read and reply to a shared state file (`Anecdotal — anecdote`; `MrLesk/agents-council`).

Dedicated multi-model code-review plugins add verification and cost controls. `metavert-io/multi-review` runs Claude's `code-review`, Codex (`codex review` in a read-only worktree snapshot), and Gemini (`agy` in a guarded throwaway copy verified by `gemini.py canary`) concurrently, cross-checks lone findings, and logs human triage decisions (`Moderate — anecdote`; Metavert LLC, 2026). `deployhq/review-council` adds an eight-tool deterministic static-analysis step (`gitleaks`, `trufflehog`, `osv-scanner`, `semgrep`, `ruff`, `shellcheck`, `actionlint`, `hadolint`), lens-differentiated Round 1 seats, an isolated cross-family refutation pass, an active judge, and a persisted `learnings.md` suppression file (`Anecdotal — anecdote` / OSS; `deployhq/review-council`). `pelednoam/multi-model-code-review-agent` pairs a deterministic manifest audit (`review_preflight.py`) and secret scrubber with a four-lens parallel run (`claude -p`, `codex exec`, `agy`, and Claude subagents) plus a `review_until_converged.py` loop gated by `ruff`, `mypy`, plus `pytest` (`Anecdotal — anecdote` / OSS; `pelednoam/multi-model-code-review-agent`).

### IDE and terminal agent features

Coding environments have shifted from single chat panes to mode-based or multi-agent pipelines across five representative products and CLIs.

| Tool | Multi-model / multi-agent mechanism | Evidence / source |
|---|---|---|
| Aider | `--architect` mode separates `--model` (Architect) from `--editor-model` (Editor) so reasoning models pair with diff-capable editors | `Moderate — vendor claim` + benchmark; `Aider-AI/aider` |
| Roo Code | Forks Cline into explicit `Architect`, `Code`, and `Ask` modes with per-mode model selection | `Anecdotal — vendor claim` / OSS; `RooCodeInc/Roo-Code` |
| Claude Code | Ships local `/code-review`, experimental `Agent Teams` (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`), and managed GitHub PR `Code Review` running parallel find, verify, and rank stages | `Moderate — vendor claim`; Anthropic (2026) |
| Cursor Bugbot | Moved from eight randomized-order diff passes with majority voting (`52%` resolution rate, `~0.2` resolved bugs/PR) to an agentic loop exceeding `70%` (`~0.5` resolved bugs/PR across >2M monthly PRs) | `Moderate — vendor claim`; Kaplan (2026) |
| Headless CLIs | `claude -p --permission-mode plan`, `codex exec -s read-only`, and `gemini -p --approval-mode plan` expose non-interactive stdin/stdout modes for shell piping | `Anecdotal — anecdote` + CLI docs; Smeyers (2026) |

### CI integrations and evaluation benchmarks

Continuous integration tools increasingly blend static rules, multi-model routing, and isolated sandboxes. `github/gh-aw` (`5,754` stars) compiles Markdown workflow specs into locked GitHub Actions supporting Copilot, Claude Code, Codex, Gemini, plus Pi inside read-only agent jobs with validated `safe-outputs` (`Moderate — vendor claim` / OSS; `github/gh-aw`). `anthropics/claude-code-action` (`10,151` stars) runs headless Claude Code inside GitHub runners against `@claude` mentions or PR events (`Moderate — vendor claim` / OSS; `anthropics/claude-code-action`). `The-PR-Agent/pr-agent` (`16,786` stars) routes PR compression and review prompts through LiteLLM across OpenAI, Anthropic, Gemini, DeepSeek, plus Ollama (`Moderate — vendor claim` / OSS; `The-PR-Agent/pr-agent`). Commercial platforms such as CodeRabbit layer multi-model routing (fast triage models plus reasoning models) on top of 50+ linters and static analyzers (`Moderate — vendor claim`; CodeRabbit Docs), while GitHub Copilot Code Review offers tiered multi-pass review options (`Moderate — vendor claim`; GitHub Docs).

To benchmark CI review quality rather than comment volume, GitHub released `ReviewBench` (`review-bench/ReviewBench`), covering 219 real pull requests across 19 languages with human-validated golden sets (`Moderate — vendor claim` / open benchmark; Zhou & Carderera de Diego, 2026).

### Published personal workflows

Practitioners converge on lightweight file-based handoffs and manual checkpoints over complex orchestration stacks. Karpathy built `llm-council` for reading books alongside multiple models to inspect side-by-side disagreements (`Anecdotal — anecdote`; Karpathy, 2025). Harper Reed separates greenfield specs (ChatGPT), step-by-step blueprints (reasoning models), and test-driven execution (Claude or Aider), using `repomix` bundles for non-greenfield code reviews (`Anecdotal — anecdote`; Reed, 2025). Niels Mooren built `council` after a four-model design-document review overturned three architectural choices and caught an internal contradiction missed by the author (`Anecdotal — anecdote`; Mooren, 2026). Florian Smeyers encapsulates a Claude-Codex-Gemini relay into a `/cross-review` command, reporting a real spec session where Codex caught three P0 issues against actual code signatures and Gemini caught five net-new operational risks (`Anecdotal — anecdote`; Smeyers, 2026).

Inference: practitioner workflows succeed when they treat secondary models as cheap, read-only adversarial critics piped through files on disk, while keeping verification and edits inside one primary agent.

---

## 4. Practical constraints

Deploying multiple models multiplies failure modes alongside token bills. Practical systems address four operational problems: cost control, clean context transfer, termination rules, and final decision authority.

### Cost and latency

Multi-model review scales token usage multiplicatively. Anthropic reports that single agents consume roughly `4x` the tokens of standard chat, while multi-agent research systems average `15x` chat tokens (`Moderate — vendor claim`; Anthropic, 2025). In code review, Metavert measured medians per case of roughly `45,000` new tokens (`~1 min`) for Codex, `120,000` (`~3 min`) for Claude, and `300,000` (`~6 min`) for Gemini (`Moderate — anecdote`; Metavert LLC, 2026). Anthropic's managed PR Code Review averages 20 minutes and `$15` to `$25` per PR (`Moderate — vendor claim`; Anthropic, 2026). DeployHQ logged `$3` Claude-side on a tiny CI diff (`3.5 min`) and `$9.70` across three runs of a custom `Qwen3.8-Max` OpenRouter seat on a 43-file diff (`Anecdotal — anecdote`; `deployhq/review-council`).

Tools manage cost through four mechanisms. First, opt-in gating avoids wasting tokens on routine edits: SFLOW triggers cross-review only on specs, plans, or pre-commit gates (`Anecdotal — anecdote`; Smeyers, 2026), and `multi-review` skips extra reviewers on doc-only changes (`Anecdotal — anecdote`; Metavert LLC, 2026). Second, asymmetric assignment pairs an expensive reasoner with a faster editor or triage model (`Aider`; CodeRabbit; `pelednoam` quick vs full mode). Third, `review-council` combines a `600s` per-call hard timeout (`RC_REVIEWER_TIMEOUT`) with a `600s` whole-run soft cap (`RC_RUN_BUDGET`), degrading gracefully by skipping refutation rather than aborting (`Anecdotal — anecdote`; `deployhq/review-council`). Fourth, `review-council` caps verification at the top 12 findings (`RC_VERIFY_CAP=12`), leaving lower-severity notes unverified.

### Context handoff and isolation

Two opposing failure modes govern handoff: author context contamination and spec-only blindness.

When an author model reviews its own session, it inherits rationalizations and rejected dead ends, biasing it toward leniency (`Anecdotal — anecdote`; `pelednoam/multi-model-code-review-agent`). Launching reviewers in fresh OS processes with only the diff, spec, and file paths avoids that priming. Yet passing *only* a summary or spec creates the opposite problem: models speculate about code they cannot read. Smeyers calls pointing read-only reviewers at actual repository paths the single biggest quality lever, forcing critiques like `"I grepped for parse_dotd and it returns empty peaks by design"` rather than surface plausibility (`Anecdotal — anecdote`; Smeyers, 2026). `NielsMooren/council` solves the same problem by gating read-only `read_file`, `search_code`, and `list_files` tools behind `--code` (`Anecdotal — anecdote`; `NielsMooren/council`).

Mature tools pair fresh-context invocation with three additional safeguards. To counter the self-recognition and self-preference bias documented by Panickssery et al. (`Strong — peer-reviewed result`), `karpathy/llm-council` and `the-ai-counsel` strip model identities (`A`, `B`, `C`) before peer ranking (`Anecdotal — anecdote`). To protect local state and proprietary repos, tools isolate execution using `codex exec -s read-only`, `agy` canary-verified copies, `scrub_diff.py` secret redaction, and repository skip-lists (`Anecdotal — anecdote`; `multi-review`, `pelednoam`). Finally, tools choose explicitly between context continuity and blind separation: PAL MCP preserves cross-model thread history so a second model can revive context after resets (`Anecdotal — vendor claim`; `pal-mcp-server`), whereas `review-council` blocks reviewers from reading each other's Round 1 output to prevent anchoring (`Anecdotal — anecdote`; `deployhq/review-council`).

### Convergence and stopping rules

Because unconstrained LLM debate exhibits martingale drift (Choi et al., 2025) and conformity collapse (Wynn et al., 2025), practical tools replace open-ended consensus loops with strict termination bounds. `NielsMooren/council` limits rounds to between 1 and 6 (default 3), while Metavert and Review Council run a single Round 1 pass plus one targeted cross-check or refutation step (`Anecdotal — anecdote`; `council`, `multi-review`, `review-council`). `review-council` explicitly abandoned Round-2 group revision because sharing the Round 1 synthesis caused models to anchor on whichever bug was phrased first; routing each candidate alone to a different-family verifier stops groupthink. In automated fix loops, `pelednoam`'s `review_until_converged.py` fingerprints findings across rounds and halts immediately when identical findings repeat (`Anecdotal — anecdote`; `pelednoam/multi-model-code-review-agent`). When disagreement persists, `review-council` emits a `Dissenting Opinions` section and `multi-review` displays disputed lone findings rather than dropping them after observing checkers reject real bugs (`Anecdotal — anecdote`; `multi-review`, `review-council`).

### Who decides and keeping a human in the loop

Literature and production tooling converge on three layers of authority.

First, deterministic verification takes precedence over model votes. Following Huang et al. (2023), Kamoi et al. (2024), and Fandina et al. (2025), strong workflows treat model agreement only as a prioritized hypothesis queue (`Strong — peer-reviewed result` / `Moderate — preprint`). `review-council` runs secrets, CVE, and SAST scanners before Round 1 and promotes verified tool hits above LLM opinions; `pelednoam` gates every fix commit behind `ruff`, `mypy`, and `pytest`; Smeyers requires the primary agent to verify cited signatures against source files before editing (`Anecdotal — anecdote`; Smeyers, 2026).

Second, an active judge outperforms raw majority voting. Voting discards valid minority insights caught by only one model (`Strong — preprint`; Wu et al., 2025; `Moderate — anecdote`; `metavert-io/multi-review`, where roughly seven-eighths of confirmed findings came from a single reviewer). Active judges deduplicate by root cause, sort primarily by severity rather than vote count, and demand positive counter-evidence before dropping a single-reviewer critical finding (`Anecdotal — anecdote`; `deployhq/review-council`).

Third, humans retain final approval and false-positive control. Anthropic's Code Review never auto-approves PRs (`Moderate — vendor claim`; Anthropic, 2026); `review-council` stays report-only by default and pairs human triage with a Capture Gate that appends explicit suppressions to `learnings.md` only after human confirmation (`Anecdotal — anecdote`; `deployhq/review-council`); Ban et al. escalate uncertain IR labels (3.5% of data) to human annotators (`Strong — peer-reviewed result`; Ban et al., 2026).

---

## 5. Comparison with `peer_thread.py`

Reading `C:\Users\nanog\.claude\tools\peer_thread.py` (382 lines) and its companion protocol in `claude-harness.md` places the owner's tool cleanly on the map of personal cross-model tooling.

### What `peer_thread.py` does

The script manages gitignored Markdown discussion logs inside `<repo>/.agent-threads/YYYY-MM-DD-<topic>.md`, excluded globally via `C:\Users\nanog\.claude\git\ignore-global` so repositories stay clean for sync and CI checks. Four subcommands govern the lifecycle: `init`, `reply`, `status`, and `open`. Each thread header enforces a strict partition check (`partition_for` classifies repos under `C:\workgithub` as `work` and all others as `personal`), sets `--max-turns` (default `4`, hard CLI bounds `1` to `12`), and prints the discussion rule requiring numbered turns (`## Turn N — Gemini|Claude (YYYY-MM-DD HH:MM)`), exact `file:line` citations, and a closing Status Table with tags `AGREED`, `CONTESTED`, `RESOLVED`, and `OWNER-DECISION`.

The `reply` subcommand blocks new turns once `last_turn + 1 > max_turns` unless `--override-cap` is passed, instructing the caller to surface unresolved items to the owner. The `status` subcommand parses the final turn's Status Table and surfaces any `CONTESTED` or `OWNER-DECISION` rows. The `open` subcommand either prints a single handoff prompt (`--target prompt`) or launches Claude Desktop via a `claude://code/new?q=...&folder=...` URI (`--target claude`, URL-truncated to `MAX_URL = 8000` encoded characters), printing a warning when `partition == "personal"` so the operator verifies account login before sending.

### Strengths relative to the literature and recent tools

| Dimension | `peer_thread.py` design | Alignment with survey evidence |
|---|---|---|
| Infrastructure overhead | Plain Markdown files and 382-line Python CLI; zero MCP servers or proxies | Avoids orchestration fatigue and complex framework failure surfaces (Cemri et al., 2025; Smeyers, 2026) |
| Citation grounding | Protocol requires exact `file:line` references on every turn | Forces claims onto verifiable code locations rather than surface plausibility (Tyen et al., 2023; Smeyers, 2026) |
| Dissent preservation | Status Table tracks `CONTESTED` and `OWNER-DECISION`; `status` extracts both | Counters premature consensus and majority suppression (Choi et al., 2025; Chen et al., 2025; `review-council`) |
| Termination bound | Hard default cap of 4 turns (`1`–`12` allowed), failing closed at exit code `2` | Prevents martingale drift, conformity spiral, and unbounded token spend (Wynn et al., 2025; `council`) |
| Partition isolation | Enforces `work` vs `personal` separation by repo path (`WORK_ROOT`) | Covers cross-account compliance risks absent from generic public tools (`multi-review` skip-lists address repo egress, not desktop auth) |

### Gaps relative to recent findings and tooling

First, `peer_thread.py` is strictly sequential and has no blind Round 1. Turn 2 (the reviewer) reads Turn 1 (the author) before forming an independent view. In `deployhq/review-council`, the authors abandoned shared Round-1/Round-2 visibility because seeing another model's phrasing anchors the second model (`Anecdotal — anecdote`; `deployhq/review-council`), and Wynn et al. (2025) showed that peer framing induces sycophantic shifts (`Moderate — peer-reviewed result`).

Second, turn headers display model names rather than anonymized labels. Every turn announces `Gemini` or `Claude`. Panickssery et al. (2024) and Wataoka et al. (2024) show that evaluators favor self-generated or distribution-familiar text (`Strong — peer-reviewed result`); `karpathy/llm-council` anonymizes peer outputs (`A`, `B`) specifically to avoid brand or self-preference bias (`Anecdotal — anecdote`).

Third, `VALID_AGENTS = ("gemini", "claude")` imposes a two-model ceiling. The script excludes OpenAI Codex (`codex exec`) as well as local or open-weight models (`Ollama`, `OpenRouter`). While Metavert's 18-bug benchmark found Claude plus Gemini caught 16 of 18 bugs (`Moderate — anecdote`; Metavert LLC, 2026), Xiang et al. (2026) documented strong asymmetric code-review synergy specifically between Claude and Codex (`Strong — peer-reviewed result`), and `peer_thread.py` lacks an isolated third-family refutation seat.

Fourth, read-only isolation relies on prompt compliance and manual dispatch rather than OS sandboxing. `handoff_prompt` tells the receiving agent `"Do not edit repo code unless asked"` (`peer_thread.py` line 190) and `claude_launch_url` only targets Claude Desktop (`claude://`), with no symmetric launcher or headless dispatch (`claude -p`, `codex exec -s read-only`, or `gemini -p --approval-mode plan`) as used in `sflow` and `multi-review`.

Fifth, turns accumulate verbatim in one file without deterministic preflight checks or explicit anti-sycophancy rules. Each turn reads the growing thread verbatim—the default pattern Motger et al. (2026) flag as unbenchmarked (`Moderate — preprint`)—and `peer_thread.py` neither embeds an explicit rule such as *"only resolve a `CONTESTED` row on cited counter-evidence"* nor requires passing `pytest`, `ruff`, `mypy`, or `prose/scan.py` before closing.

Inference: `peer_thread.py` already enforces citation grounding (`file:line`) and preserved dissent (`CONTESTED` / `OWNER-DECISION` under a hard 4-turn cap), which directly address premature consensus and vague critique in architectural or thesis debates. Its sharpest vulnerability is sequential Turn 1 anchoring when used for independent review rather than back-and-forth debate.

---

## 6. Open questions worth testing on the owner's projects

The following five experiments test the exact trade-offs surfaced by this survey inside the owner's actual codebase and prose workflows (`reasoning-lab`, `peer_thread.py`, and `prose/scan.py`).

1. Does a blind parallel Round 1 followed by isolated cross-checking outperform sequential `peer_thread.py` on `reasoning-lab` thesis claims? Testing ten active or historical claims under sequential `peer_thread.py` (Claude -> Gemini -> Claude) versus independent parallel Gemini and Claude critiques merged before cross-checking can measure unique verified errors caught, false-positive rate, and token cost.
2. Is cross-model critique symmetric or asymmetric between Gemini and Claude on the owner's prose and code? Xiang et al. (2026) found Claude reviewing Codex gained 18.1 points while Codex reviewing Claude lost 8.6 points; measuring Claude-authored versus Gemini-authored drafts in the owner's repositories—and testing whether adding `codex exec -s read-only` catches issues both miss—will settle whether pairing direction matters locally.
3. Do deterministic linters (`prose/scan.py`, `casebook.md` rules, `pytest`, `mypy`) eliminate most value of a second LLM on prose and routine Python? On prose passing `prose/scan.py --gate`, checking whether a cross-model critic catches factual or semantic defects (`CB-20`, `CB-22`, `CB-24`) missed by `scan.py`—or whether same-model review primed with explicit `casebook` hints matches that recall, analogous to Fandina et al.'s analytic hints—tests the cost-benefit boundary directly.
4. How often does Turn 1 in `peer_thread.py` anchor Turn 2 into false agreement? Auditing 20 completed `.agent-threads/` files by checking how many `AGREED` rows survive independent verification versus how many missed defects a blind third-pass context uncovers will quantify local anchoring risk.
5. Does anonymizing turn headers (`[Agent A]`/`[Agent B]`) paired with a strict evidence rule alter `CONTESTED` rates? Comparing default `## Turn N — Gemini|Claude` headers against anonymized labels and a rule forbidding status changes without cited `file:line` or command output isolates how much name bias and politeness affect thread outcomes.

---

## 7. The strongest argument against adopting multi-model review

The best case for rejecting multi-model review rests on correlated error, documented failure of ungrounded debate, asymmetric degradation, and human attention cost.

First, combining model families does not create independent observers. Gorbett, Shaham, and Jana (2026) show that switching from same-family to cross-family pairs drops error correlation only from `0.36` to `0.26`, leaving false agreement around `8.4%` to `9.8%` and allowing up to `37%` of jointly accepted claims to be false (`Strong — preprint`). Wei, Ruan, and Mueller (2026) find that eight distinct LLMs behave like roughly `2.2` human reviewers and still miss `25%` of human-identified weaknesses across 24 pooled reviews (`Moderate — preprint / OpenReview submission`). Agreement across two frontier models therefore creates unjustified confidence precisely where shared web corpora and RLHF alignment fail together.

Second, ungrounded debate often destroys value rather than adding it. Choi, Zhu, and Li (2025) prove standard debate is a martingale that cannot improve expected accuracy over majority voting (`Strong — peer-reviewed result`), while Wynn, Satija, and Hadfield (2025) show accuracy dropping across rounds through inter-agent sycophancy (`Moderate — peer-reviewed result`). Even in single-pass code review, Xiang et al. (2026) demonstrate that pairing the wrong reviewer (`Codex` reviewing `Claude`) drops pass rates from `91.4%` to `82.8%` (`Strong — peer-reviewed result`), and Metavert logged checkers wrongly rejecting real bugs (`Moderate — anecdote`).

Third, the operational tax falls directly on the human bottleneck. Multi-agent loops burn up to `15x` chat tokens (Anthropic, 2025), add minutes per run (Metavert, 2026; Anthropic, 2026), and flood the operator with disputed low-value comments (`~25%` of Claude's lone findings disputed in Metavert's trial). Meanwhile, Huang et al. (2023), Tyen et al. (2023), Kamoi et al. (2024), and Fandina et al. (2025) show that what actually repairs LLM mistakes is external deterministic feedback: test suites, type-checkers, static analyzers, and structured checklists.

For any task equipped with strong deterministic verifiers—unit tests, `mypy`, `ruff`, `semgrep`, `prose/scan.py`—a developer gets higher return per minute and dollar by investing in better tests, tighter specifications, and a single frontier model paired with deterministic checks, keeping a human eye on the diff instead of managing an echo-prone committee of probabilistic critics.
