# Handing this to another Claude Code session

## On this machine

Nothing to do. A personal skill at `~/.claude/skills/paper-access/SKILL.md`
makes every Claude Code session on this account discover the tool when a paper
is needed, so a session should no longer conclude that a free-to-read paper is
inaccessible. To confirm it loaded, ask the session to run `/paper-access`, or
just ask it for a paper's full text.

## On another machine

1. Copy `paperget-1.0.zip` over and unzip it.
2. `powershell -ExecutionPolicy Bypass -File install.ps1` (or `./install.sh`).
3. Set `contact_email` in `config.json`.
4. Optional but recommended: copy `.claude/skills/paper-access/SKILL.md` into
   that machine's `~/.claude/skills/paper-access/`, and correct the paths in it,
   since they point at `<paperget>`.

The archive deliberately contains no `browser-profile`, no `library`, no `logs`
and no `config.json` — the profile holds live cookies and signed-in sessions, so
it must never be shared.

## Paste this into a session that is stuck on a paper

> There is a tool for this at `<paperget>` — use it instead of
> WebFetch or curl, which get 403 from publishers and from PubMed Central even
> for free-to-read papers.
>
> Run `<paperget>\paperget.cmd --unattended <doi|pmid|pmcid|url|title>`
> (`--unattended` matters: without it, it waits up to 150 s for a human to
> answer a bot challenge). It opens a visible Chrome window; that is expected.
> Expect 5–20 s per paper when an API can serve it, 60–150 s when the browser
> route is needed, so run it in the background for more than a couple.
>
> Read the result from
> `<paperget>\library\<author><year>-<title>/fulltext.txt`.
> `--dry-run` shows candidate locations without fetching, and `--json` gives
> every attempt and why it failed.
>
> Two traps. A PMC identifier does **not** mean the text is machine-retrievable:
> many PMC records sit outside Europe PMC's open-access subset, and NCBI's
> E-utilities then returns only front matter — abstract and references, no
> `<body>`. Do not report an abstract as full text. And if the tool reports a
> genuine paywall or an unsolved challenge, that is the answer: do not write a
> scraper, do not look for a mirror. Give the user the `next:` line it printed.

## What to tell the user when it genuinely cannot get a paper

In order of how often it works: `paperget --login <publisher url>` once, so the
Weizmann entitlement and any hand-cleared challenge cookie land in the profile;
then interlibrary loan; then emailing the author, who will usually send it.
