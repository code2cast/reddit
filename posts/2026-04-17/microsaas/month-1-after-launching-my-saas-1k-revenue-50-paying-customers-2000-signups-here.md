# Month 1 after launching my SaaS: $1k revenue, 50 paying customers, 2000 signups. Here's what worked.

- **Subreddit**: r/microsaas
- **Reddit**: https://www.reddit.com/r/microsaas/comments/1snatr4/month_1_after_launching_my_saas_1k_revenue_50/
- **Score**: 13 points
- **By**: u/funfunfunzig
- **Date**: 2026-04-16 17:45 UTC
- **Comments**: 15
- **Type**: image
- **Link**: https://i.redd.it/vij01j6ualvg1.png
- **Image**: https://i.redd.it/vij01j6ualvg1.png

---

We launched CheckVibe a month ago. It scans vibe-coded apps (stuff built fast with AI) for security issues like exposed API keys, leaking Supabase configs, and missing RLS policies.

Just hit $1k with 50 paying customers and 2000 signups. Sharing the real stuff because pre-launch posts like this kept me sane.

**What actually worked**

TikTok Slideshows. Didn't see this coming. A list of AI tools I use, no branding, looked like a random founder sharing a stack. One slideshow quietly drove signups for days. Free distribution that most SaaS founders completely ignore. In total we got over 1 Million views with 2 viral slideshows alone. We still post multiple times a day on different accounts. The slideshows are quick in the making and gaining us a huge number of paid subscribers and users.

Cold outreach where we scanned the prospect's app first and sent them the findings. Way better than "hey wanna try my thing." People pay attention when you show them their own leaking API key.

Also ditched the blurred-results paywall for one that shows how many critical issues we found but gates the details. Roughly tripled conversion.

**What nearly killed us**

Turned out mobile activation was at 9.5% vs 55% on desktop because our onboarding had too many steps on small screens. Fixing that was the biggest single unlock.

Also spent a week making decisions based on PostHog data that was only firing 9% of the time. Validate your tracking or you're just guessing with extra steps.

Still feels unreal. A month ago I was refreshing Stripe hoping for a single sale. Long way to go but these are good days!

If you've built something with Claude Code, Cursor, or any AI tool, there's a real chance you're leaking something you shouldn't be. Give [checkvibe.dev](http://checkvibe.dev/) a try, it takes 30 seconds and you'll sleep better tonight 🙂

---

## Comments

### noktigula (2 pts)

What differentiate you from a prompt to Claude "Role: senior OWASP engineer; Task: scan the codebase and identify potential security issues, leaked keys, etc"?

> **funfunfunzig** (0 pts): good question. A few things: first, we scan live URLs, not just code. so we're actually probing your deployed app the way an attacker would, not just reading your repo. second, we run 37 specialized scanners in parallel that are backend-aware (supabase, firebase, convex), so they know exactly what to look for in each stack. claude with a prompt will give you a generic checklist and miss a ton of stuff because it doesn't actually hit your endpoints or test your RLS policies live. third, we track findings over time so you can rescan after fixes and see what's resolved. try prompting claude to scan a live URL and you'll see the difference pretty fast, it can't actually reach out and test anything, it can only read code you paste in

---

### RepulsiveTourist8490 (1 pts)

I went through a super similar arc with a dev-y SaaS and the “scan first, then reach out” angle was the only cold that ever worked. I started sending 20–30 super-specific breakdowns a day and it felt slow at first, but those few “oh shit” replies turned into my best logos and case studies.



I also got burned by bad analytics like you did. I now treat instrumentation almost like tests: ship one event, manually trigger it, and verify counts before trusting any funnels or experiments.



On distribution, I had luck pairing “here’s what we found in the wild” posts with live teardown offers in comments. For staying on top of those “my AI app is leaking” threads, I bounced between F5Bot and Mention and then ended up on Pulse for Reddit after trying those plus a couple others because it actually caught the tiny, niche security posts right as they popped.



Keep leaning into mobile; my churn dropped a ton once I treated small screens as the default, not an afterthought.

---

### Infinite_Gur_7263 (1 pts)

Hey! Thank you for sharing. How did you catch the PostHog issue and sending analytics just 9% of time?

> **funfunfunzig** (0 pts): honestly by accident. the signup numbers in PostHog looked way off compared to what Supabase was showing. like we had way more users in the database than PostHog was reporting. dug into it and realized the tracking was firing client-side and most events were getting lost before they even sent. once we noticed the gap between the two sources it was obvious something was broken. always cross-check your analytics against your actual database, if the numbers don't match you have a tracking problem

---

### Large_Station2282 (1 pts)

that mobile activation stat is wild, like you built a whole thing but the onboarding was just broken for phones. the tiktok slideshow trick is so smart, just looking like a normal person sharing a list. showing someone their own leak is a brutal but effective way to get attention. congrats on the first month, that stripe refresh feeling is the worst.

---

### obolli (1 pts)

I'm roughly at the same point of revenue with the same number of signups at around 50k visits per month and that conversion is horrific. or at least I thought it would be much better than this. I guess it depends on your effort, but I think conversion must be much higher

---

### Snoo_30812 (1 pts)

Looks great!  I'm going to follow up on the free "finding" you provided!

  Noticed your subscription payment setup was in GBP £.  What are your thoughts in localizing that stuff?  I'm wrestling with that myself right now.  Also using Stripe.

> **funfunfunzig** (1 pts): It actually is localized we offer USD, EUR, CHF and GBP and we got payments in all different currencies.

---

### Large_Station2282 (1 pts)

that prompt is solid for creating a qa dataset, but man, doing that manually for all your notes and pdfs sounds like a nightmare. i got tired of that exact prep work.



i started using Reseek to just throw everything in one place, and its ai handles the tagging and search stuff automatically. it pulls text from images and pdfs for you, so you can actually find things later without all that manual structuring.



its free to try right now, and for me it basically replaced a bunch of separate apps for bookmarks and notes. the semantic search just works across everything you save.

---

### leighburke (1 pts)

Can you give more details about this?

Turned out mobile activation was at 9.5% vs 55% on desktop because our onboarding had too many steps on small screens. Fixing that was the biggest single unlock.

What did it look like before you fixed it, what was the updated mobile onboarding like?  And how did it improve on the 9.5%?

---

### Charming-Horror4114 (1 pts)

Impressive first month results! The cold outreach approach where you scan prospects' apps first is really smart. If you're doing email outreach, you might want to consider email verification to help those cold emails land in inboxes instead of bounce folders. Could help keep that growth momentum going!

---

### chipthedev (1 pts)

The scan first cold outreach angle is something I’ve been thinking about for my own GTM. Leading with value before the ask just makes sense

> **funfunfunzig** (3 pts): 100% flipping it from "hey check out my tool" to "hey I found this issue in your app" changed everything. people actually reply because you're helping them, not pitching them. definitely try it, the response rate is night and day

---
