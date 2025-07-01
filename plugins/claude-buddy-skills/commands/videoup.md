# AI Video Upscaler Command

Upscale and/or frame-interpolate videos using Video2X with GPU acceleration on the RTX 3090.

## Setup

- **Tool**: Video2X v6.3.1
- **Binary**: `/usr/bin/video2x`
- **GPU**: RTX 3090 24GB (Vulkan device index 2, use `-d 2`)
- **Processors**: realesrgan (upscale), realcugan (upscale), rife (interpolation), libplacebo (shader-based)
- **GUI Alternative**: REAL Video Enhancer at `/usr/local/bin/rve`

## Gather Requirements

Ask the user the following questions using the AskUserQuestion tool:

### Question 1: Input
"What video(s) do you want to process?"
- A single video file (provide path)
- Multiple video files (provide paths)
- All videos in a directory

### Question 2: Operation
"What processing do you want?"
- Upscale only (increase resolution)
- Frame interpolation only (increase FPS / smooth motion)
- Both upscale + interpolation (two-pass)

### Question 3: Upscale Settings (if upscaling)
"What upscale factor?"
- 2x (Recommended - doubles resolution)
- 4x (Quadruples resolution - slower)

"Which upscale model?"
- realesr-animevideov3 (Recommended for anime/digital content)
- realesrgan-plus-anime (Alternative anime model)
- realesrgan-plus (Best for live-action / real-world footage)

### Question 4: Interpolation Settings (if interpolating)
"What frame rate multiplier?"
- 2x (e.g., 24fps → 48fps, 30fps → 60fps) (Recommended)
- 3x (e.g., 24fps → 72fps)
- 4x (e.g., 24fps → 96fps, 30fps → 120fps)

"Which RIFE model?"
- rife-v4.6 (Recommended - latest and best quality)
- rife-v4 (Faster, slightly lower quality)

### Question 5: Encoder Settings
"What output codec?"
- libx264 (Recommended - universal compatibility, good compression)
- libx265 (Better compression, slower encode, less compatibility)
- libx264rgb (Lossless color, larger files)

### Question 6: Output Location
"Where should the processed video(s) go?"
- Same directory with `_upscaled` / `_interpolated` suffix (Recommended)
- Custom output path

## Execution

Build and run the Video2X command. **Always use `-d 2`** to target the RTX 3090.

### Upscale only:
```bash
video2x -i <input> -o <output> -p realesrgan -s <scale> -d 2 --realesrgan-model <model> -c <codec>
```

### Interpolation only:
```bash
video2x -i <input> -o <output> -p rife -m <multiplier> -d 2 --rife-model <model> -c <codec>
```

### Both (two-pass):
```bash
# Pass 1: Upscale
video2x -i <input> -o <temp_upscaled> -p realesrgan -s <scale> -d 2 --realesrgan-model <model> -c <codec>
# Pass 2: Interpolate
video2x -i <temp_upscaled> -o <final_output> -p rife -m <multiplier> -d 2 --rife-model <model> -c <codec>
```

### For multiple files, process sequentially:
```bash
for f in file1.mp4 file2.mp4; do
    video2x -i "$f" -o "${f%.*}_upscaled.mp4" -p realesrgan -s 2 -d 2
done
```

## Performance Notes

- RTX 3090 Vulkan device = `-d 2`
- Upscaling: ~11 FPS at 320x240, slower at higher resolutions
- RIFE interpolation: ~70 FPS at 320x240
- Large videos (1080p+) will take significant time - inform user of estimated duration
- Use `ffprobe` to check input specs before processing

## Output

Report upon completion:
- Input video specs (resolution, fps, duration, codec)
- Output video specs (new resolution, new fps)
- Processing time and average FPS
- Output file path and size

## Optional Arguments

$ARGUMENTS

If the user provides arguments directly, parse them:
- File path as input
- `2x` or `4x` for scale
- `rife` or `interpolate` to trigger interpolation
- `both` for upscale + interpolation

Example: `/up-video movie.mp4 2x` would upscale movie.mp4 by 2x with default settings.
Example: `/up-video clip.mp4 rife 2x` would interpolate clip.mp4 to 2x framerate.
Example: `/up-video anime.mkv both 2x` would upscale then interpolate.
