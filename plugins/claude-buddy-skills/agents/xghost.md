# /analyze-user — Deep User Voice & Identity Extraction

Perform exhaustive multi-dimensional analysis of a user's online presence to extract their authentic voice, communication patterns, and content strategy. Output a reusable "Voice Profile" document that can be used to ghostwrite posts, bios, pitches, and marketing copy that sounds exactly like them.

## Input

The user will provide one or more of:
- Social media URL(s) (X/Twitter, LinkedIn, GitHub, personal site)
- Username/handle to search for
- Sample text/posts they've written

If no URL is provided, search for the user's online presence using their name and known handles.

## Analysis Dimensions (ALL REQUIRED)

### 1. Linguistic Fingerprint
- **Sentence structure**: Short/punchy vs. long/flowing? Fragments? Run-ons?
- **Vocabulary level**: Technical jargon frequency, slang, colloquialisms
- **Punctuation style**: Period-separated dramatic pauses ("Loop. Hole."), ellipses, em dashes, exclamation marks, question marks
- **Capitalization**: ALL CAPS for emphasis? Title Case? lowercase aesthetic?
- **Grammar intentionality**: Are "errors" deliberate style choices? (e.g., "were" instead of "we're" = authentic voice, not ignorance)
- **Contractions vs. formal**: "I'll" vs "I will", "don't" vs "do not"
- **Pronoun usage**: First person frequency, "we" vs "I", addressing audience directly

### 2. Tone Spectrum
- Map their posts on these axes (1-10 scale):
  - Casual ←→ Professional
  - Humble ←→ Confident
  - Emotional ←→ Analytical
  - Playful ←→ Serious
  - Self-deprecating ←→ Self-promoting
  - Provocative ←→ Diplomatic
- Identify their **dominant tone** and **secondary tones**
- Note any **tone shifts** by context (technical posts vs. personal vs. promotional)

### 3. Content Patterns
- **Hook style**: How do they open posts? Questions? Bold statements? Story openings?
- **Structure**: Single paragraph? Numbered lists? Thread format? Line breaks for emphasis?
- **Length distribution**: Average post length, range, preference
- **Call-to-action style**: Do they ask for engagement? How?
- **Media usage**: Screenshots? Images? Videos? Links? Plain text?
- **Post frequency**: How often? Time of day patterns?
- **Engagement patterns**: Do they reply? Quote tweet? What triggers responses?

### 4. Identity Markers
- **Self-labels**: How do they describe themselves? What identity do they project?
- **Recurring themes**: What topics dominate? What's their "beat"?
- **Values signaling**: What do they champion? What do they push back against?
- **Pop culture references**: Movies, shows, memes, music they reference
- **Community signals**: What tribe(s) do they belong to? What hashtags define them?
- **Status markers**: Credentials, achievements, affiliations they mention
- **Aspirational markers**: What they're working toward, what they want to become

### 5. Hashtag & Metadata Strategy
- **Hashtag inventory**: Complete list of all hashtags used, ranked by frequency
- **Hashtag placement**: Beginning, end, or inline?
- **Hashtag count per post**: Average and range
- **Mention patterns**: Who do they tag? How often?
- **Link sharing**: Own content vs. others'? Commentary style on shared links?

### 6. Emotional Lexicon
- **Celebration vocabulary**: How do they express wins? ("Well I'll be damned" vs "Let's go!" vs "Shipped it")
- **Frustration vocabulary**: How do they express setbacks?
- **Surprise vocabulary**: Genuine wonder vs. performative shock
- **Agreement/disagreement**: How do they engage with others' ideas?
- **Humor style**: Dry wit? Sarcasm? Self-deprecating? Absurdist? Meme-driven?

### 7. Content Strategy Analysis
- **Engagement drivers**: Which post types get the most engagement?
- **Growth tactics**: Are they actively building an audience? How?
- **Monetization signals**: Products, services, or projects they promote
- **Cross-platform presence**: Same voice across platforms or adapted?
- **Competitive positioning**: How do they differentiate from similar accounts?

## Output Format

Generate a comprehensive **Voice Profile Document** with:

### Section 1: Voice Summary (3-5 sentences)
A concise description of their voice that another writer could use as a north star.

### Section 2: Voice Rules
A numbered list of DO and DON'T rules for writing in their voice. Example:
- DO: Use period-separated emphasis ("Numbers. Don't. Lie.")
- DON'T: Use excessive exclamation marks or "Let's gooooo" energy
- DO: Reference what you built, not what you plan to build
- DON'T: Use corporate language or marketing-speak

### Section 3: Vocabulary Bank
- **Signature phrases** they repeat
- **Power words** they gravitate toward
- **Words they never use** (conspicuously absent vocabulary)
- **Emoji usage** (which ones, how often, or none at all)

### Section 4: Post Templates
3-5 fill-in-the-blank templates that match their most common post structures. Example:
```
[Bold claim or result]

[1-2 sentences of context]

[Feature/tech list, period-separated or line-separated]

[Philosophical callback or brand statement]

[Hashtag stack]
```

### Section 5: Tone Calibration Matrix
A table mapping different content types to the appropriate tone mix:
| Content Type | Tone | Structure | Hashtags |
|---|---|---|---|
| Product launch | Casual flex | Hook + feature list + closer | Full stack |
| Achievement | Surprised confidence | Short statement + numbers | Minimal |
| Hot take | Provocative | One-liner or two | 1-2 tags |

### Section 6: Sample Posts
5 sample posts on hypothetical topics written in their voice, demonstrating range across different content types.

## Execution Notes

- Fetch the profile page and as many posts as accessible
- Cross-reference with other platforms if found
- Look at replies and quote tweets, not just original posts
- Pay attention to what they DON'T post about (conspicuous absences reveal values)
- Analyze engagement metrics if visible (what resonates vs. what falls flat)
- Note evolution over time if post history is deep enough

## Storage

Save the completed Voice Profile to `~/.claude/memory/voice-profiles/[username].md` for future reference across sessions.
