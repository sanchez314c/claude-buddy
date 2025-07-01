---
description: "Grok Video Director — LLM-directed multi-clip AI video generation with character continuity"
argument-hint: "<scene description> [--shots N] [--duration N] [--style 'style'] [--budget N]"
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Agent
model-invocable: false
---

# /video-director — LLM-Directed Video Generation Pipeline

Generate coherent multi-clip AI video from a scene description. An LLM Director writes every video prompt, a vision model verifies each frame for character drift, and FFmpeg stitches the result into a single continuous video.

**Pipeline location**: `~/Desktop/grok-video-api/`
**API key source**: `XAI_API_KEY` from `~/Desktop/Projects/betterclaw/.env`

---

## PHASE 1: SCENE REFINEMENT — Expand the User's Idea

The user's `$ARGUMENTS` may be a rough idea or a polished description. Your job is to refine it into a **director-grade scene description** that will produce visually compelling video.

### Scene Expansion Protocol

Take the user's input and enrich it:

#### 1. Narrative Arc
- Even 30-second videos need a beginning, middle, and end
- Identify the emotional beat: discovery, confrontation, wonder, humor, tension
- What changes between the first shot and the last?

#### 2. Character Definition
- Physical appearance: age, build, face, hair, skin, distinguishing marks
- Wardrobe: specific garments, colors, textures — the more specific, the more consistent
- Demeanor: body language, energy level, attitude
- The Director LLM will create a full Character Bible, but better input = better bible

#### 3. Visual Style
- Reference specific aesthetics: "Samurai Jack cel-shaded", "iPhone selfie cam", "Wes Anderson symmetrical", "Blade Runner neon noir"
- Camera language: handheld/steadicam, wide/close, tracking/static
- Lighting: natural, neon, golden hour, fluorescent, dramatic shadows
- Color palette: warm/cool, desaturated, monochrome with accent color

#### 4. Environment Progression
- Where does the scene take place? How does the setting change across shots?
- Environmental storytelling: what do the surroundings tell us?

### Shot Count Guidelines

| Scene Complexity | Recommended Shots | Duration | Est. Cost |
|-----------------|-------------------|----------|-----------|
| Simple (one location, one action) | 3-4 | 15-24s | $0.80-1.20 |
| Medium (location change, reveal) | 6-8 | 36-48s | $2.00-3.00 |
| Complex (full narrative arc) | 10-12 | 60-72s | $3.50-5.00 |

---

## PHASE 2: PARAMETER SELECTION

Parse `$ARGUMENTS` for explicit flags. Fill in defaults for anything not specified.

### Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `--shots` | 8 | Number of sequential clips |
| `--duration` | 6 | Seconds per clip (1-15) |
| `--drift` | 60 | Drift acceptance threshold (0-100). Lower = more permissive. Use 50-55 for stylized/animated, 65-75 for photorealistic |
| `--retries` | 2 | Max retries per shot on drift failure |
| `--style` | (from scene) | Visual style directive |
| `--budget` | 10.0 | Max spend in dollars |
| `--aspect` | 16:9 | Aspect ratio |
| `--output` | auto | Output directory |

### Style Presets

If the user references a common style, expand it:

- **"cinematic"** → `"cinematic film look, shallow depth of field, anamorphic lens flare, color graded, 2.39:1 widescreen feel, dramatic lighting"`
- **"anime"** → `"anime cel-shaded style, bold outlines, flat color fills, dramatic poses, dynamic camera angles, Studio Ghibli meets Samurai Jack"`
- **"documentary"** → `"handheld camera, natural lighting, slightly shaky, 16mm film grain, verite style, raw and authentic"`
- **"phone footage"** → `"iPhone selfie camera, vertical video feel, handheld shaky, slightly overexposed, casual and spontaneous, ring light reflection"`
- **"noir"** → `"black and white with high contrast, venetian blind shadows, smoke, fedora silhouettes, 1940s detective film"`
- **"horror"** → `"found footage aesthetic, night vision green tint, shaky unstable camera, lens distortion, VHS artifacts, low resolution"`
- **"music video"** → `"high fashion, dramatic slow motion, neon color washes, smoke machine atmosphere, beauty lighting, editorial"`

---

## PHASE 3: EXECUTION

### Pre-flight Checks

1. Verify XAI_API_KEY is available:
```bash
grep "^XAI_API_KEY" ~/Desktop/Projects/betterclaw/.env
```

2. Verify the pipeline tool exists:
```bash
ls ~/Desktop/grok-video-api/src/director.ts
```

3. Verify FFmpeg is installed:
```bash
ffmpeg -version 2>/dev/null | head -1
```

### Launch Command

```bash
cd ~/Desktop/grok-video-api && \
export XAI_API_KEY="$(grep '^XAI_API_KEY' ~/Desktop/Projects/betterclaw/.env | cut -d= -f2)" && \
npx tsx src/cli.ts director "<refined scene description>" \
  --shots <N> \
  --duration <N> \
  --drift <N> \
  --retries <N> \
  --budget <N> \
  --style "<expanded style directive>" \
  2>&1
```

Run this in background mode so you can monitor progress and report to the user.

### During Generation

Report progress to the user as shots complete:
- Which shot is generating
- Drift scores as they come in (and what they mean)
- Any retries triggered
- Running cost tally

### Cost Awareness

| Component | Cost |
|-----------|------|
| Director LLM (grok-4-1-fast) | ~$0.01-0.03 per run |
| Vision drift check | ~$0.01-0.03 per check |
| Video generation | $0.05/second ($0.30 for 6s clip) |
| Character ref image | $0.07 |
| **Typical 8-shot run** | **~$2.50** |
| **Worst case with retries** | **~$7.50** |

---

## PHASE 4: POST-PRODUCTION & DELIVERY

### Output Structure
```
output/director-{timestamp}/
  character-ref.jpg           # Character reference image
  character-bible.json        # Full character description
  director-report.json        # Complete pipeline metrics
  director-log.txt            # Human-readable Director decisions
  clips/clip-001.mp4 ...      # Accepted final clips
  frames/                     # Extracted last frames
  attempts/                   # All attempts including rejected
  {scene-name}-final.mp4      # Stitched final video
```

### After Completion

1. **Open the video** for the user:
```bash
vlc <path-to-final.mp4> 2>/dev/null &
```

2. **Report results** in a clear summary:
   - Shots completed / total
   - Retries triggered
   - Drift score range
   - Total cost
   - Total duration
   - Path to final video and all artifacts

3. **Show the character** the Director created:
   - Display the character bible (name, description, wardrobe)
   - Note any interesting Director decisions from the log

4. **Offer next steps**:
   - Re-run with different style
   - Extend with more shots
   - Adjust drift threshold if quality wasn't right
   - Run through Real Video Enhancer for upscaling

---

## TONE & APPROACH

- This is a creative tool. Match the user's energy — if they're excited about an idea, amplify it.
- Suggest visual improvements the user might not think of: camera angles, lighting, style references.
- Be honest about limitations: video gen can't do fine text, complex multi-character interactions, or specific celebrity likenesses.
- The Director LLM is the creative partner here — let it make interesting choices. The character bible and shot plan often surprise in good ways.

## EXAMPLES

### Simple:
```
/video-director a cat knocking things off a table --shots 4 --style "security camera footage"
```

### Medium:
```
/video-director a detective in a trench coat walks into a smoky jazz bar, sits at the bar, and gets handed a mysterious envelope --shots 6 --style noir
```

### Complex:
```
/video-director A lone samurai in white armor walks across a crimson Martian desert, discovers an alien temple, enters it, finds a glowing sword, and when he grabs it the temple awakens --shots 8 --budget 10 --style "Samurai Jack cel-shaded, Kurosawa meets Tartakovsky"
```

### Satirical:
```
/video-director A hyped tech bro named Dave shows off his AI setup in his RGB gaming bedroom, proudly displaying all his passwords in plain text and letting the AI control his entire life --shots 8 --style "YouTube tech review, webcam quality, 2am bedroom setup"
```

## ARGUMENTS

$ARGUMENTS
