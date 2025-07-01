# /generate — AI Image Generation Pipeline

Take the user's prompt (passed as $ARGUMENTS or from conversation context), expand and refine it to maximum photographic/artistic fidelity, then generate the image via ComfyUI's API. Default output: `~/Desktop/`.

---

## PHASE 1: PROMPT ENGINEERING — Expand & Refine

The user's raw prompt is a starting point. Your job is to transform it into a **cinema-grade image prompt** by layering in professional photography and art direction knowledge. Think like a director of photography combined with a concept artist.

### Prompt Expansion Protocol

Take the user's input and enrich it with ALL of the following layers where applicable:

#### 1. Subject & Composition
- Clarify the subject (person, scene, object, abstract)
- Define framing: extreme close-up, close-up, medium shot, full body, wide shot, extreme wide, bird's eye, worm's eye, Dutch angle, over-the-shoulder
- Rule of thirds placement, golden ratio, leading lines, symmetry, asymmetry
- Negative space, depth of field planes (foreground/midground/background)

#### 2. Camera & Lens Simulation
Match the look to what a real camera would produce:

| Look | Camera + Lens | Prompt Keywords |
|------|--------------|-----------------|
| Cinematic portrait | Sony A7IV + 85mm f/1.4 | shallow depth of field, creamy bokeh, subject isolation |
| Epic landscape | Phase One IQ4 + 35mm | tack sharp, infinite depth of field, medium format look |
| Street photography | Leica M11 + 35mm Summilux | natural grain, candid feel, zone focus |
| Fashion editorial | Hasselblad X2D + 90mm | medium format, skin detail, tonal richness |
| Product shot | Canon R5 + 100mm macro | studio lighting, infinite detail, clean background |
| Vintage film | Contax T2 / Portra 400 | film grain, warm tones, halation |
| Documentary | Canon C70 + 24-70mm | natural light, handheld feel, photojournalistic |
| Drone/aerial | DJI Mavic 3 | wide angle, top-down, dramatic perspective |
| Anamorphic cinema | Arri Alexa + Cooke Anamorphic | 2.39:1, horizontal lens flares, oval bokeh |

#### 3. Lighting Direction
- **Natural**: golden hour, blue hour, overcast diffusion, harsh midday, dappled forest light, moonlight
- **Studio**: Rembrandt lighting, butterfly/Paramount lighting, split lighting, rim light, clamshell, broad/short lighting
- **Practical**: neon signs, screen glow, candle light, streetlamps, car headlights
- **Cinematic**: motivated lighting, volumetric fog, god rays, lens flare, chiaroscuro
- **Color temperature**: warm (3200K tungsten), cool (5600K daylight), mixed (neon + daylight)

#### 4. Color Grading & LUT Simulation
Apply the look of famous color grades:

| Style | Keywords to Include |
|-------|-------------------|
| Teal & Orange | blockbuster color grading, complementary teal shadows and orange highlights |
| Kodak Portra 400 | warm skin tones, lifted blacks, subtle grain, nostalgic film look |
| Fuji Pro 400H | pastel tones, green-shifted shadows, soft highlights |
| Kodak Ektar 100 | saturated colors, deep blues, vivid reds, fine grain |
| CineStill 800T | tungsten-balanced, red halation around highlights, cinematic night look |
| Kodak Vision3 500T | motion picture film stock, rich shadows, natural skin tones |
| ACES Filmic | high dynamic range, natural rolloff in highlights, cinematic tonemap |
| Bleach Bypass | desaturated, high contrast, silver retention look |
| Cross-processed | shifted colors, unexpected color casts, experimental |
| LOG/Flat | flat profile for maximum dynamic range, muted, ready for grading |
| Michael Mann | blue-heavy night scenes, digital heat signature look |
| Wes Anderson | symmetrical, pastel palette, storybook quality |
| David Fincher | green-yellow undertones, dark, clinical |
| Roger Deakins | naturalistic, motivated light, subtle color |
| Emmanuel Lubezki | natural light, wide angle, long takes feel, ethereal |

#### 5. Art Style Keywords (for non-photographic)
- Illustration: concept art, digital painting, matte painting, watercolor, ink wash, pen and ink
- Animation: cel-shaded, anime style, Pixar/Disney 3D, Adult Swim, Cartoon Network, Studio Ghibli
- Fine art: oil painting, impressionist, Art Nouveau, Art Deco, Baroque, Renaissance
- Digital: vaporwave, synthwave, cyberpunk, solarpunk, dark fantasy, sci-fi concept art
- Rendering: octane render, unreal engine 5, ray tracing, physically based rendering

#### 6. Technical Quality Boosters
Always append these to photorealistic prompts:
- `sharp focus, high resolution, highly detailed, professional photography`
- `8K, UHD` (use sparingly — can over-sharpen)
- For portraits: `skin texture, pores, catch light in eyes, natural skin imperfections`
- For landscapes: `atmospheric perspective, tonal depth, micro-contrast`

### Prompt Construction Template

```
[SUBJECT AND ACTION], [COMPOSITION/FRAMING], [CAMERA/LENS SIMULATION], [LIGHTING SETUP], [COLOR GRADE/LUT], [ENVIRONMENT/BACKGROUND], [MOOD/ATMOSPHERE], [TECHNICAL QUALITY]
```

**Example Expansion:**
- User says: "a woman in a coffee shop"
- You generate: "A young woman sitting at a weathered wooden table in a cozy artisan coffee shop, medium shot, shot on Sony A7IV with 85mm f/1.4 lens, shallow depth of field with creamy bokeh, warm tungsten practical lighting from Edison bulbs overhead mixed with soft window light, Kodak Portra 400 color grading with warm skin tones and lifted blacks, steam rising from a ceramic latte cup in foreground, exposed brick walls and hanging plants in soft background blur, intimate and contemplative mood, sharp focus on subject's eyes, natural skin texture, highly detailed, professional portrait photography"

---

## PHASE 2: GENERATION PARAMETERS

### Aspect Ratio Presets

| Name | Dimensions | Use Case |
|------|-----------|----------|
| Square | 1024x1024 | Portraits, icons, social media |
| 16:9 Wide | 1344x768 | Cinematic, desktop wallpaper, YouTube thumbnails |
| 9:16 Tall | 768x1344 | Phone wallpaper, stories, vertical portraits |
| 3:2 Photo | 1216x832 | Traditional photo format |
| 2:3 Portrait | 832x1216 | Portrait orientation photo |
| 21:9 Ultrawide | 1536x640 | Cinematic ultrawide, banner |
| 4:3 Classic | 1152x896 | Classic display format |
| 1:1 Large | 1280x1280 | High-res square (more VRAM) |

**Default**: Infer from content. Portraits → 3:2 or square. Landscapes/cinematic → 16:9. Phone content → 9:16.

### Sampling Configuration

| Parameter | Default | Range | Notes |
|-----------|---------|-------|-------|
| Steps | 20 | 15-30 | 20 is sweet spot. 25+ for complex scenes. |
| CFG | 1.0 | 1.0 | Flux uses guidance embedding, NOT cfg scale. Always 1.0. |
| Sampler | euler | euler, dpmpp_2m | euler is fastest and best for Flux |
| Scheduler | simple | simple, normal, beta | simple for Flux |
| Denoise | 1.0 | 0.0-1.0 | Always 1.0 for txt2img |
| Seed | random | any int | Use fixed seed for variations of same composition |

### LoRA: Uncensored Mode
- **When to apply**: User requests NSFW, mature content, or uncensored output
- **LoRA file**: `flux_uncensored.safetensors`
- **Strength**: model=0.8, clip=0.8 (default). Increase to 1.0 for stronger effect.
- **Wiring**: Insert LoraLoader between UnetLoaderGGUF/DualCLIPLoader and KSampler

---

## PHASE 3: EXECUTION — ComfyUI API Pipeline

### Prerequisites Check
```bash
# Verify ComfyUI is running
curl -s http://127.0.0.1:8188/system_stats > /dev/null 2>&1
```

If not running, start it:
```bash
cd /home/user/RAID/Installed/comfyui-engine && ~/miniconda3/envs/comfyui/bin/python main.py --listen 127.0.0.1 --port 8188 --cuda-device 0 > /tmp/comfyui.log 2>&1 &
```
Wait for health check on `/system_stats` (poll every 2s, 120s timeout).

### API Workflow Template (GGUF)

```python
import json, urllib.request, urllib.parse, time, os, uuid

server = "http://127.0.0.1:8188"
client_id = str(uuid.uuid4())
output_dir = os.path.expanduser("~/Desktop")  # DEFAULT OUTPUT LOCATION

workflow = {
    "1": {
        "class_type": "UnetLoaderGGUF",
        "inputs": {"unet_name": "flux1-dev-Q4_0.gguf"}
    },
    "2": {
        "class_type": "DualCLIPLoader",
        "inputs": {
            "clip_name1": "clip_l.safetensors",
            "clip_name2": "t5xxl_fp8_e4m3fn.safetensors",
            "type": "flux"
        }
    },
    "3": {
        "class_type": "VAELoader",
        "inputs": {"vae_name": "ae.safetensors"}
    },
    "4": {
        "class_type": "CLIPTextEncode",
        "inputs": {"text": EXPANDED_PROMPT, "clip": ["2", 0]}
    },
    "5": {
        "class_type": "CLIPTextEncode",
        "inputs": {"text": "", "clip": ["2", 0]}
    },
    "6": {
        "class_type": "EmptyLatentImage",
        "inputs": {"width": WIDTH, "height": HEIGHT, "batch_size": 1}
    },
    "7": {
        "class_type": "KSampler",
        "inputs": {
            "model": ["1", 0],
            "positive": ["4", 0],
            "negative": ["5", 0],
            "latent_image": ["6", 0],
            "seed": SEED,
            "steps": STEPS,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "simple",
            "denoise": 1.0
        }
    },
    "8": {
        "class_type": "VAEDecode",
        "inputs": {"samples": ["7", 0], "vae": ["3", 0]}
    },
    "9": {
        "class_type": "SaveImage",
        "inputs": {"images": ["8", 0], "filename_prefix": "comfyui"}
    }
}

# If using uncensored LoRA, insert node "10" (LoraLoader) and rewire:
# workflow["10"] = {"class_type": "LoraLoader", "inputs": {
#     "model": ["1", 0], "clip": ["2", 0],
#     "lora_name": "flux_uncensored.safetensors",
#     "strength_model": 0.8, "strength_clip": 0.8
# }}
# Then rewire: node 7 model -> ["10", 0], node 4/5 clip -> ["10", 1]
```

### Queue & Poll Pattern

```python
# Queue
payload = json.dumps({"prompt": workflow, "client_id": client_id}).encode()
req = urllib.request.Request(f"{server}/prompt", data=payload,
                             headers={"Content-Type": "application/json"})
resp = json.loads(urllib.request.urlopen(req).read())
prompt_id = resp["prompt_id"]

# Poll history until complete
for _ in range(300):
    time.sleep(2)
    history = json.loads(urllib.request.urlopen(f"{server}/history/{prompt_id}").read())
    if prompt_id in history:
        status = history[prompt_id].get("status", {})
        outputs = history[prompt_id].get("outputs", {})

        if status.get("status_str") == "error":
            # Extract and report error
            break

        if outputs:
            # Download image from /view endpoint
            for node_id, node_output in outputs.items():
                if "images" in node_output:
                    for img in node_output["images"]:
                        params = urllib.parse.urlencode({
                            "filename": img["filename"],
                            "subfolder": img.get("subfolder", ""),
                            "type": img.get("type", "output")
                        })
                        img_data = urllib.request.urlopen(f"{server}/view?{params}").read()
                        # Save to output_dir
            break
```

### File Naming Convention
```
comfyui_{descriptive_slug}_{YYYYMMDD_HHMMSS}.png
```
Example: `comfyui_cyberpunk_city_20260224_210303.png`

---

## PHASE 4: POST-GENERATION

1. **Save image** to `~/Desktop/` (default) or user-specified location
2. **Analyze the result** using Z.AI Vision MCP (`mcp__zai-mcp-server__analyze_image`)
3. **Report to user**: file path, dimensions, generation time, quality assessment
4. **Offer variations**: "Want me to adjust the lighting?", "Different seed?", "Change aspect ratio?"

### If the result is poor:
- Refine the prompt (more specific descriptors, different camera/lighting)
- Try a different seed
- Increase steps to 25-30
- Adjust composition language

---

## SYSTEM DETAILS

| Component | Value |
|-----------|-------|
| ComfyUI Engine | `/home/user/RAID/Installed/comfyui-engine/` (v0.15.0) |
| Python Binary | `~/miniconda3/envs/comfyui/bin/python` |
| ComfyUI URL | `http://127.0.0.1:8188` |
| GPU | RTX 3090 24GB VRAM |
| Model | `flux1-dev-Q4_0.gguf` (6.3GB GGUF Q4) |
| CLIP | `clip_l.safetensors` + `t5xxl_fp8_e4m3fn.safetensors` |
| VAE | `ae.safetensors` |
| LoRA | `flux_uncensored.safetensors` (uncensored, 656MB) |
| Default Output | `~/Desktop/` |
| Avg Generation | ~35-50 seconds at 1024x1024 |

---

## EXECUTION FLOW

When the user invokes `/generate [prompt]`:

1. **Parse** the user's prompt from $ARGUMENTS or conversation
2. **Decide** aspect ratio from context (or ask if ambiguous)
3. **Decide** if LoRA is needed (NSFW/uncensored requests)
4. **Expand** the prompt using Phase 1 prompt engineering — show the user the expanded prompt
5. **Check** ComfyUI is running, start if needed
6. **Execute** the API workflow via inline Python (Phase 3)
7. **Save** to `~/Desktop/` with descriptive filename
8. **Analyze** with Z.AI Vision MCP
9. **Report** results and offer refinements
