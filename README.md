# Claude SEO Skills

Get your website found on Google and in AI search. Claude does the work. You say yes or no.

These six skills look at your website, tell you the three things to do first, and help you do them. No SEO experience needed.

## Start here

**You need:**

- The Claude desktop app with a paid plan
- A website, and a login that lets you change it
- [Google Search Console](https://search.google.com/search-console) set up for that website, and connected to Claude. It's free. Using another tool for your weekly check, like Claude Duet or Grok Bot? Connect it there too. Not connected yet? Start anyway, and Claude helps you with it during setup

**Optional:** [Firecrawl](https://www.firecrawl.dev). It shows how many people search for something and what your competitors show up for, so your plan is built on real numbers. It has a free plan. Everything works without it.

You don't need Ahrefs, Semrush or a DataForSEO account.

1. Make a new folder on your computer for your business. Call it anything
2. Open the Claude desktop app, go to the **Code** tab and pick that folder
3. Paste this in, with your website at the end of the first line:

```
Install the SEO skills from https://github.com/TakeOff-Team/claude-seo-skills into this project and get my website set up: https://your-website.com

1. Download https://github.com/TakeOff-Team/claude-seo-skills/archive/refs/heads/main.zip into a temporary folder and unzip it there.
2. Read install.py so you know what it does, then run it from this project's folder. If this computer doesn't have Python 3.8 or newer, help me install it first.
3. Don't make me restart. Open .claude/skills/seo-prep/SKILL.md and follow it for my website. If I left the example address in, ask me for mine.

Explain each step in plain words and ask me one question at a time. I'll answer with voice-to-text.
```

Already have a Claude project that knows your business? Paste it there instead. Claude reads what you've already told it, so it asks you less.

Setup takes about 10 minutes. Nothing on your website changes.

## The skills

| Skill | Use it when | Changes your site? |
|---|---|---|
| `/seo-prep` | First time, or something about your business changed | No |
| `/seo-checkup` | You want to know where you stand and what to do first | No |
| `/seo-fix` | The checkup found something | Yes, after your yes |
| `/seo-keywords` | You want to know which searches to go after | No |
| `/seo-write` | A page needs to be better, or doesn't exist yet | Yes, after your yes |
| `/seo-agent-score` | You're curious how easily AI assistants can use your site | No |

Can't remember which one? Say **"help me with my SEO"** and Claude picks the next step.

## How it goes

**Once:** `/seo-prep`, then `/seo-checkup`, then `/seo-fix`, then `/seo-keywords`, then `/seo-write`. Each one offers the next, so you mostly say yes.

**After that, it's one Monday task.** Say **"run my SEO checkup every Monday."** It checks your site, finds out if anything is slipping, gets one fix ready and asks you. About twice a month it drafts your next page. Every three months it brings you a fresh plan.

Nothing on your site changes until you say yes.

## Will it work with my website?

| Your website | How it goes |
|---|---|
| Built with Claude Code, or on GitHub | Smoothest. Claude makes the change and checks it's live |
| WordPress, Webflow, Wix or Framer | Good. Connect it to Claude, or Claude walks you through each change |
| Shopify, GoHighLevel, Squarespace and others | Works by hand. Claude writes it, you paste it in |
| An agency runs it | You can still get the checkup and the plan. For fixes, get your own login or send them the changes |

## If you get stuck

| What you see | What to do |
|---|---|
| Claude doesn't know `/seo-prep` | Say "open .claude/skills/seo-prep/SKILL.md and follow it." Next time you open the folder, the command works |
| Claude asks for Python | It's a free program the checkup needs. Say "help me install it" |
| Claude asks if it can run something | It's asking before it looks at your site or saves a file. Read it, then allow it |
| The folder looks empty | The skills live in a hidden folder called `.claude`. They're there |
| Your site won't let the checker in | Your site's security is turning it away. Claude reads your main pages another way |
| You want the newest version | Paste the same message again. Your old copy is kept |

## What it won't do

Change your site without a yes. Make up reviews, prices or facts. Promise you a ranking. Nobody honest can.

## Where the ideas come from

The four questions the checkup asks come from [Neil Patel's video](https://www.youtube.com/watch?v=lz7U10yRx-Y). The rules under them were checked against Google's own docs and published tests, all listed in `skills/seo-prep/references/evidence.md`. The agent score uses [Is Agentic](https://is-agentic.com), a free tool from Vercel.

Free to use and share. MIT license.
