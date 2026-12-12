"""Assemble the Blender fieldplate and refresh the measured model manifest."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path('/usr/share/fonts/truetype/dejavu')


def font(style, size):
    return ImageFont.truetype(str(FONTS / (style + '.ttf')), size)


def assemble():
    manifest = ROOT / 'docs/manifest.json'
    catalog = json.loads(manifest.read_text())
    entries = []
    plate = Image.new('RGB', (1800, 1800), '#102522')
    draw = ImageDraw.Draw(plate)
    draw.text((48, 125), 'A N U X E V E    /    0 1', font=font('DejaVuSans', 20), fill='#d6bb79')
    draw.text((43, 165), 'Avifauna', font=font('DejaVuSerif', 76), fill='#fff4d9')
    draw.text((48, 288), 'Eleven studies in plumage and flight', font=font('DejaVuSans', 23), fill='#ccddd2')
    for i, row in enumerate(catalog['varieties'], 1):
        slug = row['slug']
        art = json.loads((ROOT / 'art' / slug / 'art.json').read_text())
        entries.append(art)
        x, y = i % 3 * 600, i // 3 * 450
        light = Image.linear_gradient('L').resize((590, 440))
        bg = ImageOps.colorize(light, '#556c5c', '#203b35')
        plate.paste(bg, (x + 5, y + 5))
        image = Image.open(ROOT / 'review' / (slug + '.png')).convert('RGBA')
        image.thumbnail((580, 364), Image.Resampling.LANCZOS)
        plate.paste(image, (x + (600 - image.width) // 2, y + 6), image)
        draw.text((x + 26, y + 24), f'{i:02}', font=font('DejaVuSans', 19), fill='#d7ca9d')
        draw.text((x + 26, y + 361), art['name'], font=font('DejaVuSerif', 28), fill='#fff4d9')
        draw.text((x + 27, y + 402), art['scientificName'], font=font('DejaVuSans', 18), fill='#ccddd2')
    plate.save(ROOT / 'review/Anuxeve-Birds-Fieldplate.jpg', quality=94)
    catalog['varieties'] = entries
    manifest.write_text(json.dumps(catalog, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    assemble()
