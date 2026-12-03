# The Layout Studio for MOSS-Image: Regional LoRAs

Regional prompting with character LoRAs for MOSS-Image thanks to this lightweight adapter node for The Layout Studio. Lay out your image by "drawing" bboxes of up to 5 characters on a drag-and-drop canvas. SAM 3 attention then ensures each character is inpainted using its dedicated character LoRA.

## 💫 Generate with multiple character LoRAs without mixing physical traits and outfit details (a.k.a. "concept bleed" or "attribute leaking")

<p align="center">
  <img src="./images/screenshots/layout-studio-moss-image-regional-loras-hero.webp" width="800" alt="The Layout Studio for MOSS-Image: Regional LoRAs Adapter + Workflow"><br>
  <em>The Layout Studio for MOSS-Image: Regional LoRAs Adapter + Workflow</em>
</p>

## Table of Contents
- [Overview](#overview)
- [How It Works](#how-it-works)
- [Prerequisites, Nodes & Models](#prerequisites-nodes--models)
- [Installation](#installation)
- [Using the Layout Studio](#using-the-layout-studio)
- [Troubleshooting](#troubleshooting)
- [Related Projects](#related-projects)
- [File Structure](#file-structure)
- [Feedback & Support](#feedback--support)
- [License](#license)
- [About MOSS-Image](#about-moss-image)
- [Tips are welcome](#tips-are-welcome)
- [Changelog](#changelog)

---

## Overview

When combined with [The Layout Studio for MOSS-Image ComfyUI node](https://github.com/Rexoplanets/layout-studio-moss-image-comfy-node) and the attached workflow, this lightweight ComfyUI adapter node brings _**regional prompting to MOSS-Image**_ — letting you place characters where you want them in the Studio's user-friendly drag-and-drop interface — by using each Character Item bounding box ("bbox") from the Studio's JSON output and inpainting it using the character's corresponding LoRA.

<p align="center">
  <img src="./images/screenshots/layout-studio-moss-image-regional-loras-photoreal.webp" width="800" alt="The Layout Studio for MOSS-Image: Regional LoRAs Adapter + Workflow">
</p>

### 🚀 **[Launch the Live Web Demo of The Layout Studio](https://rexoplanets.github.io/layout-studio-moss-image/Layout_Studio_for_MOSS_Image.html)**

Of course, it isn't 100% foolproof 😬 as with all regional-prompting solutions, overlapping regions/close character proximity can still cause minor leakage.

However, instead of inpainting full rectangular bounding boxes, which can pull in unwanted details behind and around the character, this workflow uses **SAM 3 box-guided segmentation with mask expansion and feathering** to keep characters as separate as possible.

<p align="center">
  <img src="./images/screenshots/layout-studio-moss-image-regional-loras-mix.webp" width="600" alt="The Layout Studio for MOSS-Image: Regional LoRAs Adapter + Workflow">
</p>
<p align="center">
<em>Default workflow output image. Not cherry-picked or refined in any way.</em>
</p>

---

## How It Works

<p align="center">
  <img src="./images/screenshots/layout-studio-moss-image-regional-loras-workflow.webp" width="800" alt="The Layout Studio for MOSS-Image: Regional LoRAs Workflow"><br>
  <em>The Layout Studio for MOSS-Image: Regional LoRAs Workflow</em>
</p>

1. **Visual Layout & JSON Prompt (`LayoutStudioMOSSImageNode`):** Lay out characters, text, and objects visually in the embedded Layout Studio to produce the layout JSON, `width`, and `height`.
2. **Pass #1 — Global Scene Pass (`KSampler`):** Generates the full-scene base latent using the global JSON prompt, MOSS-Image model, and global settings so characters share scene context, composition, and lighting from the start.
3. **Single Preview Decode + SAM 3 Silhouette Masks:** Branches a single `VAEDecode` off Pass #1 (leaving the main background latent untouched by extra encode/decode cycles) and runs `SAM3Detect` guided by each character's `BOUNDING_BOX`, followed by `GrowMaskWithBlur`.
4. **Passes #2–#6 — Regional Character LoRA Passes:** Each active character slot applies its character LoRA, character prompt, and refined mask via `SetLatentNoiseMask` + `KSampler` before a single `Final decode` (`VAEDecode`) and `SaveImage`.

### Special Thanks

A big shoutout to Reddit user [u/collectedtooth404](https://www.reddit.com/user/collectedtooth404/) for offering his [ingenious solution](https://www.reddit.com/r/comfyui/s/mpiFHitNRa) of inpainting bboxes as a jumping-off point for this adapter node and workflow.

---

## Prerequisites, Nodes & Models

- [ComfyUI](https://github.com/Comfy-Org/ComfyUI) (up to date)
- Nodes:
  - [The Layout Studio for MOSS-Image ComfyUI node](https://github.com/Rexoplanets/layout-studio-moss-image-comfy-node) (`LayoutStudioMOSSImageNode`)
  - [SAM 3 node](https://comfy.icu/node/SAM3_Detect) (`SAM3Detect`) — native ComfyUI node
  - [Grow Mask With Blur node](https://comfy.icu/node/GrowMaskWithBlur) (`GrowMaskWithBlur`) — KJNodes custom node

- MOSS-Image models:
  - **Diffusion model** in `ComfyUI/models/diffusion_models/` - any MOSS-Image checkpoint. By default, the attached workflow uses `moss_image_sft_turbo_int8_convrot.safetensors` (_link in workflow_)
  - **Text encoder** in `ComfyUI/models/text_encoders/` - any compatible text encoder. By default, the attached workflow uses (`qwen3.5_9b_w4a8_gptq.safetensors`) (_link in workflow_)
  - **VAE** in `ComfyUI/models/vae/` - any compatible text encoder. By default, the attached workflow uses (`flux2-vae_small.safetensors`) (_link in workflow_)
- **SAM 3 weights** in `ComfyUI/models/checkpoints/` - The official SAM 3 weights (from Meta's `sam3` repository) or a compatible community-quantized SAM 3 checkpoint supported by your SAM 3 loader node. By default, the attached workflow uses (`sam3.1_multiplex_int8_convrot_selective_fp16clip_fp32source.safetensors`) (_link in workflow_)
- **Character & Global LoRAs:** Placed in `ComfyUI/models/loras/`.

- Checkpoints used for demo images:

  - [Salomé](https://civitai.com/models/2986029/oc-salome-character-lora-for-krea-2-and-moss-image?modelVersionId=3421270)
  - [Beka](https://civitai.red/models/3003091/beka-character)
  - [Nononononoway Style](https://civitai.com/models/1738285/nononononoway-style?modelVersionId=3451721)
  - [Kisa](https://civitai.com/models/2943380/character-oc-kisa)


---

## Installation

### Recommended: Install via Workflow JSON (ComfyUI-Manager)

1. Download and open this repository's latest Layout-Studio-MOSS-Regional-LoRAs workflow JSON in ComfyUI. [Click here for the workflow](https://github.com/Rexoplanets/layout-studio-moss-image-regional-loras-adapter/tree/main/workflow).
2. Install the Missing Node Packs (including _The Layout Studio for MOSS-Image_ and _The Layout Studio MOSS Regional LoRAs Adapter_), then click **Apply Changes** and restart ComfyUI when prompted.
3. ⚠️ **IMPORTANT: Hard-refresh the workflow page**. This is required to make the `Open Layout Studio` button on *The Layout Studio for MOSS-Image* node display. You only need do to this once per fresh install or after an update of the node.

    To hard-refresh a web page on most desktop browsers:

    - **Windows & Linux:** `Ctrl + F5` or `Ctrl + Shift + R`
    - **Mac:** `⌘ Command + Shift + R` or, in Safari, `Option + ⌘ Command + R` — if that doesn’t work, in Safari use **Develop → Empty Caches**, then reload.

---

## Using the Layout Studio

1. In The Layout Studio for MOSS-Image node, click **Open Layout Studio**.
2. Click **Reset** to start with a clean canvas.
3. In the _Summary & Settings_ tab (tab 1), configure your Global Scene Summary, canvas aspect ratio dimensions, megapixels, meta tags, and color palette and/or type of lighting.

    💡 TIP: In the summary, be sure to mention each character and what they're doing. No need to describe them in detail, but this will help the first pass of the workflow better define which character goes where and can help avoid concept bleed.

4. Click **+ Add Bounding Box** in the header to add `Text`, `Object`, or `Character Item` bounding boxes to the canvas and their corresponding "cards" in the *Items* tab (tab 2).
5. Enter the text (for Text Items) and the `caption` (prompt) in each Item Card.

    ⚠️ **NOTE : For Character Items using character LoRAs:**

    - Be sure to *include trigger words* (if any)
    - Make sure the Character Item # corresponds to its Character LoRA Group # and LoRA in the workflow. Re-order the Character Item cards via drag-and-drop if necessary.

    Character Items _not_ needing LoRAs must be lower in order than those needing LoRAs. Bypass any unused Character LoRA Groups in the workflow.

6. Adjust bounding box sizes and placement directly on the workspace canvas.
7. Click Export > **Apply to workflow**.
8. In each active Character LoRA Group, load the corresponding LoRA:

<p align="center">
  <img src="./images/screenshots/layout-studio-moss-image-regional-loras-load-lora.webp" width="400" alt="The Layout Studio for MOSS-Image: Regional LoRAs Workflow"><br>
  <em>Load LoRA node</em>
</p>

👉 For the full list of Layout Studio features, [visit the Layout Studio for MOSS-Image Comfy Node repo](https://github.com/Rexoplanets/layout-studio-moss-image-comfy-node).

---

## Troubleshooting

- **Background details change inside the character's bounding box:** Confirm that `SAM3Detect` is receiving that character's `BOUNDING_BOX` (not a `MASK` tensor) and that its output feeds `GrowMaskWithBlur` before `SetLatentNoiseMask`. If the mask is too wide, lower `expand` on `GrowMaskWithBlur` or tighten the character's bounding box in Layout Studio.

- **Details or props from one character bleed onto another (or persist from Pass #1):** High-contrast elements or props can appear in Pass #1 and carry over into later character passes if `denoise` or step count is too low to overwrite them. In the Layout Studio > Summary & Settings tab > Global Scene Summary (`summary.caption`), give clear spatial/visual anchors for each character without over-specifying fine character-specific props, and moderately raise character pass `denoise` (or add a few steps) when a character pass needs to cleanly replace Pass #1 details.

- **Delicate details like hair wisps, wings, antennae, or outfit edges get clipped or seamy:** Increase `expand` slightly on `GrowMaskWithBlur` (for example to `12`–`16`) and adjust `blur_radius` (around `2`–`6`) so the latent mask extends slightly past fine silhouettes and blends smoothly into the surrounding latent.

- **Character passes 3–5 cause errors or unwanted edits when unused:** Bypass unused Character LoRA Groups so the latent passes straight through.

- **SAM 3 fails to load or segment:** Verify that your SAM 3 loader node matches the checkpoint format you placed in your models folder (falling back to a standard BF16/FP16 checkpoint if a quantized file isn't supported by your loader).

---

## Related Projects

- **Standalone Web App:** `layout-studio-moss-image` — [The Layout Studio for MOSS-Image](https://github.com/Rexoplanets/layout-studio-moss-image). Runs in any web browser, on any OS. Copy the JSON prompt and drop it in your favorite generator running MOSS-Image.
- **ComfyUI Layout Node:** `layout-studio-moss-image-comfy-node` — [The Layout Studio for MOSS-Image ComfyUI node](https://github.com/Rexoplanets/layout-studio-moss-image-comfy-node) (`LayoutStudioMOSSImageNode`)

---

## File Structure:

```
/assets/images/                       Logos
__init__.py                           Required ComfyUI file
pyproject.toml                        Required ComfyUI Registry file
nodes.py                              Regional LoRA Adapter node
```

---

## Feedback & support

Encountered a bug or have a feature request? [Report an issue here on GitHub](https://github.com/Rexoplanets/layout-studio-moss-image-regional-loras-adapter/issues). If you don't have a GitHub account, leave a comment on the Civitai page : [Civitai.red](#) / [Civitai.com](#).

---

## License

Released open-source under the [GNU GPL v3 Licence](https://www.gnu.org/licenses/gpl-3.0.html#license-text). Independent community tool, not affiliated with OpenMOSS.

---

## About MOSS-Image

To make the most of MOSS-Image, be sure to [read its official User Guide](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md).

---

## Tips are welcome

If you find this tool useful, feel free to toss me some Buzz on Civitai: [Civitai.red](#) / [Civitai.com](#) 🤙

---

## Changelog

### Version 1.2.1

*2 December 2026*

- Fixed ComfyUI Registry information. No code change from v1.2.0.

### Version 1.2.0

*2 December 2026*

- Initial Release. Instead of launching with "1.0.0", this initial release version aligns with the current version 1.2.0 of [the standalone web app](https://github.com/Rexoplanets/layout-studio-moss-image), in order to avoid any confusion.

---
