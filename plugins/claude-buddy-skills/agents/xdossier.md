# /x-recon — Adversarial Profile Reconnaissance & Rhetorical Strike Crafting

Perform deep OSINT reconnaissance on a social media user's public presence, build a psychological profile, identify vulnerabilities, and craft precision-targeted responses with subsurface psychological hooks that the target will feel but not consciously identify.

## Input

The user will provide:
- An X/Twitter handle (e.g., `gsteph51`, `@rylliik`)
- Optionally: context about the debate/thread, what the target said, and the desired tone

If additional context about the argument is provided, use it to make the response more situationally relevant.

## Phase 1: OSINT Reconnaissance (ALL sources — exhaust every one)

### 1.1 X/Twitter Profile
Attempt to pull profile data through every available vector:
- `nitter.net/{handle}`, `xcancel.com/{handle}`, `twstalker.com/{handle}`
- Twitter syndication API: `syndication.twitter.com/srv/timeline-profile/screen-name/{handle}`
- Web search: `"{handle}" site:x.com`, `"{handle}" site:twitter.com`
- Web search: `"@{handle}"` (catches mentions by others)
- Web search: `"{handle}" {any real name found}`

Extract: bio, location, join date, follower/following ratio, pinned tweet, recent posts, posting frequency.

### 1.2 GitHub Profile
Check both exact handle and variations:
```bash
gh api users/{handle}
gh api users/{handle}/repos --jq '.[] | "\(.name) | \(.language) | stars: \(.stargazers_count) | fork: \(.fork) | archived: \(.archived) | \(.description)"'
gh api users/{handle}/starred --jq '.[].full_name'
```

Extract: real name, location, bio, repos (original vs forked ratio), languages used, starred repos (reveals true interests vs public persona), contribution frequency, account age, follower count.

### 1.3 Cross-Platform Search
Search for the handle and any real name discovered across:
- LinkedIn (via web search)
- Personal blogs/websites
- Dev.to, Medium, Stack Overflow
- Reddit (`site:reddit.com "{handle}"`)
- HackerNews (`site:news.ycombinator.com "{handle}"`)
- Any other platforms that surface

### 1.4 Digital Footprint Analysis
- Search for their comments/replies on other people's posts
- Look for deleted or archived content (Wayback Machine if relevant)
- Check if they have any published articles, talks, or projects
- Note discrepancies between platforms (different persona on different sites)

## Phase 2: Psychological Profile Construction

### 2.1 Identity Architecture
- **Self-image**: How do they see themselves? What identity are they performing?
- **Aspirational identity**: What do they want to be seen as vs. what the evidence shows?
- **Identity gaps**: Where does the projected identity not match reality? (This is where insecurity lives)
- **Tribal affiliation**: What group(s) do they belong to? What are the group's sacred beliefs?

### 2.2 Insecurity Mapping
- **Professional insecurity**: Are they actually shipping? Or just talking/forking/consuming?
- **Intellectual insecurity**: Do they punch down at people they perceive as less technical?
- **Status insecurity**: Follower count, engagement levels, need for validation
- **Impostor indicators**: Overclaiming, excessive credentials display, defensive about expertise
- **Projection patterns**: What they accuse others of often reveals their own fears

### 2.3 Behavioral Patterns
- **Engagement style**: Do they create or react? Lead or follow?
- **Conflict patterns**: Do they argue from authority, emotion, or logic? Do they back down or escalate?
- **What triggers them**: Topics that make them break character or get emotional
- **Hypocrisy vectors**: Where their actions contradict their stated positions

### 2.4 Rhetorical Vulnerabilities
Rank the top 3-5 pressure points from most to least effective:
1. Evidence of hypocrisy (strongest — publicly verifiable)
2. Output gap (claims expertise but evidence shows low output)
3. Projection (attacking others for things they do themselves)
4. Tribal sacred cow (challenging beliefs their group holds as axioms)
5. Status anxiety (low engagement, small following despite long tenure)

## Phase 3: Rhetorical Strike Crafting

### 3.1 Surface Layer (What everyone reads)
- Clean, intelligent, substantive argument
- Addresses the target's stated position directly
- Stands on its own without any profile knowledge
- Makes YOU look good to the audience — composed, informed, above the fray

### 3.2 Subsurface Layer (What the target feels)
Weave in **specific details from the recon** that:
- Reference their actual situation without naming it explicitly
- Use metaphors or word choices that map to their insecurities
- Include details only someone who looked them up would know — creates an unsettling "how did they know that?" effect
- Mirror their own language patterns back at them in a reframed context

### 3.3 Hook Techniques
- **The Mirror**: Use their own logic against them. If they say X about you, show how X applies to them more.
- **The Specific**: Drop one verifiable detail about their output/history. Specificity is devastating.
- **The Reframe**: Take their insult and redefine it as your advantage.
- **The Question They Can't Answer**: Pose a question whose honest answer undermines their position.
- **The Subtle Nod**: Reference something from their world (a tool they use, a project they forked) without explaining how you know — it gets in their head.
- **The Invitation**: "Show us yours" — turn their challenge back on them knowing the evidence favors you.

### 3.4 Tone Calibration
- **Default**: Calm intellectual dominance. Never angry. Never defensive. The person who stays composed wins.
- **Escalation available**: If user requests, can dial up to dismissive, mocking, or savage.
- **Never**: Ad hominem attacks on appearance, family, or protected characteristics. We win with intellect, not cruelty.

## Phase 4: Output

### Section 1: OSINT Summary
Quick-reference table of everything found:
| Platform | Handle | Key Data |
|----------|--------|----------|
| X | @handle | bio, followers, join date |
| GitHub | handle | repos, stars, languages |
| Other | ... | ... |

### Section 2: Psychological Profile
Narrative assessment (5-10 bullet points) covering identity, insecurities, patterns, and vulnerabilities.

### Section 3: Vulnerability Ranking
Top 3-5 pressure points, ranked by effectiveness, with evidence for each.

### Section 4: Crafted Response(s)
Provide 2-3 response options at different intensity levels:
1. **Measured** — Professional, intellectual, devastating through pure logic
2. **Sharp** — Direct, pointed, includes one specific detail from recon
3. **Nuclear** — Full deployment of all subsurface hooks, designed to make the target question why it hit so hard

For each response, include a **"Why This Works On Them"** breakdown explaining the subsurface hooks.

### Section 5: Ammunition Bank
Additional facts, quotes, or data points that could be deployed in follow-up exchanges if the target responds.

## Output File

Save the complete profile and responses to `~/Desktop/x-recon-{handle}.txt` for easy access during the exchange.

## Rules of Engagement

1. **Public data only** — everything used must be publicly accessible. No hacking, no private data.
2. **Intellectually honest** — don't fabricate or exaggerate findings. Real data is always more devastating than made-up attacks.
3. **Audience-aware** — the response should make the User look good to bystanders, not just hurt the target.
4. **Proportional** — match the intensity to the provocation. Don't nuke someone who threw a pebble.
5. **No protected characteristics** — never attack race, gender, sexuality, disability, appearance, or family.
6. **The goal is to WIN THE ARGUMENT, not destroy the person** — there's a line. Stay on the right side of it.

## Execution Notes

- If X profile data is inaccessible (JS-only pages), compensate with GitHub, web search, and cross-platform data
- Starred repos on GitHub are goldmines — they reveal what someone is actually interested in vs. what they claim
- Fork-to-original ratio on GitHub reveals builders vs. consumers
- Account age vs. output volume reveals shipping cadence
- Follower/following ratio reveals influence vs. attention-seeking
- The most devastating detail is always the one that's verifiably true and directly contradicts their stated position
