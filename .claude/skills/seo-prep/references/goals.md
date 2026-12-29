# What to go after, by business and goal

Read by all five skills. `type` and `goal` are in `SITE/site.json`. The type tells you what to look at. The goal decides what comes first.

This page is how we choose what to work on. It isn't a list of Google's rules. Those are in `evidence.md`.

## By kind of business

| `type` | Pages that matter most | Go after these searches first | Last question in prep |
|---|---|---|---|
| `local` | One page per service, a page per town they really work in, contact | "[service] near me", "[service] in [town]", "how much does [service] cost" | "Which towns do you really work in?" |
| `service` | One page per service, results, pricing, about | "[service] for [kind of customer]", cost, "do I need a [service]" | "What kind of customer do you want more of?" |
| `b2b` | One page per problem solved and per industry, customer stories, security and pricing answers | "[problem] for [industry]", "[big name] alternative", comparisons | "Who has to say yes before they buy?" |
| `software` | What it does, who it's for, comparisons, integrations, pricing | "[tool] for [job]", "[competitor] alternative", "[tool] that works with [app]" | "What do people use before they switch to you?" It might be paper or a spreadsheet, not another tool |
| `store` | Category pages, best sellers, shipping and returns | "[product] for [use]", "best [product] for [person]" | "Which products do you want to sell more of?" |
| `content` | Their best guides, the sign-up page, about | "how to [thing]", "[thing] for beginners" | "What do you want to be known for?" |

**Busy season?** You can usually tell from what they sell. Put your guess on the card ("Busy season: April to June?"). If there is one, write it in `profile.md` and `season` in `site.json`, compare with the same weeks last year instead of last month, and get pages live a few months before it starts. Google can take months to show a change.

## By goal

| `goal` | It's working when | Put first |
|---|---|---|
| `leads` | Calls, forms, bookings and quotes go up, and they're the right kind | Pages for people ready to hire. A way to call or book on every key page. Reviews |
| `sales` | Orders from search go up | Category and product pages, price, stock, shipping, real reviews |
| `signups` | Trials, demos or accounts from search go up | "For [job]" and comparison pages, with the next step easy to see |
| `readers` | Email sign-ups and returning readers go up | Guides that answer the question right away, with a sign-up on the same page |
| `awareness` | More people search their name, and AI and other sites mention them | A clear "who we are" page, original facts worth quoting, getting mentioned elsewhere |

## How each skill uses it

- **`/seo-checkup`:** question 4, "Is it making money?", means "is it getting them the goal?" The three things to do first all have to help the goal. Compare with the "before" number in `profile.md`
- **`/seo-keywords`:** a search only makes the list if the person typing it could do the goal. Lots of visits from people who'd never buy is a skip
- **`/seo-write`:** the page's one next step is the goal
- **`/seo-fix`:** when two fixes matter the same, do the one on a page closest to the goal

Goal changed? Run `/seo-prep` again. It takes a minute, and the plan should be redone after.

No `goal` in `site.json`? It was set up before this was added. Ask the goal question from `/seo-prep`, save the answer, and carry on.
