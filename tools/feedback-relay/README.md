# Feedback relay

The site's **Feedback** link posts here, and this Cloudflare Worker files the feedback as a GitHub issue. Visitors need no GitHub account, and nothing about them is passed on.

Filing an issue takes a GitHub token, and anything in the site's own code is public, so the token lives here as a secret. Until it is set, or if the relay is down, the site offers visitors a pre-filled GitHub form instead.

## Setup

1. On GitHub, make a [fine-grained token](https://github.com/settings/personal-access-tokens/new). Choose **Only select repositories** and pick `dominion-cars`. Under **Permissions**, add **Issues: Read and write** and nothing else.
2. In this folder, run `npx wrangler deploy`.
3. Run `npx wrangler secret put GITHUB_TOKEN` and paste the token when asked.

If the Worker's address changes, update `ENDPOINT` in `js/feedback.js`.

When the token expires, make a new one and repeat step 3.

## Limits

- Only https://lookforthe2.ca may post. If the address changes, update `ORIGIN` in `worker.mjs` and deploy again. A copy opened from disk shows the GitHub link.
- At most 20 issues an hour from all visitors together.
- A hidden field catches simple robots.
- Visitor text goes in a code block, so it can't mention people, link issues or show pictures.
- To stop all feedback, delete the token on GitHub.
