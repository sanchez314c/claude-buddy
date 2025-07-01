# UI Extract — Deep Visual & Technical UI Analysis Pipeline

Extract a comprehensive design DNA profile from any UI screenshot. Produces a complete reconstruction blueprint covering aesthetic identity, technical specifications, design tokens, component inventory, and implementation guidance.

## Usage

```
/ui-extract <image_path>
```

**Argument**: Path to a UI screenshot image (PNG, JPG, WebP). Can be absolute or relative to the working directory.

If no argument is provided, ask the user for the image path before proceeding.

## Instructions

You will perform **5 sequential analysis passes** on the provided image using Z.AI Vision MCP tools, then compile the results into a single comprehensive document saved alongside the source image.

---

### PASS 1: Aesthetic & Emotional Identity (use `analyze_image`)

Analyze the image with this prompt:

> Forget technical specs entirely. Describe this dashboard's VISUAL AESTHETIC in rich, artistic detail as if you're briefing a world-class designer who needs to recreate this exact feeling from scratch. Be extremely descriptive and evocative. Cover ALL of the following:
>
> 1. **THE OVERALL MOOD AND ATMOSPHERE** — What emotion does this UI evoke? What's the "vibe"? How does it feel to look at it? Is it clinical, warm, futuristic, cozy, corporate, rebellious, serene, intense? Name the feeling precisely.
>
> 2. **THE LIGHTING CONCEPT** — There's clearly an ambient lighting effect. Describe exactly how light behaves in this UI. Where does it come from? How does it fall? How does it interact with the cards and elements? What creates the sense of depth? Is it top-lit, edge-lit, backlit, diffused, spotlit?
>
> 3. **SURFACE TREATMENT** — How do the cards and containers feel? Are they solid? Transparent? Frosted? What's the glass/material metaphor? How do surfaces layer on top of each other? Describe the tactile quality — would this feel like brushed metal, frosted glass, velvet, matte paper, wet lacquer?
>
> 4. **COLOR RELATIONSHIPS** — Not just hex values, but how colors RELATE to each other. What's the dominant-accent-support hierarchy? How do the accent colors interact with the dark background? Where does color appear and where is it deliberately absent? What's the color temperature overall?
>
> 5. **TYPOGRAPHY FEEL** — Not font sizes, but the overall typographic CHARACTER. Is it clinical? Warm? Technical? Humanist? How does text weight variation create hierarchy? Does the type feel heavy and grounded or light and airy?
>
> 6. **SPATIAL FEEL** — How does whitespace work? Does it feel spacious or dense? How do elements breathe? What's the rhythm of the layout? Is it regimented or organic? Symmetrical or dynamic?
>
> 7. **CHART/DATA VISUALIZATION AESTHETICS** — How do the charts and data elements FEEL? Describe glow effects, gradient treatments, progress indicators. What makes them feel premium vs generic? How is data given visual weight and importance?
>
> 8. **MICRO-INTERACTIONS IMPLIED** — What hover states, transitions, and animations does this design SUGGEST even in a static image? Where would motion live? What would pulse, glow, slide, or fade?
>
> 9. **WHAT MAKES THIS DIFFERENT** — What specific design decisions elevate this beyond a generic dark dashboard? What would be lost if you stripped it down to basics? What's the "secret sauce"?
>
> 10. **DESIGN IDENTITY** — Give this design aesthetic a NAME and a one-paragraph identity statement. If "Tron" is neon-on-black terminal aesthetic, what is THIS? Define it. Example format: "Midnight Velvet — a luxurious dark interface that treats data like jewelry, presenting metrics in softly glowing cases against deep violet-black surfaces..."

---

### PASS 2: Technical Specification Extraction (use `ui_to_artifact` with output_type='spec')

Extract the design specification with this prompt:

> Extract every measurable technical design specification from this UI. Be precise and exhaustive. Include:
>
> **LAYOUT & GRID**:
> - Overall layout structure (columns, rows, nesting)
> - Column count and approximate widths (px and %)
> - Gutter/gap sizes between elements
> - Outer margins/padding from viewport edges
> - Content max-width if bounded
> - Sidebar width(s) if present
> - Header/footer heights if present
>
> **COLOR PALETTE** (provide exact hex values):
> - Primary background (darkest surface)
> - Secondary background (card/panel surface)
> - Tertiary background (nested elements, inputs)
> - Hover/active state backgrounds
> - Primary text color
> - Secondary text color (labels, descriptions)
> - Tertiary text color (timestamps, captions, disabled)
> - Primary accent color
> - Secondary accent color
> - Tertiary accent color (if present)
> - Success/positive color
> - Warning color
> - Error/negative color
> - Border/divider colors (with opacity)
> - Gradient definitions (direction, color stops with positions)
> - Shadow colors and definitions
> - Glow/emission colors
>
> **TYPOGRAPHY**:
> - Font family identification (primary, secondary, monospace if present)
> - Complete type scale: every distinct text size visible (approximate px)
> - Weight usage: which weights appear and where
> - Line-height patterns
> - Letter-spacing if notable
> - Text transform usage (uppercase, capitalize)
> - Text opacity patterns
>
> **SPACING & SIZING**:
> - Border-radius values for each element type (cards, buttons, inputs, avatars, badges, charts)
> - Padding patterns (card padding, button padding, input padding)
> - Margin patterns between sections
> - Icon sizes at each usage point
> - Avatar/profile image sizes
> - Button heights and widths
> - Input field heights
> - Minimum touch target sizes
>
> **BORDERS & DIVIDERS**:
> - Border widths
> - Border colors (with alpha values)
> - Border styles (solid, dashed, none)
> - Divider treatment between sections/list items
>
> **SHADOWS & EFFECTS**:
> - Box-shadow definitions (offset, blur, spread, color)
> - Inner shadows/insets
> - Glow effects (as box-shadow or filter)
> - Blur/backdrop-filter values
> - Opacity layers
> - Gradient overlays

---

### PASS 3: Component Inventory (use `analyze_image`)

Analyze the image with this prompt:

> Create a complete component inventory of every distinct UI element visible in this screenshot. For EACH component, provide:
>
> **FORMAT** (repeat for each component):
> ```
> COMPONENT: [Name]
> TYPE: [navigation | layout | data-display | form | feedback | overlay | media | chart]
> LOCATION: [Where it appears in the layout]
> DIMENSIONS: [Approximate width x height]
> STATES VISIBLE: [default | hover | active | disabled | selected — which states can be inferred]
> CHILDREN: [Sub-components contained within]
> VISUAL TREATMENT: [Background, borders, shadows, effects specific to this component]
> CONTENT PATTERN: [What kind of content it holds — text, icons, data, mixed]
> VARIATIONS: [If the same component appears in different forms/sizes]
> ```
>
> Include these component categories at minimum:
> - **Navigation**: Sidebar, topbar, breadcrumbs, tabs, menu items
> - **Cards**: Every distinct card type with its internal structure
> - **Data Visualization**: Charts, graphs, gauges, progress bars, sparklines
> - **Typography Elements**: Headings, labels, values, badges, tags, status text
> - **Interactive Elements**: Buttons, toggles, dropdowns, filters, search
> - **List Items**: Message rows, activity feeds, table rows
> - **Status Indicators**: Dots, pills, progress rings, percentage displays
> - **Avatars & Media**: Profile images, icons, illustrations
> - **Containers**: Sections, groups, panels, separators
>
> Count the total number of unique components identified.

---

### PASS 4: Design Token Extraction (use `ui_to_artifact` with output_type='code')

Generate the design tokens with this prompt:

> From this UI screenshot, extract a complete design token system as CSS custom properties. This should be a ready-to-use foundation for recreating this exact visual identity.
>
> Generate a CSS file with these token categories:
>
> ```css
> /* ══════════════════════════════════════════
>    DESIGN TOKENS — [Name from aesthetic analysis]
>    Extracted from reference UI
>    ══════════════════════════════════════════ */
>
> :root {
>   /* ── Color: Backgrounds ── */
>   --bg-primary: ;
>   --bg-secondary: ;
>   --bg-tertiary: ;
>   --bg-elevated: ;
>   --bg-hover: ;
>   --bg-active: ;
>   --bg-overlay: ;
>
>   /* ── Color: Text ── */
>   --text-primary: ;
>   --text-secondary: ;
>   --text-tertiary: ;
>   --text-inverse: ;
>   --text-accent: ;
>
>   /* ── Color: Accent ── */
>   --accent-primary: ;
>   --accent-secondary: ;
>   --accent-tertiary: ;
>   --accent-primary-hover: ;
>   --accent-primary-glow: ;   /* with alpha for glow effects */
>
>   /* ── Color: Semantic ── */
>   --color-success: ;
>   --color-warning: ;
>   --color-error: ;
>   --color-info: ;
>
>   /* ── Color: Borders ── */
>   --border-default: ;
>   --border-subtle: ;
>   --border-accent: ;
>
>   /* ── Color: Gradients ── */
>   --gradient-primary: ;
>   --gradient-accent: ;
>   --gradient-surface: ;
>
>   /* ── Typography ── */
>   --font-primary: ;
>   --font-secondary: ;
>   --font-mono: ;
>
>   --text-xs: ;
>   --text-sm: ;
>   --text-base: ;
>   --text-lg: ;
>   --text-xl: ;
>   --text-2xl: ;
>   --text-3xl: ;
>   --text-4xl: ;
>
>   --weight-light: ;
>   --weight-regular: ;
>   --weight-medium: ;
>   --weight-semibold: ;
>   --weight-bold: ;
>
>   --leading-tight: ;
>   --leading-normal: ;
>   --leading-relaxed: ;
>
>   /* ── Spacing ── */
>   --space-xs: ;
>   --space-sm: ;
>   --space-md: ;
>   --space-lg: ;
>   --space-xl: ;
>   --space-2xl: ;
>   --space-3xl: ;
>
>   /* ── Radii ── */
>   --radius-sm: ;
>   --radius-md: ;
>   --radius-lg: ;
>   --radius-xl: ;
>   --radius-full: ;
>
>   /* ── Shadows ── */
>   --shadow-sm: ;
>   --shadow-md: ;
>   --shadow-lg: ;
>   --shadow-glow: ;
>   --shadow-inset: ;
>
>   /* ── Backdrop & Effects ── */
>   --blur-sm: ;
>   --blur-md: ;
>   --blur-lg: ;
>   --surface-opacity: ;
>   --glass-bg: ;
>
>   /* ── Transitions ── */
>   --transition-fast: ;
>   --transition-normal: ;
>   --transition-slow: ;
>   --ease-default: ;
>   --ease-bounce: ;
>
>   /* ── Z-Index Scale ── */
>   --z-base: 0;
>   --z-elevated: 10;
>   --z-sticky: 100;
>   --z-overlay: 1000;
>   --z-modal: 10000;
>
>   /* ── Chart/Data Visualization ── */
>   --chart-color-1: ;
>   --chart-color-2: ;
>   --chart-color-3: ;
>   --chart-color-4: ;
>   --chart-color-5: ;
>   --chart-glow: ;
>   --chart-grid: ;
>   --chart-axis: ;
> }
> ```
>
> Fill in ALL values based on what you see in the screenshot. Do not leave any blank. Make best estimates where exact values aren't perfectly clear.

---

### PASS 5: Implementation Blueprint (use `analyze_image`)

Analyze the image with this prompt:

> You are preparing an implementation guide for a developer who will rebuild this UI from scratch. Provide:
>
> **1. RECOMMENDED TECH STACK**
> - CSS approach: Pure CSS, Tailwind, Styled Components, CSS Modules — what fits this aesthetic best?
> - Chart library: Chart.js, Recharts, D3, ApexCharts, Nivo — which renders this style most faithfully?
> - Icon set: Which icon library matches the icon style visible?
> - Font source: Google Fonts, Adobe Fonts, system — what's the likely font family?
> - Animation approach: CSS transitions, Framer Motion, GSAP — what's needed for the implied interactions?
>
> **2. CSS TECHNIQUES REQUIRED**
> - List every CSS technique needed to recreate this (glassmorphism, gradient borders, backdrop-blur, CSS grid, etc.)
> - Identify any non-trivial CSS patterns (glow effects via multiple box-shadows, gradient text, clipping, etc.)
> - Note if any effects require specific browser features or fallbacks
>
> **3. LAYOUT STRATEGY**
> - Describe the exact CSS Grid or Flexbox structure needed for the main layout
> - Identify responsive breakpoint strategy implied by the design
> - Note any areas where CSS Subgrid would be beneficial
> - Describe the card grid layout approach
>
> **4. COMPLEXITY HOTSPOTS**
> - Rank the top 5 most complex components to implement and explain why
> - Identify any components that would benefit from a third-party library vs custom build
> - Note any subtle effects that are easy to miss but critical to the premium feel
>
> **5. ACCESSIBILITY CONSIDERATIONS**
> - Evaluate the color contrast ratios for text readability (WCAG compliance estimate)
> - Note any potential accessibility issues with the dark theme
> - Suggest ARIA patterns for the interactive components visible
> - Identify focus state treatment needs
>
> **6. PERFORMANCE NOTES**
> - Identify any effects that could impact rendering performance (backdrop-filter, complex shadows, many gradients)
> - Suggest optimization strategies (will-change, contain, layer promotion)
> - Note if any visuals require canvas/WebGL vs pure CSS

---

### COMPILATION

After all 5 passes, compile the results into a single markdown document. Save it next to the source image with the naming convention:

`[original-filename]_EXTRACT.md`

For example: `dark-magenta-meeting-ai-analytics_out_EXTRACT.md`

Structure the compiled document as:

```markdown
# UI Design Extraction Report
**Source**: [filename]
**Extracted**: [current date/time]
**Design Identity**: [Name from Pass 1]

---

## 1. Aesthetic Identity
[Pass 1 results]

## 2. Technical Specifications
[Pass 2 results]

## 3. Component Inventory
[Pass 3 results — include total component count]

## 4. Design Tokens (CSS Custom Properties)
[Pass 4 results — full CSS code block]

## 5. Implementation Blueprint
[Pass 5 results]

---

## Quick Reference Card

| Property | Value |
|---|---|
| Design Identity | [name] |
| Primary Background | [hex] |
| Accent Color | [hex] |
| Font Family | [name] |
| Border Radius (cards) | [px] |
| Card Surface | [description] |
| Unique Effect | [key differentiator] |
| Component Count | [total] |
| Complexity Rating | [1-10] |
```

---

### FINAL OUTPUT

After saving the file:
1. Display the **Design Identity** name and one-line summary
2. Display the **Quick Reference Card** table
3. Report the file path where the full extraction was saved
4. Note the total component count and complexity rating

**PROTOCOL COMPLETE** — Report as: `UI EXTRACTION COMPLETE. Design DNA captured.`
