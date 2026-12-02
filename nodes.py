# Layout Studio for MOSS-Image - Regional Character LoRAs Adapter Node
# Copyright (C) 2026 Rexoplanets (https://github.com/Rexoplanets/layout-studio-moss-image-regional-loras/)
# SPDX-License-Identifier: GPL-3.0-or-later
import json

try:
    from server import PromptServer
except Exception:
    PromptServer = None


def _convert_box_to_pixels_xyxy(bbox, width, height):
    """
    Convert a layout bbox from [-500, 500] 'abs_centralized' yxyx format
    into pixel [x0, y0, x1, y1] coordinates on a (width x height) canvas.
    """
    if not isinstance(bbox, (list, tuple)) or len(bbox) != 4:
        return None

    ymin, xmin, ymax, xmax = bbox
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (ymin, xmin, ymax, xmax)):
        return None

    x0 = round(((xmin + 500.0) / 1000.0) * width)
    y0 = round(((ymin + 500.0) / 1000.0) * height)
    x1 = round(((xmax + 500.0) / 1000.0) * width)
    y1 = round(((ymax + 500.0) / 1000.0) * height)

    x0, x1 = max(0, min(width, min(x0, x1))), max(0, min(width, max(x0, x1)))
    y0, y1 = max(0, min(height, min(y0, y1))), max(0, min(height, max(y0, y1)))

    return [x0, y0, x1, y1]


def _xyxy_to_bounding_box(box):
    """
    Convert pixel [x0, y0, x1, y1] coordinates into ComfyUI BOUNDING_BOX format:
    a list containing a single {"x", "y", "width", "height"} dict.
    """
    x0, y0, x1, y1 = box
    return [{
        "x": int(x0),
        "y": int(y0),
        "width": max(0, int(x1 - x0)),
        "height": max(0, int(y1 - y0)),
    }]


def _send_warning_toast(message):
    if PromptServer is None:
        return
    try:
        PromptServer.instance.send_sync(
            "moss.layout.character_masks.warning",
            {"message": message},
        )
    except Exception:
        pass


class MOSSLayoutCharacterMasksNode:
    """
    Extracts up to 5 'character' items from Layout Studio JSON, converts
    [-500, 500] yxyx boxes into pixel BOUNDING_BOX dictionaries compatible with
    ComfyUI's SAM3_Detect node, and outputs paired prompt + bounding box slots.
    """

    MAX_CHARACTERS = 5
    CATEGORY = "MOSS-Image/Regional LoRA"
    RETURN_TYPES = (
        "STRING", "BOUNDING_BOX",
        "STRING", "BOUNDING_BOX",
        "STRING", "BOUNDING_BOX",
        "STRING", "BOUNDING_BOX",
        "STRING", "BOUNDING_BOX",
        "STRING",
    )
    RETURN_NAMES = (
        "Char. 1 Prompt", "Char. 1 bbox",
        "Char. 2 Prompt", "Char. 2 bbox",
        "Char. 3 Prompt", "Char. 3 bbox",
        "Char. 4 Prompt", "Char. 4 bbox",
        "Char. 5 Prompt", "Char. 5 bbox",
        "Info",
    )
    FUNCTION = "build_character_boxes"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "json_prompt": ("STRING", {"multiline": True, "default": "{}"}),
                "width": ("INT", {"default": 1024, "min": 128, "max": 4096, "step": 16}),
                "height": ("INT", {"default": 1024, "min": 128, "max": 4096, "step": 16}),
            },
            "hidden": {
                "prompt": "PROMPT",
                "unique_id": "UNIQUE_ID",
            },
        }

    def _count_active_slots(self, prompt, unique_id):
        """
        Count how many Char. N Prompt / Char. N bbox outputs are actually connected
        in the executed ComfyUI prompt graph. Falls back to 2 if graph info is unavailable.
        """
        if not isinstance(prompt, dict) or unique_id is None:
            return 2

        node_entry = prompt.get(str(unique_id))
        if not isinstance(node_entry, dict):
            return 2

        # Output slot indices:
        # 0: Char. 1 Prompt, 1: Char. 1 bbox
        # 2: Char. 2 Prompt, 3: Char. 2 bbox
        # 4: Char. 3 Prompt, 5: Char. 3 bbox
        # 6: Char. 4 Prompt, 7: Char. 4 bbox
        # 8: Char. 5 Prompt, 9: Char. 5 bbox
        used_slots = set()
        for other_node in prompt.values():
            if not isinstance(other_node, dict):
                continue
            inputs = other_node.get("inputs")
            if not isinstance(inputs, dict):
                continue
            for val in inputs.values():
                if isinstance(val, list) and len(val) >= 2 and str(val[0]) == str(unique_id):
                    slot_idx = val[1]
                    if isinstance(slot_idx, int) and 0 <= slot_idx < self.MAX_CHARACTERS * 2:
                        used_slots.add(slot_idx // 2)

        return max(used_slots) + 1 if used_slots else 0

    def build_character_boxes(self, json_prompt, width, height, prompt=None, unique_id=None):
        try:
            data = json.loads(json_prompt) if isinstance(json_prompt, str) else json_prompt
        except Exception as exc:
            raise ValueError(f"MOSSLayoutCharacterMasksNode: invalid JSON prompt ({exc}).") from exc

        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise ValueError("MOSSLayoutCharacterMasksNode: expected JSON object with an 'items' list.")

        characters = []
        for idx, item in enumerate(data["items"]):
            if not isinstance(item, dict):
                continue
            if item.get("label") != "character":
                continue

            px_box = _convert_box_to_pixels_xyxy(item.get("bbox"), width, height)
            if px_box is None:
                continue

            caption = item.get("caption", "")
            characters.append({
                "item_index": idx,
                "caption": caption if isinstance(caption, str) else "",
                "bbox": px_box,
            })

        if len(characters) == 0:
            raise ValueError(
                "MOSSLayoutCharacterMasksNode: no 'character' items found in the layout JSON. "
                "Add at least one Character item in The Layout Studio before running regional character passes."
            )

        active_slots = self._count_active_slots(prompt, unique_id)
        char_count = len(characters)

        warnings = []
        if char_count > self.MAX_CHARACTERS:
            warnings.append(
                f"Found {char_count} character items in JSON, but this node supports up to {self.MAX_CHARACTERS}; "
                f"extra characters after #{self.MAX_CHARACTERS} were ignored."
            )
        if char_count != active_slots:
            warnings.append(
                f"Character count mismatch: found {char_count} character item(s) in layout JSON, "
                f"but {active_slots} character output slot(s) are connected."
            )

        if warnings:
            _send_warning_toast(" ".join(warnings))

        outputs = []
        info_lines = [
            f"canvas {width}x{height} | characters found: {char_count} | "
            f"connected slots: {active_slots}"
        ]

        for slot in range(self.MAX_CHARACTERS):
            if slot < char_count:
                ch = characters[slot]
                x0, y0, x1, y1 = ch["bbox"]
                bbox_out = _xyxy_to_bounding_box(ch["bbox"])
                box_dict = bbox_out[0]
                outputs.extend([ch["caption"], bbox_out])
                info_lines.append(
                    f"  Char. {slot + 1} (JSON item #{ch['item_index']}): "
                    f"x={box_dict['x']}, y={box_dict['y']}, "
                    f"w={box_dict['width']}, h={box_dict['height']} "
                    f"(x0={x0}, y0={y0}, x1={x1}, y1={y1})"
                )
            else:
                outputs.extend(["", []])
                info_lines.append(f"  Char. {slot + 1}: <unused / empty box list>")

        if warnings:
            for w in warnings:
                info_lines.append(f"  WARNING: {w}")

        outputs.append("\n".join(info_lines))
        return tuple(outputs)


NODE_CLASS_MAPPINGS = {
    "MOSSLayoutCharacterMasksNode": MOSSLayoutCharacterMasksNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MOSSLayoutCharacterMasksNode": "Layout Studio to Character Prompts & BBoxes",
}
