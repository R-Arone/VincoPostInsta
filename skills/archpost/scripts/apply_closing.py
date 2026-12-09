"""Build an editable closing slide from a brand preset."""
import argparse
import json
from pathlib import Path


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def apply(preset_path, source, output, image, body, alt):
    preset = read_json(preset_path)
    composition = read_json(source)
    if preset.get("preset_version") != 1:
        raise ValueError("Unsupported brand preset version.")
    if composition.get("format", "carousel") != "carousel":
        raise ValueError("The closing preset applies to carousels.")
    if composition.get("size", [1080, 1350]) != preset["size"]:
        raise ValueError("The preset page size must match the composition.")
    if len(composition["slides"]) < 2:
        raise ValueError("The draft needs a content slide and a reserved closing slide.")
    if source.parent.resolve() != output.parent.resolve():
        raise ValueError("Write beside the source composition so image links keep working.")
    folder = source.parent.resolve()
    image_path = Path(image)
    resolved = (folder / image_path).resolve()
    if image_path.is_absolute() or not resolved.is_relative_to(folder) or not resolved.is_file():
        raise ValueError("The closing photo must be a relative file inside the composition folder.")
    if not body.strip() or not alt.strip():
        raise ValueError("Write text and accessible image description for the closing slide.")

    new_scene = preset["closing"]
    replacements = {"{{image}}": image_path.as_posix(), "{{body}}": body}
    matched = set()
    for layer in new_scene["layers"]:
        for field in ("path", "text"):
            value = layer.get(field)
            if value in replacements:
                layer[field] = replacements[value]
                matched.add(value)
    if matched != replacements.keys():
        raise ValueError("The closing preset must include image and body placeholders.")
    new_scene["alt"] = alt
    composition["slides"][-1] = new_scene
    with output.open("x", encoding="utf-8") as file:
        json.dump(composition, file, ensure_ascii=False, indent=2)
        file.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("composition", type=Path, help="JSON draft, including a placeholder last slide")
    parser.add_argument("--preset", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--image", required=True, help="Path relative to the composition")
    parser.add_argument("--body", required=True)
    parser.add_argument("--alt", required=True)
    args = parser.parse_args()
    try:
        apply(args.preset, args.composition, args.output, args.image, args.body, args.alt)
    except (ValueError, TypeError, OSError, KeyError) as error:
        parser.exit(1, f"archpost: {error}\n")


if __name__ == "__main__":
    main()
