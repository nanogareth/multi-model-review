# Sources

Bibliography of papers, engineering write-ups, repositories, and tools cited in `docs/FINDINGS.md`.

## Papers and preprints

- **[Du2023]** Yilun Du, Shuang Li, Antonio Torralba, Joshua B. Tenenbaum, and Igor Mordatch (2023, ICML 2024). *Improving Factuality and Reasoning in Language Models through Multiagent Debate*. https://arxiv.org/abs/2305.14325
- **[Huang2024]** Jie Huang, Xinyun Chen, Swaroop Mishra, Huaixiu Steven Zheng, Adams Wei Yu, Xinying Song, and Denny Zhou (2023, ICLR 2024). *Large Language Models Cannot Self-Correct Reasoning Yet*. https://arxiv.org/abs/2310.01798
- **[Kamoi2024]** Ryo Kamoi, Yusen Zhang, Nan Zhang, Jiawei Han, and Rui Zhang (2024, TACL). *When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs*. https://arxiv.org/abs/2406.01297
- **[Liang2023]** Tian Liang et al. (2023). *Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate*. https://arxiv.org/abs/2305.19118
- **[Panickssery2024]** Arjun Panickssery, Samuel R. Bowman, and Shi Feng (2024). *LLM Evaluators Recognize and Favor Their Own Generations*. https://arxiv.org/abs/2404.13076
- **[Verga2024]** Pat Verga et al. (2024). *Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models*. https://arxiv.org/abs/2404.18796
- **[Zhang2025]** Hangfan Zhang, Zhiyao Cui, Jianhao Chen, Xinrun Wang, Qiaosheng Zhang, Zhen Wang, Dinghao Wu, and Shuyue Hu (2025). *Stop Overvaluing Multi-Agent Debate—We Must Rethink Evaluation and Embrace Model Heterogeneity*. https://arxiv.org/abs/2502.08788
- **[Choi2025]** Hyeong Kyu Choi, Xiaojin Zhu, and Yixuan Li (2025). *Debate or Vote: Which Yields Better Decisions in Multi-Agent Large Language Models?* https://arxiv.org/abs/2508.17536
- **[Wynn2025]** Andrea Wynn, Harsh Satija, and Gillian Hadfield (2025). *Talk Isn't Always Cheap: Understanding Failure Modes in Multi-Agent Debate*. https://arxiv.org/abs/2509.05396
- **[Yao2025]** Binwei Yao, Chao Shang, Wanyu Du, Jianfeng He, Ruixue Lian, Yi Zhang, Hang Su, Sandesh Swamy, and Yanjun Qi (2025). *Peacemaker or Troublemaker: How Sycophancy Shapes Multi-Agent Debate*. https://arxiv.org/abs/2509.23055
- **[Xiang2026]** Zuodong Xiang, Yike Zhang, YueMing Zhang, and Hailu Xu (Jul 2026). *Cross-Model LLM Code Review: Should you use Claude to review Codex or vice versa?* https://arxiv.org/abs/2607.21656
- **[Song2026]** Tae-Eun Song (Oct 2026). *When Does a Second Model Help? Cross-Model Review in LLM Verification*. https://arxiv.org/abs/2610.01471

## Engineering write-ups and practitioner posts

- **[Gauthier2024]** Paul Gauthier (2024). *Separating code reasoning and editing (Aider Architect/Editor mode)*. https://aider.chat/2024/09/26/architect.html

## Repositories and tools

- **[KarpathyCouncil]** Andrej Karpathy. *llm-council* — parallel generation across frontier models, anonymized peer ranking, and chairman synthesis. https://github.com/karpathy/llm-council
- **[PalMCP]** Beehive Innovations. *pal-mcp-server* (formerly `zen-mcp-server`) — MCP server letting a primary coding agent consult external models (OpenAI, Gemini, Grok, Ollama, OpenRouter) inside one session. https://github.com/BeehiveInnovations/pal-mcp-server
- **[MartianCRB]** Martian. *code-review-benchmark* — open-source PR review benchmark measuring precision, recall, and F1 against human-verified golden comments on real open-source repositories. https://github.com/withmartian/code-review-benchmark
- **[PRAgent]** Qodo / community. *pr-agent* — open-source automated pull-request review tool supporting command-gated (`/review`, `/improve`) and multi-model GitHub/GitLab workflows. https://github.com/qodo-ai/pr-agent
- **[PeerThread]** Local tool in `~/.claude/tools/peer_thread.py` (inspected 2026-12-01) — gitignored numbered-turn markdown threads between Claude Code and Antigravity (Gemini) with a turn cap (`max_turns`, default 4), status table (`AGREED` / `CONTESTED` / `RESOLVED` / `OWNER-DECISION`), and work/personal partition enforcement.
