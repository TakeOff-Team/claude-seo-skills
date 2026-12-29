# Real search numbers (optional)

Search Console shows the searches a site **already shows up for**. It can't show:

- How many people search for something each month
- Searches the site doesn't show up for yet
- What a competitor's site shows up for

That takes a search data tool. It makes the plan better, and it's never required. No tool? Do the plan without numbers and say so.

## Which tool

Look for these in this session, then in Composio. Use the first one that works and don't list the others.

1. **DataForSEO, connected directly.** Use it if they already have it
2. **Firecrawl.** The one to suggest if they have nothing. It has DataForSEO's numbers built in, reads web pages too, and has a free plan
3. **Something they already pay for,** like Ahrefs or Semrush. A connection or an export both work

## Offer it once

Only when you're making a plan and nothing's connected:

> "I can do this with what Google already shows us. If you want, I can also see how many people search for each thing every month. That takes a free Firecrawl account and about two minutes. Want it, or keep going without?"

No, not now, or no answer? Carry on, and don't ask again on this plan. Put "Search numbers (optional)" under "Still need" in `profile.md`.

**Connecting Firecrawl,** one step per message:

1. In Claude, open **Customize > Connectors** and search for **Firecrawl**
2. Click **Connect**, make a free account or sign in, and approve it
3. Ask Claude: "Can you see Firecrawl's DataForSEO tools?"

Not in the list? Add a custom connector with `https://mcp.firecrawl.dev/v2/mcp-oauth`.

If Firecrawl says the account needs its data library turned on, or terms accepted, give them the link it shows. They read it and decide. Never accept terms for them. Still not working after one try? Go on without it.

## What to look up

With Firecrawl, use its library tools with the provider `dataforseo`. Read the tool's own instructions first, since names and prices change.

| Want to know | Look up | Listed price, December 2026 |
|---|---|---|
| How many people search each phrase | `keywords/search-volume`, all phrases in one call, up to 1,000 | 80 credits |
| Other ways people say it | `keywords/suggestions`, one main service at a time | about 27 credits |
| What a competitor shows up for | `domains/ranked-keywords`, their address without `https://` or `www` | about 22 credits |

A normal plan is one or two number checks, two suggestions and two competitors: around 200 to 260 credits. Firecrawl's free plan has 1,000 a month.

**Before you spend anything,** check the live price and ask once for the whole batch: "This uses about 200 of your 1,000 free credits. OK?" Going over? Do fewer lookups. Nobody needs to buy more for this. A scheduled run never spends. It uses the last saved numbers and says how old they are.

**Send only** search phrases, a place and competitor addresses. Never customer names or anything from Search Console.

**Don't** use it to look up live Google results or to check their rank. Search Console does that.

## Use the right place

For a `local` business, ask for numbers in **their town or area**, not the whole country. The place looks like `Grand Rapids,Michigan,United States`. The winner often changes: a phrase can be huge across the country and tiny in town, while another way of saying it wins locally.

Selling everywhere? Use their country.

## Reading the numbers

- They're Google's rounded monthly averages. Say "about 40 a month," never an exact count
- **Blank means too few to measure, or Google won't say.** It doesn't mean zero. A new-town page can still be worth it if people there buy
- Close wordings often share one number. Don't add them up
- Small can be great. Twenty people a month who want to hire somebody beats 5,000 who are curious
- Don't show a difficulty score. Look at who's winning instead
- A competitor's list is an estimate. Use it for ideas, and skip their brand name

## Save them

Put them in `SITE/search-numbers.csv` so nobody pays twice: `search,place,a_month,source,date`. Leave `a_month` empty when it's blank. Numbers under three months old are fine to use again.
