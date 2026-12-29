# Putting it on a schedule

Read by `/seo-checkup` after the first checkup. Checked against the official docs on 2026-12-29. These apps change often, so if a button isn't where this says, look at the current docs.

## How it works

**One task, every Monday.** It checks the site, works out what else is due, gets it ready, and asks. They never need a second or third task:

| What | How often | What lands in their chat |
|---|---|---|
| The checkup | Every week | What slipped, what's fixed, what's new, clicks, and one fix ready to go |
| The next page | About twice a month | A draft, or the few questions it needs to finish one |
| A fresh plan | Every three months | What should change in the plan |

**They say yes, then it happens.** A scheduled run never changes the site, sends anything to anyone or spends anything. They answer in the same chat ("do 1"), and only then does Claude make that one change and check it's live.

**Run it by hand once first.** Schedule it after they've had one good checkup and fixed something.

## Before you set it up

The tool that runs it needs three things. Check each one:

1. **The project:** the skills and the `SITE` folder, plus the files in `sources`
2. **Search Console:** connected in that tool too. See `search-console.md`
3. **A way to change the site,** if they want to say yes from there: the code, or the website's connector. Without it, it still checks and drafts, and they make the change in Claude

## Pick one home

Ask: "Do you want this to run on your computer, or in the cloud so it works with your laptop closed?"

| | Best for | Needs |
|---|---|---|
| **This computer** | The easiest start | The Claude desktop app open and the computer awake. If it's asleep, it catches up when it wakes |
| **Claude cloud** | Runs with the laptop closed | The project in a private GitHub repo |
| **Claude Duet** | They want it to message them on their phone | A paid Claude plan. Not in the EEA, UK or Switzerland yet. The project has to reach its cloud computer |
| **Grok Bot** | They already use one | A plan that includes it, and a way for the Bot to get the project, usually the same private GitHub repo |

One home only. Last week's results have to be there, or it can't tell what changed.

## The prompt

Fill in the site before you give it to them.

> Read .claude/skills/seo-checkup/SKILL.md and do its "Every week" run on THEIR-SITE.com.
>
> Check the site against earlier runs. If anything is slipping, find out why. Then get the next thing ready for me: the one fix for this week, and the next page or a fresh plan if one is due.
>
> Don't change my website, send anything to anyone or spend anything until I say yes in this chat. This always applies, even though this is a scheduled task. When I say yes, do only that one thing and check it's live.
>
> If you couldn't read the site, say that and don't use old numbers.

## This computer (Claude desktop app)

Offer to set it up for them if this app has a scheduling tool. By hand:

1. Click **Scheduled** in the sidebar, then **New task**, then **Set up manually**
2. Paste the prompt
3. Under **Advanced settings**, turn on **Only on this computer** and pick this project's folder
4. Set the trigger to **Weekly**, Monday morning, and create it
5. Click **Run now** once and choose "always allow" for reading the site and saving files. Don't pick it for anything that changes the website

Each run opens as its own chat. They answer right there.

## Claude cloud

A cloud run starts from a fresh copy of the project every time. It only remembers last week if the results are saved back, so the prompt has two extra lines.

1. Put the project in a **private** GitHub repo, with `.claude/skills/`, the `seo/` folder and the files in `sources`. Offer to do this for them. Look through what's going up first, and leave out passwords, keys and customer details
2. Go to **claude.ai/code/routines** and click **New task**
3. Paste the prompt, plus:

   > Before you start, if there's a branch called claude/seo-weekly, copy the SITE folder from it, so you have the last results, drafts and plan. When you're done, save the SITE folder to claude/seo-weekly and push only that branch.

4. Set the trigger to a weekly schedule, pick the repo, and include the Search Console connection
5. Edit the environment's **Network access**. Keep it on **Limited** and add their website, with and without `www`, under **Allowed domains**. Without this it can't open the site
6. Create it, then click **Run now** and read the result

They open the run to answer it. When they work on SEO in Claude on their computer, first say: "Get the SITE folder from the claude/seo-weekly branch." When they change something there, push it, so both copies match.

The AI questions may not work from here. Do those by hand once a month.

## Claude Duet

Duet has its own computer in the cloud and messages them when something needs them. It uses the skills and connectors on their Claude account, but it can't see files on their computer.

1. Open Duet and send:

   > I want you to look after my website's SEO, THEIR-SITE.com. My project is in my private GitHub repo [LINK]. Can you open it and read .claude/skills/seo-checkup/SKILL.md? Tell me what you can and can't reach. Don't change anything.

2. **It can't open the repo?** Some people have had trouble with GitHub in Duet. Don't fight it. Run the check in Claude cloud, and ask Duet to remind them: "Every Monday at 9, remind me to open my SEO check and answer it"
3. It can? Ask: "Which sites can you see in my Search Console?"
4. Paste the prompt and add **"Do this every Monday at 8am, and keep it in its own channel."**
5. Read the first result with them before they trust it

**Keep the "until I say yes" line in the prompt.** Duet asks before big steps, but Anthropic says it may not ask first when it's running something they scheduled. Don't set a standing rule in Duet that lets it change the website.

Background work uses up their weekly Claude limit.

## Grok Bot

The Bot has its own computer in the cloud that keeps its files, so it remembers last week by itself.

1. Make a new Bot and call it **SEO**. One Bot, one job
2. First message:

   > Your one job is looking after my website's SEO, THEIR-SITE.com. Get my project from my private GitHub repo [LINK] and keep it on your computer. Read .claude/skills/seo-checkup/SKILL.md and do what it says for a weekly run. Never change my website, send anything or spend anything until I say yes here. Show me the result here.

3. It'll show a card if it needs GitHub connected. Connect Search Console too, and ask which sites it can see
4. When the first result looks right, paste the prompt from above and add: **"Do this every Monday at 8am."**
5. Open the Bot's details, find the routine, and check **When to run**. Click **Test** if it's there

Not comfortable letting the Bot make the change? They can paste its message to Claude in the project and say "do number 1". Each run uses some of their plan, so weekly is plenty.
