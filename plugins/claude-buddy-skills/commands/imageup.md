# AI Image Upscaler Command

Upscale images using Real-ESRGAN with CUDA GPU acceleration on the RTX 3090.

## Setup

- **Tool**: Real-ESRGAN (Python + CUDA)
- **Script**: `/home/user/Tools/real-esrgan/upscale.sh`
- **Symlink**: `/usr/local/bin/upscale-ai`
- **GPU**: RTX 3090 24GB (PyTorch GPU 0)
- **Conda env**: `realesrgan`

## Gather Requirements

Ask the user the following questions using the AskUserQuestion tool:

### Question 1: Input
"What images do you want to upscale?"
- A single image file (provide path)
- A directory of images (provide path)
- Images on the Desktop
- Images in the current working directory

### Question 2: Scale Factor
"What scale factor?"
- 2x (Recommended for UI/screenshots)
- 4x (Maximum upscale)

### Question 3: Model
"Which AI model should be used?"
- anime (Recommended for UI, digital art, screenshots, illustrations, icons)
- general (Best for photographs, real-world images)
- face (Portrait photos with GFPGAN face enhancement)
- sharp (RealESRNet - sharper output, fewer corrections)

### Question 4: Output Location
"Where should the upscaled images go?"
- `./upscaled/` subfolder inside the input directory (Recommended)
- Same directory as input (with `_out` suffix)
- Custom path (ask user to specify)

## Execution

After gathering answers, run the upscale command:

```bash
/home/user/Tools/real-esrgan/upscale.sh <input_path> <output_path> <scale> <model>
```

**Important notes:**
- The script activates the `realesrgan` conda environment automatically
- The inference runs from `/tmp` to avoid Python import conflicts with the repo
- GPU 0 (RTX 3090) is used by default
- Tile size 400 is set for VRAM management
- Output format is PNG

## Output

Report upon completion:
- Number of images processed
- Output directory path
- Scale factor and model used
- Any errors encountered

## Optional Arguments

$ARGUMENTS

If the user provides arguments directly, parse them as:
- File/directory path as the input
- `2x` or `4x` for scale
- `anime`, `general`, `face`, or `sharp` for model

Example: `/up-image ~/photos 2x anime` would upscale all images in ~/photos at 2x with the anime model.
Example: `/up-image photo.jpg` would prompt for remaining options.
