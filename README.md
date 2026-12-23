## Mohit Kumar · Software Engineer

Delhi, India  ·  Open to software engineering roles  ·  [mohitxcode@gmail.com](mailto:mohitxcode@gmail.com)

<p>
  <a href="https://mohitxcode.space/"><img src="./assets/links/portfolio.svg" alt="Portfolio" height="32" /></a>
  <a href="https://www.linkedin.com/in/mohitxcode/"><img src="./assets/links/linkedin.svg" alt="LinkedIn" height="32" /></a>
  <a href="https://x.com/_MohitXCode_"><img src="./assets/links/x.svg" alt="X" height="32" /></a>
  <a href="https://dev.to/mohitxcode"><img src="./assets/links/dev.svg" alt="DEV" height="32" /></a>
  <a href="https://leetcode.com/u/mohitxcode/"><img src="./assets/links/leetcode.svg" alt="LeetCode" height="32" /></a>
</p>

I build full-stack web apps and desktop tools. I’m especially interested in how software handles state, from keeping a timer accurate across screens to enforcing one API limit across many servers.

### Selected engineering work

**[KairoKey](https://github.com/MohitXCode/KairoKey) · Typing practice for developers**<br/>
I built a [TypeScript engine](https://github.com/MohitXCode/KairoKey/blob/master/lib/typing/keystroke-engine.ts) that measures time between keystrokes and groups errors by finger and character type. On the backend, I used [Redis sliding windows](https://github.com/MohitXCode/KairoKey/blob/master/lib/redis-rate-limit.ts) to share request limits across serverless instances.

**[Dewdrop](https://github.com/MohitXCode/Dewdrop) · Local-first task manager**<br/>
I shipped a [2.23 MiB beta installer](https://github.com/MohitXCode/Dewdrop/releases/tag/v0.3.0). Rust owns the [focus timer](https://github.com/MohitXCode/Dewdrop/blob/main/docs/focus-mode.md), and React calculates the countdown locally. Switching views preserves the session without polling Rust every second. [78 Rust and 53 frontend tests passed](https://github.com/MohitXCode/Dewdrop/actions/runs/50838332945).

**[Moxi](https://github.com/MohitXCode/moxi) · Native desktop utilities**<br/>
I built media controls and an opt-in clipboard history in C# and .NET. Clipboard entries stay in memory, and the [history tests](https://github.com/MohitXCode/moxi/blob/main/tests/Moxi.UnitTests/ClipboardHistoryTests.cs) check that excluded text stays out and pinned items survive eviction. [181 tests passed in CI](https://github.com/MohitXCode/moxi/actions/runs/50835539404).

### Technical skills

<picture>
  <source media="(max-width: 600px)" srcset="./assets/stack/small.svg" />
  <img src="./assets/stack/stack.svg" alt="Languages — TypeScript, Rust, C#, Python, JavaScript, SQL. Frameworks — React, Next.js, Tauri, .NET, WPF, Tailwind CSS. Backend — Node.js, PostgreSQL, Redis, Supabase, SQLite, Zod. Tools — Git, GitHub Actions, Docker, Vercel, Vite, pnpm." />
</picture>

**Algorithms and problem solving**  [LeetCode](https://leetcode.com/u/mohitxcode/) · [Codeforces](https://codeforces.com/profile/mohitxcode) · [HackerRank](https://www.hackerrank.com/profile/mohitxcode/)

<details>
<summary><strong>Engineering roadmap</strong> · What I plan to build and measure next</summary>

- **Algorithms** — Publish C++ and Python solutions for graphs, dynamic programming and heaps, with edge cases and time and space complexity.
- **Operating systems and networking** — Build a concurrent HTTP server in Go. Compare worker pools under load and trace requests through TCP and HTTP.
- **Databases** — Benchmark PostgreSQL queries before and after indexing. Use execution plans to explain changes in read latency and write cost.
- **Distributed systems** — Design a job queue with retries, idempotent workers and a dead-letter queue. Test recovery after a worker crashes.
- **Cloud and reliability** — Deploy a containerized API on AWS with Terraform, add OpenTelemetry traces and publish throughput, error rates and p95 latency under a reproducible workload.

</details>

### GitHub activity

<!-- building:start -->
<p><img src="./assets/pulse.svg" width="16" height="16" alt="" align="absmiddle" /> <strong>Currently building</strong> · <a href="https://github.com/MohitXCode/Dewdrop">Dewdrop</a> · <a href="https://github.com/MohitXCode/Dewdrop/commit/e5c743947da0de958ec6004fcb2e90e81c3e97b7" title="2026-12-22T21:35:48Z">Add dedicated Appearance -&gt; Background subpage…</a> · yesterday</p>
<!-- building:end -->

<p>
  <img src="./assets/streak.svg" width="640" alt="Total GitHub contributions, current streak and longest streak" /><br/>
  <img src="./assets/activity.svg" width="640" alt="Daily contributions over the past 30 days" />
</p>
