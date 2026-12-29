# Claude SEO Skills

Get your website found on Google and in AI search. Claude does the work. You say yes or no.

These six skills look at your website, tell you the three things to do first, and help you do them. No SEO experience needed.

## Start here

Everything lives in a Claude Project and your own private GitHub repo. Nothing goes on your computer.

**You need:**

- A paid Claude plan
- A free [GitHub](https://github.com/signup) account
- A website, and a login that lets you change it
- [Google Search Console](https://search.google.com/search-console) set up for that website, and connected to Claude. It's free. Using another tool for your weekly check, like Claude Duet or Grok Bot? Connect it there too. Not connected yet? Start anyway, and Claude helps you with it during setup

**Optional:** [Firecrawl](https://www.firecrawl.dev). It shows how many people search for something and what your competitors show up for, so your plan is built on real numbers. It has a free plan. Everything works without it.

You don't need Ahrefs, Semrush or a DataForSEO account.

### 1. Make your private copy

**[Click here to make your copy](https://github.com/new?owner=@me&template_owner=TakeOff-Team&template_name=claude-seo-skills&name=my-website-seo&visibility=private)**. The page is already filled in. Check that it says **Private**, then click **Create repository**.

### 2. Make a Claude Project

1. Open [claude.ai/code](https://claude.ai/code), or the **Code** tab in the Claude desktop app
2. Click **Projects**, then **New project**. Call it **My Website**
3. Under **Context**, click **+** and add `my-website-seo`. The first time, Claude asks you to connect GitHub and choose which repos it can use
4. Is your website's code on GitHub too? Add that repo as well, so Claude can make the fixes
5. Click **Create project**

### 3. Paste this

Put your website at the end of the first line:

```
Get my website set up for SEO: https://your-website.com

The SEO skills are already in this project's GitHub repo. Do all of this in one thread and ask me your questions there.

1. Open .claude/skills/seo-prep/SKILL.md and follow it for my website. If I left the example address in, ask me for mine.
2. If this project isn't allowed to open my website yet, put up the card that allows it so I can say yes.
3. Save your work to the main branch of that same repo as you go, with no pull request, so my Monday check can see it. If my website's code is in this project too, never save it there.

Explain each step in plain words and ask me one question at a time. I'll answer with voice-to-text.
```

Claude opens a thread for it. **Click the thread and answer there.** Setup takes about 10 minutes, and nothing on your website changes.

<details>
<summary><b>Already have a project, or want it in a folder on your computer?</b></summary>

Paste this into your project, or open a folder in the **Code** tab of the Claude desktop app and paste it there:

```
Add the SEO skills to this project and get my website set up: https://your-website.com

1. Download https://raw.githubusercontent.com/TakeOff-Team/claude-seo-skills/main/install.py into a temporary folder. Read it so you know what it does, then run it with --download from this project's main folder. If this computer doesn't have Python 3.8 or newer, help me install it first.
2. Don't make me restart. Open .claude/skills/seo-prep/SKILL.md and follow it for my website. If I left the example address in, ask me for mine.

Explain each step in plain words and ask me one question at a time. I'll answer with voice-to-text.
```

Claude reads what you've already told it, so it asks you less.
</details>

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

**After that, it's one Monday task.** Say **"run my SEO checkup every Monday."** It runs with Claude Scheduled Tasks, so your laptop can be closed. It checks your site, finds out if anything is slipping, gets one fix ready and asks you. About twice a month it drafts your next page. Every three months it brings you a fresh plan.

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
| Claude doesn't know `/seo-prep` | Say "open .claude/skills/seo-prep/SKILL.md and follow it." The command works in your next thread |
| You don't see **Projects** in Claude | It's new, so it might not be on for your account yet. Use the folder on your computer, above |
| Your repo isn't in the list | Claude needs permission for it. Open [GitHub's app settings](https://github.com/settings/installations), pick **Claude**, and add the repo |
| Claude can't open your website | It needs your okay first. Say "put up the card that lets you open my website" |
| Claude went quiet | It's probably waiting in the thread. Open the thread and answer there |
| Claude asks for Python | Only on your own computer. It's a free program the checkup needs. Say "help me install it" |
| Claude asks if it can run something | It's asking before it looks at your site or saves a file. Read it, then allow it |
| Your site won't let the checker in | Your site's security is turning it away. Claude reads your main pages another way |
| You want the newest version | Paste the message under "Already have a project". Your old copy is kept |

## What it won't do

Change your site without a yes. Make up reviews, prices or facts. Promise you a ranking. Nobody honest can.

## Where the ideas come from

The four questions the checkup asks come from [Neil Patel's video](https://www.youtube.com/watch?v=lz7U10yRx-Y). The rules under them were checked against Google's own docs and published tests, all listed in `.claude/skills/seo-prep/references/evidence.md`. The agent score uses [Is Agentic](https://is-agentic.com), a free tool from Vercel.

Free to use and share. MIT license.
