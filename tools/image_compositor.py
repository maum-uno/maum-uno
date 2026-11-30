#!/usr/bin/env python3
"""
Programmatic Image Compositor & Alpha Defringing Pipeline

Provides image compositing, white-halo alpha defringing, contact shadows,
and mathematically centered micro-typography badges (with 4x supersampling)
for product catalogs and graphics without SaaS dependencies.
"""

import os
import sys
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def get_system_font(font_size, bold=True):
    """Cross-platform font loader with fallback order: Windows -> Linux -> PIL default."""
    candidates = []
    if sys.platform == "win32":
        if bold:
            candidates.extend([
                "C:/Windows/Fonts/segoeuib.ttf",
                "C:/Windows/Fonts/arialbd.ttf",
                "C:/Windows/Fonts/calibrib.ttf",
            ])
        else:
            candidates.extend([
                "C:/Windows/Fonts/segoeui.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/calibri.ttf",
            ])
    else:
        if bold:
            candidates.extend([
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
            ])
        else:
            candidates.extend([
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
            ])

    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, font_size)
            except Exception:
                continue

    try:
        return ImageFont.load_default()
    except Exception:
        return None


def defringe_image(img_or_path, flood_thresh=32, erode_pixels=2, fill_inside=None, erase_rects=None, bg_thresh=180):
    """
    Removes white background premultiplication fringe from studio images:
    1. Pre-erases unwanted items (optional rects) to pure white.
    2. Flood-fills corners and midpoints from near-white to transparent.
    3. Flood-fills specified internal points (handles, voids, enclosed loops).
    4. Applies alpha erosion (MinFilter) to shave antialiased white perimeter.
    5. Applies slight Gaussian blur to alpha channel for smooth anti-aliased edge.
    6. Crops tightly to non-zero alpha bounding box.
    """
    if isinstance(img_or_path, str):
        img = Image.open(img_or_path).convert("RGBA")
    else:
        img = img_or_path.convert("RGBA")

    w, h = img.size

    if erase_rects:
        d_erase = ImageDraw.Draw(img)
        for rect in erase_rects:
            d_erase.rectangle(rect, fill=(255, 255, 255, 255))

    perimeter_points = [
        (0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
        (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2),
    ]
    for pt in perimeter_points:
        pix = img.getpixel(pt)
        if pix[0] > bg_thresh and pix[1] > bg_thresh and pix[2] > bg_thresh:
            ImageDraw.floodfill(img, pt, (0, 0, 0, 0), thresh=flood_thresh)

    if fill_inside:
        for pt in fill_inside:
            if 0 <= pt[0] < w and 0 <= pt[1] < h:
                pix = img.getpixel(pt)
                if pix[0] > bg_thresh and pix[1] > bg_thresh and pix[2] > bg_thresh:
                    ImageDraw.floodfill(img, pt, (0, 0, 0, 0), thresh=flood_thresh)

    r, g, b, a = img.split()
    if erode_pixels > 0:
        filter_size = erode_pixels * 2 + 1
        eroded_a = a.filter(ImageFilter.MinFilter(filter_size))
        smooth_a = eroded_a.filter(ImageFilter.GaussianBlur(0.5))
    else:
        smooth_a = a

    cleaned = Image.merge("RGBA", (r, g, b, smooth_a))
    bbox = cleaned.getbbox()
    return cleaned.crop(bbox) if bbox else cleaned


def create_badge(
    text,
    font_size=13,
    icon_type="bolt",
    bg_color=(10, 22, 17, 245),
    border_color=(16, 185, 129),
    text_color=(240, 253, 244),
    pad_x=16,
    pad_y=8,
    gap=8,
    scale=4,
):
    """
    Renders pixel-perfect pill badges with 4x supersampling and optical centering.
    Supports vector icons ('bolt', 'gift', None).
    """
    s = scale
    font = get_system_font(font_size * s, bold=True)
    if font is None:
        raise RuntimeError("No suitable font could be loaded for badge creation.")

    t_bbox = font.getbbox(text)
    tw = t_bbox[2] - t_bbox[0]
    th = t_bbox[3] - t_bbox[1]

    temp_w = tw + 40 * s
    temp_h = th + 40 * s
    text_canvas = Image.new("RGBA", (temp_w, temp_h), (0, 0, 0, 0))
    d_text = ImageDraw.Draw(text_canvas)
    d_text.text((20 * s - t_bbox[0], 20 * s - t_bbox[1]), text, fill=text_color, font=font)
    text_crop = text_canvas.crop(text_canvas.getbbox()) if text_canvas.getbbox() else text_canvas

    icon_crop = None
    if icon_type == "bolt":
        ic_w = 14 * s
        ic_h = 18 * s
        icon_canvas = Image.new("RGBA", (ic_w + 4 * s, ic_h + 4 * s), (0, 0, 0, 0))
        d_ic = ImageDraw.Draw(icon_canvas)
        cx = (ic_w + 4 * s) / 2
        cy = (ic_h + 4 * s) / 2
        pts = [
            (cx + 1 * s, cy - 8 * s),
            (cx - 5 * s, cy + 1 * s),
            (cx - 1 * s, cy + 1 * s),
            (cx - 3 * s, cy + 8 * s),
            (cx + 5 * s, cy - 1 * s),
            (cx + 1 * s, cy - 1 * s),
        ]
        d_ic.polygon(pts, fill=border_color)
        icon_crop = icon_canvas.crop(icon_canvas.getbbox())
    elif icon_type == "gift":
        gw = 15 * s
        gh = 15 * s
        icon_canvas = Image.new("RGBA", (gw + 8 * s, gh + 8 * s), (0, 0, 0, 0))
        d_ic = ImageDraw.Draw(icon_canvas)
        cx = (gw + 8 * s) / 2
        cy = (gh + 8 * s) / 2
        bx = cx - 6 * s
        by = cy - 4 * s
        d_ic.rectangle([bx, by, bx + 12 * s, by + 10 * s], fill=(245, 158, 11), outline=(255, 255, 255), width=max(1, int(1.2 * s)))
        d_ic.line([(cx, by), (cx, by + 10 * s)], fill=(255, 255, 255), width=max(1, int(1.8 * s)))
        d_ic.line([(bx, by + 5 * s), (bx + 12 * s, by + 5 * s)], fill=(255, 255, 255), width=max(1, int(1.8 * s)))
        d_ic.ellipse([cx - 5 * s, by - 4 * s, cx, by], outline=(255, 255, 255), width=max(1, int(1.2 * s)))
        d_ic.ellipse([cx, by - 4 * s, cx + 5 * s, by], outline=(255, 255, 255), width=max(1, int(1.2 * s)))
        icon_crop = icon_canvas.crop(icon_canvas.getbbox())

    if icon_crop:
        content_w = icon_crop.width + (gap * s) + text_crop.width
        content_h = max(icon_crop.height, text_crop.height)
        content_img = Image.new("RGBA", (content_w, content_h), (0, 0, 0, 0))
        icon_y = (content_h - icon_crop.height) // 2
        content_img.paste(icon_crop, (0, icon_y), mask=icon_crop)
        text_x = icon_crop.width + (gap * s)
        text_y = (content_h - text_crop.height) // 2
        content_img.paste(text_crop, (text_x, text_y), mask=text_crop)
    else:
        content_w = text_crop.width
        content_h = text_crop.height
        content_img = text_crop

    total_w = content_w + (pad_x * 2 * s)
    total_h = content_h + (pad_y * 2 * s)
    m = 2 * s
    pill_img = Image.new("RGBA", (total_w + m * 2, total_h + m * 2), (0, 0, 0, 0))
    d_pill = ImageDraw.Draw(pill_img)

    rect = [m, m, m + total_w, m + total_h]
    radius = total_h // 2
    d_pill.rounded_rectangle(rect, radius=radius, fill=bg_color, outline=border_color, width=max(1, int(1.6 * s)))

    paste_x = m + (pad_x * s)
    paste_y = m + (pad_y * s)
    pill_img.paste(content_img, (paste_x, paste_y), mask=content_img)

    final_w = max(1, pill_img.width // s)
    final_h = max(1, pill_img.height // s)
    return pill_img.resize((final_w, final_h), Image.Resampling.LANCZOS)


def draw_plus_connector(
    canvas,
    cx,
    cy,
    size=36,
    scale=4,
    bg_color=(12, 24, 19, 235),
    border_color=(16, 185, 129),
    symbol_color=(255, 255, 255),
):
    """Draws a styled anti-aliased '+' connector node centered at (cx, cy)."""
    s = scale
    radius = size // 2
    x = cx - radius
    y = cy - radius

    layer = Image.new("RGBA", (size * s + 8, size * s + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([4, 4, size * s + 4, size * s + 4], fill=bg_color, outline=border_color, width=max(1, int(1.6 * s)))

    f_plus = get_system_font(20 * s, bold=True)
    if f_plus:
        bbox = f_plus.getbbox("+")
        pw = bbox[2] - bbox[0]
        ph = bbox[3] - bbox[1]
        px = (size * s + 8 - pw) // 2 - bbox[0]
        py = (size * s + 8 - ph) // 2 - bbox[1]
        d.text((px, py), "+", fill=symbol_color, font=f_plus)

    layer = layer.resize((size, size), Image.Resampling.LANCZOS)
    canvas.paste(layer, (x, y), mask=layer)


def add_contact_shadow(canvas, x, y, width, height, opacity=95):
    """Adds a soft elliptical ground contact shadow to ground product cutouts."""
    shadow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow_layer)
    d.ellipse([0, 0, width, height], fill=(0, 0, 0, opacity))
    blur_radius = max(1, int(height / 2.5))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(blur_radius))
    canvas.paste(shadow_layer, (x, y), mask=shadow_layer)


def main():
    parser = argparse.ArgumentParser(description="Image Compositor & Defringing Pipeline CLI")
    parser.add_argument("--defringe", metavar="INPUT", help="Defringe and crop an input image")
    parser.add_argument("-o", "--output", metavar="OUTPUT", help="Output path (PNG or WebP)")
    parser.add_argument("--erode", type=int, default=2, help="Alpha erosion pixels (default: 2)")
    parser.add_argument("--badge", metavar="TEXT", help="Generate a pill badge with TEXT")
    parser.add_argument("--icon", choices=["bolt", "gift", "none"], default="bolt", help="Badge icon type")
    parser.add_argument("--test-suite", action="store_true", help="Run self-diagnostic test generating sample badges")

    args = parser.parse_args()

    if args.test_suite:
        print("[*] Running Image Compositor self-test...")
        badge_bolt = create_badge("SOLAR KIT", font_size=13, icon_type="bolt")
        badge_gift = create_badge(
            "BONUS INCLUDED",
            font_size=13,
            icon_type="gift",
            bg_color=(12, 34, 25, 245),
            border_color=(52, 211, 153),
        )
        canvas = Image.new("RGBA", (600, 200), (18, 30, 26, 255))
        canvas.paste(badge_bolt, (40, 40), mask=badge_bolt)
        canvas.paste(badge_gift, (40, 110), mask=badge_gift)
        draw_plus_connector(canvas, 450, 100)
        add_contact_shadow(canvas, 380, 150, 140, 30)

        out_path = "test_compositor_output.png"
        canvas.save(out_path)
        print(f"[+] Self-test passed. Output saved to: {out_path}")
        return

    if args.badge:
        out = args.output or "badge.png"
        icon = None if args.icon == "none" else args.icon
        badge = create_badge(args.badge, font_size=13, icon_type=icon)
        badge.save(out)
        print(f"[+] Badge saved to: {out} ({badge.size[0]}x{badge.size[1]})")
        return

    if args.defringe:
        if not args.output:
            print("Error: --output is required when using --defringe", file=sys.stderr)
            sys.exit(1)
        cleaned = defringe_image(args.defringe, erode_pixels=args.erode)
        cleaned.save(args.output)
        print(f"[+] Defringed image saved to: {args.output} ({cleaned.size[0]}x{cleaned.size[1]})")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
