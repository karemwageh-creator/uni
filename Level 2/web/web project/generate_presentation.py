#!/usr/bin/env python3
"""
generate_presentation.py
Generates a 16-slide widescreen (16:9, 1920x1080) presentation PDF
covering Project 1, Project 2, and Project 3 (skipping Project 1 Mourad).
Uses PyCairo for publication-grade vector graphics, typography, and image rendering.
Features dynamic vertical positioning to prevent any text overlaps.
"""

import cairo
import math
import os
import io
from PIL import Image

OUTPUT_PDF = "/home/karem_wageh/Documents/uni/Level 2/web/web project/web_projects_presentation.pdf"
PROJECT_DIR = "/home/karem_wageh/Documents/uni/Level 2/web/web project"

# Canvas Dimensions
WIDTH = 1920
HEIGHT = 1080

# Color Palette (RGB 0.0 - 1.0)
BG_DARK = (11/255, 17/255, 32/255)       # #0B1120 Deep Slate
CARD_BG = (30/255, 41/255, 59/255)       # #1E293B Slate-800
CARD_BG_ALT = (24/255, 33/255, 47/255)   # Slightly darker slate
CARD_BORDER = (51/255, 65/255, 85/255)   # #334155 Slate-700
TEXT_MAIN = (248/255, 250/255, 252/255)  # #F8FAFC Pure white text
TEXT_BODY = (203/255, 213/255, 225/255)  # #CBD5E1 Slate-300
TEXT_MUTED = (148/255, 163/255, 184/255) # #94A3B8 Slate-400
TEXT_DARK = (15/255, 23/255, 42/255)     # #0F172A

# Accent Colors
SKY = (56/255, 189/255, 248/255)         # #38BDF8 Project 1 Accent
EMERALD = (52/255, 211/255, 153/255)     # #34D399 Project 2 Accent
AMBER = (245/255, 158/255, 11/255)       # #F59E0B Project 3 Accent
INDIGO = (129/255, 140/255, 248/255)     # #818CF8 Comparison / Architecture
ROSE = (244/255, 63/255, 94/255)         # #F43F5E Defect / Attention
TEAL = (20/255, 184/255, 166/255)        # #14B8A6 Secondary Teal
CODE_BG = (15/255, 23/255, 42/255)       # #0F172A Code box

FONT_SANS = "Liberation Sans"
FONT_MONO = "Liberation Mono"

def rounded_rect(cr, x, y, w, h, r):
    """Draws a rounded rectangle path."""
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi/2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    cr.arc(x + r, y + h - r, r, math.pi/2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3*math.pi/2)
    cr.close_path()

def draw_header(cr, eyebrow, title, badge_text, badge_color=SKY):
    """Draws consistent slide header."""
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(15)
    cr.set_source_rgb(*badge_color)
    cr.move_to(80, 75)
    cr.show_text(eyebrow.upper())

    cr.set_font_size(36)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80, 120)
    cr.show_text(title)

    cr.set_font_size(14)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ext = cr.text_extents(badge_text)
    badge_w = ext.x_advance + 36
    badge_h = 36
    badge_x = WIDTH - 80 - badge_w
    badge_y = 85

    rounded_rect(cr, badge_x, badge_y, badge_w, badge_h, 18)
    cr.set_source_rgba(badge_color[0], badge_color[1], badge_color[2], 0.15)
    cr.fill_preserve()
    cr.set_source_rgb(*badge_color)
    cr.set_line_width(1.5)
    cr.stroke()

    cr.move_to(badge_x + 18, badge_y + 23)
    cr.show_text(badge_text)

    cr.set_source_rgb(*CARD_BORDER)
    cr.set_line_width(1.5)
    cr.move_to(80, 145)
    cr.line_to(WIDTH - 80, 145)
    cr.stroke()

def draw_footer(cr, slide_num, total_slides=16, track_info="Web Engineering Portfolio"):
    """Draws consistent slide footer."""
    cr.set_source_rgb(*CARD_BORDER)
    cr.set_line_width(1)
    cr.move_to(80, HEIGHT - 65)
    cr.line_to(WIDTH - 80, HEIGHT - 65)
    cr.stroke()

    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(14)
    cr.set_source_rgb(*TEXT_MUTED)
    cr.move_to(80, HEIGHT - 40)
    cr.show_text(f"Level 2 Web Development • {track_info}")

    page_str = f"Slide {slide_num} of {total_slides}"
    ext = cr.text_extents(page_str)
    cr.move_to(WIDTH - 80 - ext.x_advance, HEIGHT - 40)
    cr.show_text(page_str)

def draw_card(cr, x, y, w, h, top_accent=None, bg=CARD_BG, border=CARD_BORDER, radius=12):
    """Draws a styled container card."""
    rounded_rect(cr, x, y, w, h, radius)
    cr.set_source_rgb(*bg)
    cr.fill_preserve()
    cr.set_source_rgb(*border)
    cr.set_line_width(1.5)
    cr.stroke()

    if top_accent:
        cr.save()
        rounded_rect(cr, x, y, w, h, radius)
        cr.clip()
        cr.rectangle(x, y, w, 6)
        cr.set_source_rgb(*top_accent)
        cr.fill()
        cr.restore()

def wrap_text(cr, text, max_w, font_size, bold=False, font=FONT_SANS):
    """Splits text into wrapped lines fitting within max_w."""
    cr.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(font_size)
    words = text.split()
    lines = []
    cur = []
    for w in words:
        test = " ".join(cur + [w])
        if cr.text_extents(test).x_advance <= max_w:
            cur.append(w)
        else:
            if cur:
                lines.append(" ".join(cur))
                cur = [w]
            else:
                lines.append(w)
    if cur:
        lines.append(" ".join(cur))
    return lines

def draw_wrapped_text(cr, text, x, y, max_w, font_size=15, color=TEXT_BODY, line_h=1.45, bold=False, font=FONT_SANS):
    """Draws multi-line wrapped text and returns ending y coordinate."""
    lines = wrap_text(cr, text, max_w, font_size, bold, font)
    cr.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(font_size)
    cr.set_source_rgb(*color)
    step = font_size * line_h
    cur_y = y
    for line in lines:
        cr.move_to(x, cur_y)
        cr.show_text(line)
        cur_y += step
    return cur_y

def draw_bullet(cr, x, y, bold_prefix, text, max_w, font_size=13.5, bullet_color=SKY):
    """Draws a bullet list item with bold title prefix and returns ending y coordinate."""
    cr.arc(x + 4, y - 5, 3.5, 0, 2*math.pi)
    cr.set_source_rgb(*bullet_color)
    cr.fill()

    text_x = x + 16
    avail_w = max_w - 16

    full_text = f"{bold_prefix} {text}" if bold_prefix else text
    lines = wrap_text(cr, full_text, avail_w, font_size, bold=False)
    
    cur_y = y
    step = font_size * 1.42
    for i, line in enumerate(lines):
        if i == 0 and bold_prefix:
            cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(font_size)
            cr.set_source_rgb(*TEXT_MAIN)
            cr.move_to(text_x, cur_y)
            cr.show_text(bold_prefix + " ")
            pref_w = cr.text_extents(bold_prefix + " ").x_advance

            rest_of_line = line[len(bold_prefix):].strip()
            cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
            cr.set_font_size(font_size)
            cr.set_source_rgb(*TEXT_BODY)
            cr.move_to(text_x + pref_w, cur_y)
            cr.show_text(rest_of_line)
        else:
            cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
            cr.set_font_size(font_size)
            cr.set_source_rgb(*TEXT_BODY)
            cr.move_to(text_x, cur_y)
            cr.show_text(line)
        cur_y += step
    return cur_y + 3

def draw_tag(cr, text, x, y, bg_color=CARD_BORDER, text_color=SKY, font_size=12):
    """Draws a small tag badge and returns next x."""
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(font_size)
    ext = cr.text_extents(text)
    w = ext.x_advance + 16
    h = 24
    rounded_rect(cr, x, y - 16, w, h, 6)
    cr.set_source_rgb(*bg_color)
    cr.fill()

    cr.move_to(x + 8, y)
    cr.set_source_rgb(*text_color)
    cr.show_text(text)
    return x + w + 8

def draw_table(cr, x, y, w, headers, data, col_widths, row_height=34, header_bg=CARD_BORDER, alt_row_bg=CARD_BG_ALT):
    """Draws a structured data table and returns ending y coordinate."""
    cur_y = y

    # Header Row
    rounded_rect(cr, x, cur_y, w, row_height, 6)
    cr.set_source_rgb(*header_bg)
    cr.fill()

    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(13)
    cr.set_source_rgb(*TEXT_MAIN)

    col_x = x
    for i, h in enumerate(headers):
        cr.move_to(col_x + 12, cur_y + 22)
        cr.show_text(h)
        col_x += col_widths[i]

    cur_y += row_height + 2

    # Data Rows
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(12)

    for r_idx, row in enumerate(data):
        rounded_rect(cr, x, cur_y, w, row_height - 2, 4)
        if r_idx % 2 == 1:
            cr.set_source_rgb(*alt_row_bg)
        else:
            cr.set_source_rgb(*CARD_BG)
        cr.fill()

        col_x = x
        for c_idx, cell in enumerate(row):
            cell_str = str(cell).replace("\n", " ")
            if cell_str in ["Pass", "PASS", "AA pass", "Equal"]:
                cr.set_source_rgb(*EMERALD)
                cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            elif "FAIL" in cell_str or "blocked" in cell_str.lower():
                cr.set_source_rgb(*ROSE)
                cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            elif c_idx == 0:
                cr.set_source_rgb(*TEXT_MAIN)
                cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            else:
                cr.set_source_rgb(*TEXT_BODY)
                cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)

            cr.move_to(col_x + 12, cur_y + 21)
            # Clip text if longer than column
            avail = col_widths[c_idx] - 20
            if cr.text_extents(cell_str).x_advance > avail:
                while len(cell_str) > 4 and cr.text_extents(cell_str + "...").x_advance > avail:
                    cell_str = cell_str[:-1]
                cell_str += "..."
            cr.show_text(cell_str)
            col_x += col_widths[c_idx]

        cur_y += row_height

    return cur_y

def draw_code_box(cr, x, y, w, lines, title=None, fixed_h=None):
    """Draws a syntax/terminal styled code box and returns ending y coordinate."""
    line_h = 19
    header_pad = 32 if title else 14
    computed_h = header_pad + len(lines) * line_h + 10
    h = fixed_h if fixed_h else computed_h

    rounded_rect(cr, x, y, w, h, 8)
    cr.set_source_rgb(*CODE_BG)
    cr.fill_preserve()
    cr.set_source_rgb(*CARD_BORDER)
    cr.set_line_width(1)
    cr.stroke()

    cur_y = y + 22
    if title:
        cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(11.5)
        cr.set_source_rgb(*TEXT_MUTED)
        cr.move_to(x + 14, cur_y)
        cr.show_text(title.upper())
        cur_y += 18
        cr.set_source_rgb(*CARD_BORDER)
        cr.move_to(x, cur_y - 8)
        cr.line_to(x + w, cur_y - 8)
        cr.stroke()

    cr.select_font_face(FONT_MONO, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(12)
    for line in lines:
        if line.startswith("@") or line.startswith("<") or line.startswith("[PASS]"):
            cr.set_source_rgb(*SKY)
        elif line.startswith("/*") or line.startswith("//"):
            cr.set_source_rgb(*TEXT_MUTED)
        elif ":" in line:
            cr.set_source_rgb(*TEXT_BODY)
        else:
            cr.set_source_rgb(*TEXT_MUTED)
        cr.move_to(x + 14, cur_y)
        cr.show_text(line)
        cur_y += line_h

    return y + h

def draw_image(cr, img_path, x, y, w, h, border=True, radius=8):
    """Loads and draws an image, fitting within w x h with aspect ratio preserved."""
    if not os.path.exists(img_path):
        return y + h
    try:
        im = Image.open(img_path).convert("RGBA")
        im_w, im_h = im.size
        ratio = min(w / im_w, h / im_h)
        target_w = int(im_w * ratio)
        target_h = int(im_h * ratio)
        
        im_resized = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im_resized.save(buf, format="PNG")
        buf.seek(0)

        img_surface = cairo.ImageSurface.create_from_png(buf)

        render_x = x + (w - target_w) / 2
        render_y = y + (h - target_h) / 2

        cr.save()
        rounded_rect(cr, render_x, render_y, target_w, target_h, radius)
        cr.clip()
        cr.set_source_surface(img_surface, render_x, render_y)
        cr.paint()
        cr.restore()

        if border:
            rounded_rect(cr, render_x, render_y, target_w, target_h, radius)
            cr.set_source_rgb(*CARD_BORDER)
            cr.set_line_width(1.5)
            cr.stroke()
        return y + h
    except Exception as e:
        print(f"Error drawing image {img_path}: {e}")
        return y + h

# ==========================================================
# SLIDE BUILDERS (1 to 16)
# ==========================================================

def render_slide_1(cr):
    """Slide 1: Title & Cover Slide"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    # Subtle decorative geometric grid lines
    cr.set_source_rgba(56/255, 189/255, 248/255, 0.05)
    cr.set_line_width(1)
    for x in range(0, WIDTH, 120):
        cr.move_to(x, 0)
        cr.line_to(x, HEIGHT)
        cr.stroke()
    for y in range(0, HEIGHT, 120):
        cr.move_to(0, y)
        cr.line_to(WIDTH, y)
        cr.stroke()

    # Center Hero Card
    card_w = 1600
    card_h = 780
    card_x = (WIDTH - card_w) / 2
    card_y = (HEIGHT - card_h) / 2 - 20
    draw_card(cr, card_x, card_y, card_w, card_h, top_accent=SKY, radius=16)

    # Eyebrow
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*SKY)
    cr.move_to(card_x + 90, card_y + 110)
    cr.show_text("ACADEMIC YEAR • LEVEL 2 WEB DESIGN & DEVELOPMENT")

    # Main Title
    cr.set_font_size(54)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(card_x + 90, card_y + 190)
    cr.show_text("Web Engineering Portfolio")

    # Subtitle
    cr.set_font_size(24)
    cr.set_source_rgb(*TEXT_MUTED)
    cr.move_to(card_x + 90, card_y + 240)
    cr.show_text("A Comprehensive Technical Review Across Three Foundational Projects")

    # 3-Project Showcase Badges
    p_box_w = 440
    p_box_h = 240
    p_box_y = card_y + 300

    # Project 1 Badge Box
    p1_x = card_x + 90
    draw_card(cr, p1_x, p_box_y, p_box_w, p_box_h, top_accent=SKY, bg=CARD_BG_ALT)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(14)
    cr.set_source_rgb(*SKY)
    cr.move_to(p1_x + 30, p_box_y + 50)
    cr.show_text("PROJECT 1")
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(p1_x + 30, p_box_y + 85)
    cr.show_text("Semantic HTML & A11y")
    draw_wrapped_text(cr, "Pure HTML architecture without CSS, ARIA document landmarks, accessible forms, data minimization, and 28-case test suite.",
                      p1_x + 30, p_box_y + 125, p_box_w - 60, font_size=14, color=TEXT_BODY)

    # Project 2 Badge Box
    p2_x = p1_x + p_box_w + 50
    draw_card(cr, p2_x, p_box_y, p_box_w, p_box_h, top_accent=EMERALD, bg=CARD_BG_ALT)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(14)
    cr.set_source_rgb(*EMERALD)
    cr.move_to(p2_x + 30, p_box_y + 50)
    cr.show_text("PROJECT 2")
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(p2_x + 30, p_box_y + 85)
    cr.show_text("Responsive CSS Microsite")
    draw_wrapped_text(cr, "Mobile-first CSS architecture, centralized :root tokens, named CSS Grid areas, fluid clamp() typography, and WCAG AA contrast audit.",
                      p2_x + 30, p_box_y + 125, p_box_w - 60, font_size=14, color=TEXT_BODY)

    # Project 3 Badge Box
    p3_x = p2_x + p_box_w + 50
    draw_card(cr, p3_x, p_box_y, p_box_w, p_box_h, top_accent=AMBER, bg=CARD_BG_ALT)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(14)
    cr.set_source_rgb(*AMBER)
    cr.move_to(p3_x + 30, p_box_y + 50)
    cr.show_text("PROJECT 3")
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(p3_x + 30, p_box_y + 85)
    cr.show_text("Enterprise Design System")
    draw_wrapped_text(cr, "5-Tier CSS Cascade Layers (@layer), component specifications (Button/Field), 12-col grid engine, and strict governance rules.",
                      p3_x + 30, p_box_y + 125, p_box_w - 60, font_size=14, color=TEXT_BODY)

    # Footer Metadata Inside Card
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(15)
    cr.set_source_rgb(*TEXT_MUTED)
    cr.move_to(card_x + 90, card_y + 610)
    cr.show_text("Author: Karem Wageh • Student Portfolio Review")
    cr.move_to(card_x + 90, card_y + 640)
    cr.show_text("Core Standards: HTML5 Living Standard • CSS Cascade Layers • WCAG 2.1 Level AA")

    # Bottom pill badges
    bx = card_x + 90
    by = card_y + 700
    bx = draw_tag(cr, "Semantic HTML5", bx, by, CARD_BORDER, SKY)
    bx = draw_tag(cr, "CSS Grid & Flexbox", bx, by, CARD_BORDER, EMERALD)
    bx = draw_tag(cr, "WCAG 2.1 AA", bx, by, CARD_BORDER, AMBER)
    bx = draw_tag(cr, "@layer Architecture", bx, by, CARD_BORDER, INDIGO)
    bx = draw_tag(cr, "Mobile-First", bx, by, CARD_BORDER, TEAL)

    draw_footer(cr, 1, 16, "Coursework Portfolio Cover")

def render_slide_2(cr):
    """Slide 2: Executive Summary & Learning Trajectory"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Executive Summary", "Curriculum Architecture & Technical Evolution", "Three-Phase Progression", INDIGO)

    draw_wrapped_text(cr,
        "The Level 2 Web Engineering curriculum transitions students from foundational semantic document authoring to fluid responsive styling, culminating in an enterprise-grade, layer-orchestrated design system. Each project imposes deliberate architectural constraints to build production-grade web competencies.",
        80, 185, WIDTH - 160, font_size=17, color=TEXT_BODY, line_h=1.4)

    col_w = (WIDTH - 160 - 60) / 3
    card_h = 630
    card_y = 260

    # Project 1 Card
    p1_x = 80
    draw_card(cr, p1_x, card_y, col_w, card_h, top_accent=SKY)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(15)
    cr.set_source_rgb(*SKY)
    cr.move_to(p1_x + 30, card_y + 45)
    cr.show_text("PHASE 1 • PURE SEMANTICS")
    cr.set_font_size(24)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(p1_x + 30, card_y + 85)
    cr.show_text("Project 1: Semantic HTML")
    draw_wrapped_text(cr, "Core Objective: Author bulletproof, accessible web documents without any styling layer.", p1_x + 30, card_y + 120, col_w - 60, font_size=15, color=TEXT_MUTED)

    y = card_y + 190
    y = draw_bullet(cr, p1_x + 30, y, "No-CSS Constraint:", "Relying strictly on native browser semantics and default styles.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, p1_x + 30, y, "Landmark Outline:", "Header, nav, main, aside, footer for screen reader tree.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, p1_x + 30, y, "Form Validation:", "11 controls with regex patterns, eliminating blank spaces.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, p1_x + 30, y, "Tabular Semantics:", "Schedule with rowspan, colspan, scope='col/row'.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, p1_x + 30, y, "Data Minimization:", "Ethical exclusion of home address and ID numbers.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, p1_x + 30, y, "Defect Remediation:", "28-case empirical test matrix resolving 2 core bugs.", col_w - 60, bullet_color=SKY)

    # Project 2 Card
    p2_x = p1_x + col_w + 30
    draw_card(cr, p2_x, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(15)
    cr.set_source_rgb(*EMERALD)
    cr.move_to(p2_x + 30, card_y + 45)
    cr.show_text("PHASE 2 • RESPONSIVE CSS")
    cr.set_font_size(24)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(p2_x + 30, card_y + 85)
    cr.show_text("Project 2: Responsive Microsite")
    draw_wrapped_text(cr, "Core Objective: Master modern layout engines, tokens, and multi-device fluidity.", p2_x + 30, card_y + 120, col_w - 60, font_size=15, color=TEXT_MUTED)

    y = card_y + 190
    y = draw_bullet(cr, p2_x + 30, y, "Single Stylesheet:", "Zero inline styles; global design system on :root.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, p2_x + 30, y, "CSS Grid Areas:", "Named template areas (header, main, footer) for skeleton.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, p2_x + 30, y, "Auto-Fit Repeats:", "Cards dynamically collapse from 4 cols down to 1 col.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, p2_x + 30, y, "Fluid Media & Type:", "clamp() headings, aspect-ratio video, srcset/sizes images.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, p2_x + 30, y, "WCAG AA Contrast:", "All 9 text/surface pairs mathematically tested (4.5:1+).", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, p2_x + 30, y, "Box Model Audit:", "Dimension tracking verifying 0px horizontal scroll at 320px.", col_w - 60, bullet_color=EMERALD)

    # Project 3 Card
    p3_x = p2_x + col_w + 30
    draw_card(cr, p3_x, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(15)
    cr.set_source_rgb(*AMBER)
    cr.move_to(p3_x + 30, card_y + 45)
    cr.show_text("PHASE 3 • SYSTEM GOVERNANCE")
    cr.set_font_size(24)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(p3_x + 30, card_y + 85)
    cr.show_text("Project 3: Layered Design System")
    draw_wrapped_text(cr, "Core Objective: Enforce design governance using modern CSS Cascade Layers (@layer).", p3_x + 30, card_y + 120, col_w - 60, font_size=15, color=TEXT_MUTED)

    y = card_y + 190
    y = draw_bullet(cr, p3_x + 30, y, "@layer Hierarchy:", "Explicit cascade order (tokens, base, grid, components, utils).", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, p3_x + 30, y, "Zero Specificity Wars:", "Layer order supersedes selector weight; zero !important.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, p3_x + 30, y, "Component Specs:", "Multi-axis Button & Field components (variants, sizes, states).", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, p3_x + 30, y, "12-Column Grid:", "Responsive tracks with offsets (.offset-2) and spans (.col-4..12).", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, p3_x + 30, y, "Strict Governance:", "Role-named tokens only; banned 5th utility; proof pages.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, p3_x + 30, y, "Zero Page CSS:", "Complete portal implemented without a single page-level rule.", col_w - 60, bullet_color=AMBER)

    draw_footer(cr, 2, 16, "Curriculum Architecture")

def render_slide_3(cr):
    """Slide 3: Project 1 Overview — Semantic HTML Architecture"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 1 • Architectural Foundations", "Semantic HTML Architecture & Landmark Hierarchy", "HTML5 Standards", SKY)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=SKY)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Project Scope & Deliberate Constraints")

    draw_wrapped_text(cr,
        "Project 1 mandates the creation of a complete, 4-page course mini-site for 'Web Design and Development' under an absolute constraint: zero CSS permitted. Without styling, structural clarity depends entirely on valid HTML5 elements and accessibility semantics.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    y = card_y + 190
    y = draw_bullet(cr, 110, y, "Zero-CSS Constraint:", "Forces reliance on native browser user-agent styling and heading order to convey visual and operational hierarchy.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, 110, y, "4 Core HTML Pages:", "index.html (Home/Outcomes), staff.html (Instructors/TAs), schedule.html (Timetable), and register.html (Registration form).", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, 110, y, "Standalone Local Assets:", "Integrated local SVG figures (html-element.svg, book-icon.svg) and text downloads (lab-template.txt) without external dependencies.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, 110, y, "Inline Semantics:", "Rigorously utilized <abbr title='...'>, <time datetime='...'>, <em>, <cite>, <figure>, and <figcaption>.", col_w - 60, bullet_color=SKY)

    draw_code_box(cr, 110, y + 15, col_w - 60, [
        "<!-- HTML Element Structure Verified in Figure -->",
        "<figure>",
        "  <img src='html-element.svg' width='500' height='214' alt='...'>",
        "  <figcaption>An example of HTML element structure.</figcaption>",
        "</figure>"
    ], title="Semantic Figure Implementation")

    # Right Card: Landmarks & Screen Reader Tree
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=SKY)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Document Landmarks & Screen Reader Hierarchy")

    draw_wrapped_text(cr,
        "Every page establishes a standardized ARIA landmark outline inspected and validated via the Chromium Accessibility Tree. This allows assistive technologies to skip repetitive navigation and jump directly to relevant content.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["HTML Element", "ARIA Landmark", "Page Content Role"]
    data = [
        ["<header>", "banner", "Site title (h1) & course identity"],
        ["<nav aria-label='...'>", "navigation", "Main 4-link site navigation list"],
        ["<main id='...'>", "main", "Primary page content with h2 header"],
        ["<aside>", "complementary", "Secondary course alerts & instructions"],
        ["<footer>", "contentinfo", "Copyright & mailto course contact link"]
    ]
    widths = [160, 160, col_w - 60 - 320]
    end_table_y = draw_table(cr, 80 + col_w + 70, card_y + 185, col_w - 60, headers, data, widths, row_height=36)

    y2 = end_table_y + 28
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("The First Keyboard Stop: Skip Link")

    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 25, "Implementation:", "<a href='#main-content'>Skip to main content</a> placed as the first DOM node on all pages.", col_w - 60, bullet_color=SKY)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Verified Traversal:", "First Tab press focuses the link; pressing Enter updates the URL hash to #main-content; the subsequent Tab immediately activates the first interactive element inside <main>.", col_w - 60, bullet_color=SKY)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Heading Discipline:", "Strict hierarchical progression (h1 -> h2 -> h3). Exactly one h1 per document; no skipped heading levels.", col_w - 60, bullet_color=SKY)

    draw_footer(cr, 3, 16, "Project 1 • Semantic Architecture")

def render_slide_4(cr):
    """Slide 4: Project 1 Deep Dive — Accessible Form Design & Strict Validation"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 1 • Form Engineering", "Accessible Form Controls, HTML5 Validation & Ethics", "Forms & Validation", SKY)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Form Controls & Validation Specification
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=SKY)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("11 Form Controls & Validation Matrix")

    headers = ["Field Name", "Type / Control", "Validation Constraint", "Technical Rationale"]
    data = [
        ["full_name", "text", r"required, .*\S.*", "Blocks space-only submissions"],
        ["email", "email", "required", "Enforces RFC address syntax"],
        ["student_number", "text (numeric)", "[0-9]{5,10}", "Fixed 5-10 digits; identifier != number"],
        ["study_type", "radio", "required (group)", "Enforces single mutually exclusive choice"],
        ["updates", "checkbox", "none (unchecked)", "Ethical opt-in consent; no pre-check"],
        ["birth_date", "date", "none (optional)", "Native date picker; 4 keyboard stops"],
        ["phone", "tel", "none (optional)", "Triggers telephone keypad on mobile"],
        ["website", "url", "none (optional)", "Native URL format verification"],
        ["message", "textarea", "none (optional)", "Multi-line free text input"]
    ]
    widths = [135, 115, 150, col_w - 60 - 400]
    end_table_y = draw_table(cr, 110, card_y + 75, col_w - 60, headers, data, widths, row_height=33)

    y = end_table_y + 25
    y = draw_bullet(cr, 110, y, "Action Buttons:", "Submit (<button type='submit'>), Reset (<button type='reset'>), and Help (<button type='button'>).", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, 110, y, "Explicit Label Association:", "Every input utilizes matching <label for='id'> and <input id='id'>, expanding click targets and announcing labels to screen readers.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, 110, y, "Fieldset Grouping:", "Form logically segmented into <fieldset> sections ('Student details', 'Study type', 'Updates') with semantic <legend> elements.", col_w - 60, bullet_color=SKY)

    # Right Card: Submission Evidence & Data Minimization
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=SKY)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("HTTP GET Evidence & Data Minimization")

    draw_wrapped_text(cr,
        "Form submission was empirically verified using HTTP method='get' to inspect transmitted URL query parameters directly from the browser address bar.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    end_code_y = draw_code_box(cr, 80 + col_w + 70, card_y + 155, col_w - 60, [
        "// Live Browser Submission String (Announcements Checked):",
        "?full_name=Ali+Hassan&email=ali%40example.com&student_number=20261234",
        " &birth_date=&phone=&website=&study_type=regular&updates=announcements",
        " &message=Hello",
        "",
        "// Key Evidence: Action buttons (Submit, Reset, Help) omit 'name'",
        "// attributes, completely preventing transmission into the query string."
    ], title="Empirical Query String Inspection")

    y2 = end_code_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(20)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Ethical Data Minimization Rationale")

    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 25, "Data We Chose NOT to Collect:", "The form deliberately omits physical home addresses, national identity card numbers, passwords, and medical history.", col_w - 60, bullet_color=SKY)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Attack Surface Reduction:", "A leaked database cannot expose student physical residences or enable identity theft. Birth date and phone are strictly optional.", col_w - 60, bullet_color=SKY)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Respectful Defaults:", "Announcements checkbox starts unchecked by default, preventing dark-pattern involuntary student subscriptions.", col_w - 60, bullet_color=SKY)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Future Server-Side Rule:", "Client validation improves UX; real production backends must re-validate all inputs and drop empty optional fields.", col_w - 60, bullet_color=SKY)

    draw_footer(cr, 4, 16, "Project 1 • Form Validation & Ethics")

def render_slide_5(cr):
    """Slide 5: Project 1 Deep Dive — Data Tables, Tab Navigation & Defect Remediation"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 1 • Quality Assurance & Testing", "Table Semantics, 28 Test Cases & Defect Resolution", "Testing & Remediation", SKY)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Schedule Table Architecture
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=SKY)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Multi-Dimensional Data Table Semantics")

    draw_wrapped_text(cr,
        "The timetable in schedule.html was designed to test complex grid structures. It explicitly avoids using tables for visual layout and strictly models multi-dimensional course scheduling data.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Day (Rowscope)", "Time (Colscope)", "Activity", "Room"]
    data = [
        ["Sunday (rowspan=2)", "10:00 - 12:00", "Lecture", "Room 101 (rowspan=2)"],
        ["Sunday (cont.)", "12:00 - 13:00", "Discussion", "Room 101"],
        ["Tuesday", "11:00 - 13:00", "Lab Session", "Computer Lab"],
        ["Thursday", "No sessions (colspan=3 across Time, Activity, Room)", ""],
        ["Weekly Total", "3 course sessions (sample footer in <tfoot>)", ""]
    ]
    widths = [160, 140, 140, col_w - 60 - 440]
    end_table_y = draw_table(cr, 110, card_y + 175, col_w - 60, headers, data, widths, row_height=36)

    y = end_table_y + 26
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, y)
    cr.show_text("Screen Reader Association Verification")

    y = draw_bullet(cr, 110, y + 25, "Coordinate Announcement:", "The cell '11:00-13:00' is bound to column header 'Time' and row header 'Tuesday' via scope='col' and scope='row'.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, 110, y, "Shared Room Cell:", "Room 101 spans both Sunday rows, properly announced for both Lecture and Discussion sessions.", col_w - 60, bullet_color=SKY)
    y = draw_bullet(cr, 110, y, "Structural Colspan:", "Thursday row spans 3 columns to describe 'No sessions' without disrupting column balance.", col_w - 60, bullet_color=SKY)

    # Right Card: Defect Log & 28-Case Test Matrix
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=ROSE)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("28-Case Test Matrix & Defect Log")

    draw_wrapped_text(cr,
        "Testing was executed in Chromium 157 driven by automated browser scripts. The test suite identified two critical validation vulnerabilities that were successfully remediated.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["ID", "Defect Description", "Root Cause", "Remediation & Result"]
    data = [
        ["D1", "Student # accepted 4 & 11 digits", "type=number accepts any positive int", "Changed to pattern='[0-9]{5,10}' (PASS)"],
        ["D2", "Full name accepted spaces only", "required treats whitespace as valid", "Added pattern='.*\\S.*' (BLOCKED)"],
        ["D3", "Phone accepted 'abc' letters", "type=tel has no built-in regex", "Retained as optional; noted for server"]
    ]
    widths = [45, 230, 210, col_w - 60 - 485]
    end_defect_y = draw_table(cr, 80 + col_w + 70, card_y + 175, col_w - 60, headers, data, widths, row_height=40)

    y2 = end_defect_y + 26
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Key Test Cases Summary (Chromium 157)")

    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 25, "Boundary Cases 11 & 14:", "Student numbers with 4 digits and 11 digits both failed originally; now cleanly blocked by regex.", col_w - 60, bullet_color=ROSE)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Email Boundaries 6 & 8:", "Missing '@' correctly blocked; 'ali@example' valid under HTML5 standard specification.", col_w - 60, bullet_color=SKY)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Tab Traversal Pass:", "Skip link tested on all 4 pages. Full name confirmed as first control reached on register.html.", col_w - 60, bullet_color=SKY)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Native Date Complexity:", "Automated Tab testing revealed native <input type='date'> consumes 4 separate stops (month, day, year, picker).", col_w - 60, bullet_color=SKY)

    draw_footer(cr, 5, 16, "Project 1 • Testing & Defect Remediation")

def render_slide_6(cr):
    """Slide 6: Project 2 Overview — Modern Responsive Website"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 2 • Responsive Architecture", "Computing Department Responsive Microsite", "CSS Architecture", EMERALD)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Scope, Pages & Foundational Constraints")

    draw_wrapped_text(cr,
        "Project 2 transitions into responsive front-end engineering, producing an academic microsite for the Computing Department. It enforces modern CSS architecture, mobile-first design, and zero presentation styles inside the HTML markup.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    y = card_y + 195
    y = draw_bullet(cr, 110, y, "4 Integrated Web Pages:", "index.html (Department portal), programs.html (Degree tracks & gallery), contact.html (Asymmetric layout), and style-guide.html (Living design specs).", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, 110, y, "Single Shared Stylesheet:", "One unified styles.css powers all pages, maintaining strict separation of concerns with zero style='' attributes.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, 110, y, "Mobile-First Foundation:", "Base CSS written specifically for phone viewports (320px). Larger viewports enhanced via min-width media queries.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, 110, y, "Zero Fixed Page Widths:", "No rigid pixel wrappers. Container uses width: min(100% - 2rem, 72rem) with margin-inline: auto.", col_w - 60, bullet_color=EMERALD)

    draw_code_box(cr, 110, y + 20, col_w - 60, [
        "/* styles.css Architecture Summary */",
        ":root { /* 9 WCAG AA colors, 1.25 type scale, 7 spacing tokens */ }",
        "* { box-sizing: border-box; }",
        "body { display: grid; grid-template-areas: 'header' 'main' 'footer'; }",
        "@media (min-width: 35rem) { /* Single-row header alignment */ }",
        "@media (min-width: 41rem) { /* 1.5fr / 1fr Asymmetric contact layout */ }"
    ], title="Centralized Stylesheet Hierarchy")

    # Right Card: Visual Layout Evidence
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Responsive Layout System & Visual Proof")

    draw_wrapped_text(cr,
        "The site seamlessly adapts across mobile, tablet, and widescreen desktop viewports. Below is visual evidence from actual Chromium automated layout captures at 768px tablet width.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    img_path = os.path.join(PROJECT_DIR, "project 2/documentation/screens/index-768.jpg")
    draw_image(cr, img_path, 80 + col_w + 70, card_y + 160, col_w - 60, 360, border=True)

    y2 = card_y + 540
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Fluid Grid Layout:", "Auto-fit columns automatically organize news cards and gallery items into 1, 2, 3, or 4 columns based on container width.", col_w - 60, bullet_color=EMERALD)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Aspect Ratio Discipline:", "All image frames enforce aspect-ratio: 3 / 2 with object-fit: cover, preventing image stretching or reflow jumps.", col_w - 60, bullet_color=EMERALD)

    draw_footer(cr, 6, 16, "Project 2 • Responsive Architecture")

def render_slide_7(cr):
    """Slide 7: Project 2 Deep Dive — Centralized Token Architecture & WCAG AA Audit"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 2 • Design Tokens & Accessibility", "Design Token Architecture & WCAG 2.1 AA Contrast", "Tokens & Contrast", EMERALD)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Tokens on :root
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("The :root Token Engine")

    draw_wrapped_text(cr,
        "All visual primitives are defined as CSS Custom Properties on :root. This decouples design decisions from component implementations, allowing site-wide re-theming with zero markup edits.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    end_code_y = draw_code_box(cr, 110, card_y + 165, col_w - 60, [
        ":root {",
        "  /* Palette */",
        "  --ink: #172554;     --primary: #1d4ed8;   --accent: #0f766e;",
        "  --paper: #ffffff;   --surface: #eff6ff;   --border: #cbd5e1;",
        "  --muted: #475569;   --font: system-ui, sans-serif;",
        "",
        "  /* Modular Type Scale (Base 1rem, Ratio 1.25 Major Third) */",
        "  --small: .8rem;     --base: 1rem;         --step-1: 1.25rem;",
        "  --step-2: 1.5625rem; --step-3: 1.953rem;   --step-4: 2.441rem;",
        "",
        "  /* Spacing Scale (7 Structured Steps) */",
        "  --space-1: .25rem;  --space-2: .5rem;     --space-3: .75rem;",
        "  --space-4: 1rem;    --space-6: 1.5rem;    --space-8: 2rem;",
        "  --space-12: 3rem;   --radius: .75rem;",
        "}"
    ], title="Custom Properties Definition on :root")

    y = end_code_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, y)
    cr.show_text("Single-Point-of-Change Re-Theming Test")

    y = draw_bullet(cr, 110, y + 25, "Empirical Verification:", "Altering --primary once on :root instantly recolored interactive link states and buttons across index, programs, and contact from blue (#1D4ED8) to red (#B91C1C).", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, 110, y, "Zero Code Duplication:", "Spacing tokens (var(--space-X)) eliminate arbitrary margin/padding values across all components.", col_w - 60, bullet_color=EMERALD)

    # Right Card: WCAG 2.1 AA Contrast Compliance Table
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("WCAG 2.1 AA Contrast Audit (100% Pass)")

    draw_wrapped_text(cr,
        "Every text-and-background pair utilized across the site was mathematically measured with the official WCAG contrast formula. Normal text requires 4.5:1; UI borders require 3:1.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Element Pair", "Foreground / Background", "Ratio", "Verdict"]
    data = [
        ["Body Text", "Ink #172554 on White #FFFFFF", "14.69:1", "AA pass"],
        ["Header / Footer", "Ink #172554 on Surface #EFF6FF", "13.50:1", "AA pass"],
        ["Content Links", "Primary #1D4ED8 on White", "6.70:1", "AA pass"],
        ["Nav / Footer Links", "Primary #1D4ED8 on Surface", "6.16:1", "AA pass"],
        ["Eyebrow / Focus", "Accent #0F766E on White", "5.47:1", "AA pass"],
        ["Hover States", "Accent #0F766E on Surface", "5.03:1", "AA pass"],
        ["Muted Captions", "Muted #475569 on White", "7.58:1", "AA pass"],
        ["Primary Button", "White on Primary #1D4ED8", "6.70:1", "AA pass"],
        ["Skip Link Focus", "White on Ink #172554", "14.69:1", "AA pass"]
    ]
    widths = [160, 250, 90, col_w - 60 - 500]
    end_contrast_y = draw_table(cr, 80 + col_w + 70, card_y + 165, col_w - 60, headers, data, widths, row_height=36)

    y2 = end_contrast_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Audit Remediation (Defect D4)")
    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 25, "Mathematical Recalculation:", "Initial draft recorded unverified values (15.4:1 and 14.0:1). Rigorous re-calculation established actual ratios (14.69:1 and 13.50:1) and appended 4 missing component pairs.", col_w - 60, bullet_color=EMERALD)

    draw_footer(cr, 7, 16, "Project 2 • Design Tokens & Contrast")

def render_slide_8(cr):
    """Slide 8: Project 2 Deep Dive — Responsive Layout Engineering & Fluid Media"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 2 • Layout Mechanics", "CSS Grid, Flexbox & Fluid Media Engineering", "Layout Engineering", EMERALD)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: CSS Grid Named Template Areas & Breakpoint Discipline
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("CSS Grid Named Areas & Media Queries")

    draw_wrapped_text(cr,
        "The document skeleton uses named template areas. Media queries are strictly content-justified in rem units, with measurements documented in code comments.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    end_code_y = draw_code_box(cr, 110, card_y + 155, col_w - 60, [
        "body {",
        "  display: grid; grid-template-rows: auto 1fr auto;",
        "  grid-template-areas: 'header' 'main' 'footer';",
        "}",
        ".site-header { grid-area: header; }",
        "main         { grid-area: main; }",
        ".footer      { grid-area: footer; }",
        "@media (min-width: 35rem) { /* 560px: Header brand+nav on 1 row */ }",
        "@media (min-width: 41rem) { /* 656px: 1.5fr / 1fr contact layout */ }"
    ], title="Page Skeleton Architecture")

    y = end_code_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, y)
    cr.show_text("Content-Justified Breakpoints Rationale")

    y = draw_bullet(cr, 110, y + 25, "Breakpoint 1 (35rem / 560px):", "The brand name (233px), gap (16px), and nav (264px) require 513px in one row plus 32px margins (545px). Above 35rem, header and footer switch to row layout.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, 110, y, "Breakpoint 2 (41rem / 656px):", "The contact details column requires a 15rem (240px) minimum. At 41rem, the page splits into an asymmetric 1.5fr form / 1fr details layout.", col_w - 60, bullet_color=EMERALD)
    y = draw_bullet(cr, 110, y, "Max Breakpoints Constraint:", "Strictly bounded to 2 breakpoints (brief allowed up to 3), preventing media query fragmentation.", col_w - 60, bullet_color=EMERALD)

    # Right Card: Fluid Typography & Responsive Media
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Fluid Typography & Responsive Media")

    draw_wrapped_text(cr,
        "Typography and media scale fluidly across viewports using CSS clamp(), aspect-ratio boxes, and multi-candidate srcset attributes.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    end_media_y = draw_code_box(cr, 80 + col_w + 70, card_y + 155, col_w - 60, [
        "/* Fluid Headings with clamp(min, preferred, max) */",
        "h1 { font-size: clamp(var(--step-3), 6vw, var(--step-4)); }",
        "h2 { font-size: clamp(var(--step-2), 4vw, var(--step-3)); }",
        "h3 { font-size: clamp(var(--step-1), 2.5vw, var(--step-2)); }",
        "",
        "/* Aspect-Ratio Box Preventing Cumulative Layout Shifts (CLS) */",
        ".video { width: 100%; aspect-ratio: 16 / 9; border-radius: var(--radius); }",
        ".photo img { width: 100%; height: auto; aspect-ratio: 3 / 2; object-fit: cover; }"
    ], title="Fluid Type & Aspect Ratio CSS")

    y2 = end_media_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Responsive Image srcset & sizes Audit")

    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 25, "Candidate Selection:", "All 4 gallery photos supply 400w, 800w, and 1200w candidates.", col_w - 60, bullet_color=EMERALD)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Layout Alignment:", "Hand-crafted sizes attribute matches actual rendered photo column widths within 10px across 8 discrete test viewport widths.", col_w - 60, bullet_color=EMERALD)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Browser Density Adaptation:", "Browser selects 400w candidate on standard 1x displays, automatically upgrading to 800w on 2x Retina screens.", col_w - 60, bullet_color=EMERALD)

    draw_footer(cr, 8, 16, "Project 2 • Fluid Media & Breakpoints")

def render_slide_9(cr):
    """Slide 9: Project 2 Deep Dive — Box Model Audit, Defect Log & Responsive Proof"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 2 • Verification & Defect Log", "Box Model Audit, Defect Resolution & Reflow", "Verification & Audit", EMERALD)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Box Model Audit Table
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=EMERALD)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Chromium Box Model Dimension Audit")

    draw_wrapped_text(cr,
        "Measured in Chromium at a 1,400px wide window. All elements enforce box-sizing: border-box, ensuring declared borders and padding sit inside declared widths.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Component", "Declared CSS", "Rendered (1400px)", "Layout Explanation"]
    data = [
        ["Page Wrapper", "min(100% - 2rem, 72rem)", "1152 × 1242.8 px", "72rem cap wins over 1368px"],
        ["News Card", "padding 1.5rem, border 1px", "368 × 232.3 px", "3 cols: (1152-48)/3 = 368px"],
        ["Photo Card", "aspect-ratio 3/2, border 1px", "270 × 230.25 px", "4 cols: (1152-72)/4 = 270px"],
        ["Button", "min-height 2.75rem, padding", "162.8 × 44 px", "Enforces 44px WCAG touch target"],
        ["Video Box", "width 100%, aspect 16/9", "1152 × 648 px", "1152 × 9 / 16 = 648px height"]
    ]
    widths = [130, 175, 145, col_w - 60 - 450]
    end_box_y = draw_table(cr, 110, card_y + 160, col_w - 60, headers, data, widths, row_height=36)

    y = end_box_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, y)
    cr.show_text("Viewport Width Verification (Zero Horizontal Scroll)")

    v_headers = ["Viewport Width", "index.html", "programs.html", "contact.html", "Verdict"]
    v_data = [
        ["320 px (Mobile)", "320 px", "320 px", "320 px", "Pass"],
        ["768 px (Tablet)", "768 px", "768 px", "768 px", "Pass"],
        ["1400 px (Desktop)", "1400 px", "1400 px", "1400 px", "Pass"]
    ]
    v_widths = [160, 120, 130, 130, col_w - 60 - 540]
    end_v_y = draw_table(cr, 110, y + 20, col_w - 60, v_headers, v_data, v_widths, row_height=32)

    y = end_v_y + 20
    y = draw_bullet(cr, 110, y, "WCAG 1.4.10 Reflow (400% Zoom):", "Tested in 1,280px window at 400% zoom (layout viewport 320px). Zero horizontal scrolling; skip link focuses without obscuring brand.", col_w - 60, bullet_color=EMERALD)

    # Right Card: Defect Log & Image Visual
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=ROSE)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Defect Log & 400% Reflow Proof")

    d_headers = ["ID", "Defect Detected", "Root Cause & Remediation", "Result"]
    d_data = [
        ["D1", "Skip link overlaps brand name", "Fixed via .skip-link:focus + header { margin-top }", "0 px² overlap"],
        ["D2", "Photos stretched to 533px tall", "img height='533' overrode ratio; added height: auto", "3:2 preserved"],
        ["D3", "sizes attribute layout mismatch", "Rewrote sizes from measured column metrics", "Within 10px"],
        ["D4", "Two wrong contrast ratios listed", "Recalculated with WCAG math; added missing pairs", "9 pairs pass"]
    ]
    d_widths = [45, 230, 260, col_w - 60 - 535]
    end_defect_y = draw_table(cr, 80 + col_w + 70, card_y + 80, col_w - 60, d_headers, d_data, d_widths, row_height=36)

    img_path = os.path.join(PROJECT_DIR, "project 2/documentation/screens/zoom400-index.jpg")
    img_box_y = end_defect_y + 20
    draw_image(cr, img_path, 80 + col_w + 70, img_box_y, col_w - 60, 270, border=True)

    y2 = img_box_y + 285
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Defect D1 Visual Verification:", "Notice in the capture above how the focused skip link shifts the header down gracefully, leaving the brand name completely unobstructed.", col_w - 60, bullet_color=EMERALD)

    draw_footer(cr, 9, 16, "Project 2 • Box Model & Defect Audit")

def render_slide_10(cr):
    """Slide 10: Project 3 Overview — Scalable Enterprise Design System"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 3 • System Architecture", "Enterprise Design System & Component Library", "Design Systems", AMBER)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("System Philosophy & Absolute Governance")

    draw_wrapped_text(cr,
        "Project 3 establishes a production-grade Design System for the University Library. It enforces system-level architectural constraints that prevent design drift and eliminate custom page styling.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    y = card_y + 195
    y = draw_bullet(cr, 110, y, "Zero Page Stylesheets:", "Neither index.html nor reserve.html has its own CSS file. All UI rendering is 100% powered by the design system.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Zero Inline Styles:", "style='' attributes are strictly prohibited; styles cannot be authored in HTML markup.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Zero !important Usage:", "CSS specificity conflicts are resolved entirely by layer ordering, eliminating !important escalation.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Strict Utility Restraint:", "Exactly 4 utilities allowed (.mt-3, .mt-4, .mb-4, .py-5). A fifth utility is banned; components must solve layouts.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Two Proof Deliverables:", "Tested against two complete portals: index.html (Library Home Portal) and reserve.html (Study Room Reservation System).", col_w - 60, bullet_color=AMBER)

    draw_code_box(cr, 110, y + 20, col_w - 60, [
        "<!-- Standard HTML Proof Page Head Import Order -->",
        "<link rel='stylesheet' href='tokens.css'>",
        "<link rel='stylesheet' href='base.css'>",
        "<link rel='stylesheet' href='grid.css'>",
        "<link rel='stylesheet' href='components.css'>",
        "<link rel='stylesheet' href='utilities.css'>"
    ], title="Five-Layer System Imports")

    # Right Card: The 5-Layer Stylesheet Hierarchy
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("The 5-Layer Stylesheet Hierarchy")

    draw_wrapped_text(cr,
        "The architecture is segmented into five dedicated CSS modules. Each file maps to its corresponding CSS Cascade Layer, establishing clear engineering boundaries.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Layer / File", "Architectural Role", "Key Declarations Included"]
    data = [
        ["tokens.css (@layer tokens)", "Design primitives", "Role-named colors, type scale, spacing, radius, transitions"],
        ["base.css (@layer base)", "User-Agent reboot", "*, *::before box-sizing, body reset, vertical rhythm, nav reboot"],
        ["grid.css (@layer grid)", "Layout engine", "12-col responsive grid, spans (.col-4..12), offset-2, container"],
        ["components.css (@layer components)", "Reusable UI specs", "Button (primary/secondary), Field (outline/filled), DOM states"],
        ["utilities.css (@layer utilities)", "Utility restraint", "mt-3 (1rem), mt-4 (1.5rem), mb-4 (1.5rem), py-5 (3rem)"]
    ]
    widths = [220, 160, col_w - 60 - 380]
    end_table_y = draw_table(cr, 80 + col_w + 70, card_y + 175, col_w - 60, headers, data, widths, row_height=42)

    y2 = end_table_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Proof Pages Implementation")

    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 25, "Portal Verification:", "index.html uses .col-4 service blocks, offset-2 opening hours, and nested rows.", col_w - 60, bullet_color=AMBER)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Complex Reservation Form:", "reserve.html implements side-by-side .col-6 fieldsets, .field--outline and .field--filled variants, and [aria-invalid] states.", col_w - 60, bullet_color=AMBER)

    draw_footer(cr, 10, 16, "Project 3 • System Architecture")

def render_slide_11(cr):
    """Slide 11: Project 3 Deep Dive — CSS Cascade Layers (@layer)"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 3 • CSS Cascade Layers", "CSS Cascade Layers (@layer) & User-Agent Reboot", "Cascade Layers", AMBER)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Cascade Layer Ordering Mechanics
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Cascade Priority Mechanics")

    draw_wrapped_text(cr,
        "CSS Cascade Layers represent a paradigm shift in modern styling. By declaring layer order explicitly upfront, later layers override earlier layers regardless of selector specificity.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    end_code_y = draw_code_box(cr, 110, card_y + 165, col_w - 60, [
        "/* Declared Layer Order in tokens.css */",
        "@layer tokens, base, grid, components, utilities;",
        "",
        "/* Cascade Rule: Later layers WIN over earlier ones.",
        "   1. tokens     -> Global primitives (lowest cascade precedence)",
        "   2. base       -> Element reboots & normalized tags",
        "   3. grid       -> Layout rows, columns, spans, offsets",
        "   4. components -> High-level UI buttons, fields, cards",
        "   5. utilities  -> Single-purpose margin helpers (highest precedence)",
        "*/"
    ], title="Layer Precedence Declaration")

    y = end_code_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, y)
    cr.show_text("Eliminating Specificity Wars")

    y = draw_bullet(cr, 110, y + 25, "Specificity Decoupling:", "A simple class like .mt-4 in utilities automatically overrides any margin set on a component class in components, without needing !important.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Clean Selector Structure:", "Eliminates deep BEM nesting chains like .block__elem--modifier just to win specificity battles.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Predictable Maintenance:", "Developers know exactly where a rule sits in the priority tree based solely on its containing @layer block.", col_w - 60, bullet_color=AMBER)

    # Right Card: The Base Reboot Layer
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("The User-Agent Reboot (@layer base)")

    draw_wrapped_text(cr,
        "base.css provides an intentional reboot of default browser styles. Every single rule documents what user-agent default it replaces and the architectural rationale.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Reboot Target", "Browser UA Default", "Design System Replacement & Rationale"]
    data = [
        ["Box Sizing", "content-box", "*, *::before, *::after { box-sizing: border-box; } (prevents grid track overflow)"],
        ["Body Margin", "8px margin, Times font", "margin: 0, font: var(--font-family), color: var(--color-text)"],
        ["Heading Flow", "Multi-direction em margins", "margin: 0 0 var(--space-3) (establishes predictable vertical rhythm)"],
        ["Paragraph Flow", "1em top and bottom", "margin: 0 0 var(--space-3) (single bottom direction only)"],
        ["Link Styling", "Blue #0000EE, visited purple", "color: var(--color-action) with mandatory underline kept for a11y"],
        ["Navigation List", "40px left padding, bullets", "nav ul { margin: 0; padding: 0; list-style: none; display: flex; }"]
    ]
    widths = [130, 160, col_w - 60 - 290]
    end_reboot_y = draw_table(cr, 80 + col_w + 70, card_y + 165, col_w - 60, headers, data, widths, row_height=42)

    y2 = end_reboot_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Surgical Reset Principle")
    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 25, "Content Protection:", "Notice the navigation reset applies to nav ul only. Content lists (<main> ul) retain standard bullet styling, avoiding aggressive global resets.", col_w - 60, bullet_color=AMBER)

    draw_footer(cr, 11, 16, "Project 3 • Cascade Layers & Reboot")

def render_slide_12(cr):
    """Slide 12: Project 3 Deep Dive — Component Specifications (Button & Field)"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 3 • Component Specifications", "Multi-Axis Component Engineering (Button & Field)", "Component Specs", AMBER)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Button Component Spec
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Component 1: Button (.button)")

    draw_wrapped_text(cr,
        "The Button component supports actions (<button>) and navigation (<a>). It implements a multi-axis architecture: two stylistic variants, three sizes, and native DOM states.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Item", "Specification & Implementation"]
    data = [
        ["Required Markup", "<a class='button button--primary' href='...'> or <button class='button button--secondary'>"],
        ["Variants", "button--primary (solid action fill) | button--secondary (outlined action border)"],
        ["Size Axis", "button--sm (space-1/2, text-sm) | default (space-2/3, text-base) | button--lg (space-3/4, text-lg)"],
        ["DOM States", "Hover: :hover (opacity 0.85) | Disabled: :disabled (opacity 0.5, cursor: not-allowed)"],
        ["Focus Indicator", "Global :focus-visible outline (2px solid var(--color-action))"],
        ["Tokens Used", "--color-action, --color-on-action, --color-surface, --space-1..4, --radius-md"],
        ["Negative Rules", "DO NOT add .disabled class (use disabled attribute); DO NOT set custom colors in page CSS"]
    ]
    widths = [150, col_w - 60 - 150]
    end_table_y = draw_table(cr, 110, card_y + 165, col_w - 60, headers, data, widths, row_height=38)

    draw_code_box(cr, 110, end_table_y + 20, col_w - 60, [
        "/* Button CSS Implementation in @layer components */",
        ".button { display: inline-block; font-weight: var(--weight-bold); border-radius: var(--radius-md); }",
        ".button--primary   { background: var(--color-action); color: var(--color-on-action); }",
        ".button--secondary { background: var(--color-surface); color: var(--color-action); }",
        ".button--sm { padding: var(--space-1) var(--space-2); font-size: var(--text-sm); }",
        ".button--lg { padding: var(--space-3) var(--space-4); font-size: var(--text-lg); }",
        ".button:disabled { opacity: 0.5; cursor: not-allowed; }"
    ], title="components.css • Button Implementation")

    # Right Card: Field Component Spec
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Component 2: Field (.field)")

    draw_wrapped_text(cr,
        "The Field component controls text inputs, selects, and textareas. It binds directly to native accessibility states (aria-invalid) rather than custom classes.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Item", "Specification & Implementation"]
    data = [
        ["Required Markup", "<label for='id'>Label <input class='field field--outline' id='id'></label>"],
        ["Variants", "field--outline (white background, full border) | field--filled (tinted background, bottom border)"],
        ["Size Axis", "field--sm (space-1/2, text-sm) | default (space-2/3, text-base) | field--lg (space-3/4, text-lg)"],
        ["DOM States", "Disabled: :disabled (cursor: not-allowed) | Invalid: [aria-invalid='true'] (border turns danger)"],
        ["Focus Indicator", "Global :focus-visible outline (2px solid var(--color-action))"],
        ["Tokens Used", "--color-border, --color-surface, --color-surface-alt, --color-danger, --radius-sm"],
        ["Negative Rules", "DO NOT add .is-invalid class (set aria-invalid); DO NOT set field width in page CSS"]
    ]
    widths = [150, col_w - 60 - 150]
    end_field_y = draw_table(cr, 80 + col_w + 70, card_y + 165, col_w - 60, headers, data, widths, row_height=38)

    draw_code_box(cr, 80 + col_w + 70, end_field_y + 20, col_w - 60, [
        "/* Field CSS Implementation in @layer components */",
        ".field { display: block; width: 100%; margin-top: var(--space-1); border-radius: var(--radius-sm); }",
        ".field--outline { background: var(--color-surface); border: 2px solid var(--color-border); }",
        ".field--filled  { background: var(--color-surface-alt); border-bottom-color: var(--color-border); }",
        ".field--sm { padding: var(--space-1) var(--space-2); font-size: var(--text-sm); }",
        ".field--lg { padding: var(--space-3) var(--space-4); font-size: var(--text-lg); }",
        ".field[aria-invalid='true'] { border-color: var(--color-danger); }"
    ], title="components.css • Field Implementation")

    draw_footer(cr, 12, 16, "Project 3 • Component Specifications")

def render_slide_13(cr):
    """Slide 13: Project 3 Deep Dive — 12-Column Responsive Grid & Utility Restraint"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 3 • Grid & Utilities", "12-Column Layout Engine & Disciplined Utility Restraint", "Grid & Utilities", AMBER)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: 12-Column Responsive Grid
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("12-Column Mobile-First Layout Grid")

    draw_wrapped_text(cr,
        "The grid engine is strictly mobile-first. On small screens, rows collapse into a single column. Above 48rem (768px), the row activates a 12-column grid tracks system.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    end_grid_y = draw_code_box(cr, 110, card_y + 155, col_w - 60, [
        "@layer grid {",
        "  .container { max-width: 72rem; margin-inline: auto; padding-inline: var(--space-3); }",
        "  .row { display: grid; grid-template-columns: minmax(0, 1fr); gap: var(--space-3); }",
        "  @media (min-width: 48rem) {",
        "    .row { grid-template-columns: repeat(12, minmax(0, 1fr)); }",
        "    .col-4  { grid-column-end: span 4; }  /* 1/3 Width */",
        "    .col-6  { grid-column-end: span 6; }  /* 1/2 Width */",
        "    .col-8  { grid-column-end: span 8; }  /* 2/3 Width */",
        "    .col-12 { grid-column-end: span 12; } /* Full Width */",
        "    .offset-2 { grid-column-start: 3; }   /* Centers 8-col card */",
        "  }",
        "}"
    ], title="grid.css Implementation")

    y = end_grid_y + 24
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, y)
    cr.show_text("Grid Architecture Highlights")

    y = draw_bullet(cr, 110, y + 23, "Breakpoint Content Rationale:", "A service block requires ~14rem for title and action. Three blocks require 3 x 14rem = 42rem + gaps. Hence, they stack below 48rem and align side-by-side above.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "minmax(0, 1fr) Robustness:", "Allows grid tracks to shrink below content size, preventing long URLs or unbroken words from breaking grid geometry.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Offset Mechanics:", ".offset-2 sets grid-column-start: 3, automatically leaving two empty tracks to center an 8-column card on the page.", col_w - 60, bullet_color=AMBER)

    # Right Card: Disciplined Utility Restraint
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Disciplined Utility Restraint (4 Only)")

    draw_wrapped_text(cr,
        "Unlike sprawling utility frameworks that bloat CSS and bypass architecture, Project 3 strictly permits exactly four spacing utilities directly tied to the token scale.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Utility Class", "CSS Declaration", "Mapped Spacing Token", "Purpose"]
    data = [
        [".mt-3", "margin-top: var(--space-3)", "--space-3: 1rem", "Small component vertical rhythm"],
        [".mt-4", "margin-top: var(--space-4)", "--space-4: 1.5rem", "Medium section spacing"],
        [".mb-4", "margin-bottom: var(--space-4)", "--space-4: 1.5rem", "Bottom button / field separation"],
        [".py-5", "padding-block: var(--space-5)", "--space-5: 3rem", "Hero section vertical padding"]
    ]
    widths = [120, 230, 180, col_w - 60 - 530]
    end_util_y = draw_table(cr, 80 + col_w + 70, card_y + 155, col_w - 60, headers, data, widths, row_height=36)

    end_util_code = draw_code_box(cr, 80 + col_w + 70, end_util_y + 18, col_w - 60, [
        "@layer utilities {",
        "  .mt-3 { margin-top: var(--space-3); }",
        "  .mt-4 { margin-top: var(--space-4); }",
        "  .mb-4 { margin-bottom: var(--space-4); }",
        "  .py-5 { padding-block: var(--space-5); }",
        "}"
    ], title="utilities.css • The Complete File")

    y2 = end_util_code + 24
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("The Anti-Bloat Governance Rule")
    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 23, "Fifth Utility Banned:", "A 5th utility class is forbidden by governance policy. If a page requires custom layout behavior, the grid or component specifications must evolve, not ad-hoc helper classes.", col_w - 60, bullet_color=AMBER)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Cascade Order Safety:", "Because @layer utilities is declared last, utility classes effortlessly override component defaults without specificity escalation.", col_w - 60, bullet_color=AMBER)

    draw_footer(cr, 13, 16, "Project 3 • Grid & Utility Restraint")

def render_slide_14(cr):
    """Slide 14: Project 3 Deep Dive — Governance, Architectural Proof & Testing"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Project 3 • Governance & Proof", "Governance Policy, Temptations Overcome & Proof", "Governance & Proof", AMBER)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Governance Rules & Temptation Proof
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Governance Rules & Temptation Proof")

    draw_wrapped_text(cr,
        "A design system is only as strong as its governance. When building the proof pages, four distinct temptations arose to write custom page CSS. Each was successfully resolved inside the system.",
        110, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["#", "Development Temptation", "System-Enforced Resolution"]
    data = [
        ["1", "Add spacing between form label & input", "Added margin-top: var(--space-1) directly to .field in components.css"],
        ["2", "Add space above form groups & buttons", "Used existing utility classes: mt-3, mt-4, mb-4"],
        ["3", "Style navigation list as a horizontal row", "Added nav ul rule to base.css reboot layer, not a page rule"],
        ["4", "Make home page buttons different sizes", "Used the built-in size axis: button--sm and button--lg"]
    ]
    widths = [35, 270, col_w - 60 - 305]
    end_temp_y = draw_table(cr, 110, card_y + 165, col_w - 60, headers, data, widths, row_height=42)

    y = end_temp_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, y)
    cr.show_text("Design System Contribution Policy")

    y = draw_bullet(cr, 110, y + 24, "Adding a Token:", "Must be named for its role (--color-success, not --color-green). Contrast must be measured and documented (4.5:1 text, 3:1 borders). Unverified tokens are rejected.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Adding a Component:", "Must provide at least 2 variants, a size axis, DOM-driven states, and zero raw hex/pixel values. Spec sheet mandatory before merge.", col_w - 60, bullet_color=AMBER)
    y = draw_bullet(cr, 110, y, "Retiring a Component:", "Search all portals, replace with successor, purge rules, and update documentation.", col_w - 60, bullet_color=AMBER)

    # Right Card: Multi-Width Verification Suite
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=AMBER)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Multi-Width Empirical Proof (Chromium)")

    draw_wrapped_text(cr,
        "Both proof pages were verified across 3 distinct viewport widths in Chromium (scrollWidth & getBoundingClientRect). Zero horizontal scrollbar detected across all viewports.",
        80 + col_w + 70, card_y + 85, col_w - 60, font_size=15, color=TEXT_BODY)

    headers = ["Page", "320 px (Mobile)", "768 px (Tablet)", "1400 px (Desktop)"]
    data = [
        ["index.html", "4 blocks stacked in 1 col, 288px wide. 0 scrollbar (PASS)", "3 service blocks in row, 235px wide. Hours offset col 3 (PASS)", "3 service blocks in row, 363px wide. Hours 741px wide (PASS)"],
        ["reserve.html", "The 2 fieldsets stacked, 288px wide. 0 scrollbar (PASS)", "Fieldsets sit side by side, 360px wide each (PASS)", "Fieldsets sit side by side, 552px wide each (PASS)"]
    ]
    widths = [110, 210, 240, col_w - 60 - 560]
    end_proof_y = draw_table(cr, 80 + col_w + 70, card_y + 165, col_w - 60, headers, data, widths, row_height=65)

    y2 = end_proof_y + 25
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(18)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Grid Trade-Off Analysis")

    y2 = draw_bullet(cr, 80 + col_w + 70, y2 + 24, "Thirds vs 12-Column System:", "The 3 service blocks could have used repeat(3, 1fr). However, using the 12-column grid (.col-4) was a deliberate architectural choice so the entire page shares a single layout system.", col_w - 60, bullet_color=AMBER)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Offset Reusability:", "Enables the opening hours card to easily apply .offset-2 and nest a row internally without introducing separate layout rules.", col_w - 60, bullet_color=AMBER)
    y2 = draw_bullet(cr, 80 + col_w + 70, y2, "Production Takeaway:", "Uniform grid systems significantly simplify team onboarding and maintenance at scale.", col_w - 60, bullet_color=AMBER)

    draw_footer(cr, 14, 16, "Project 3 • Governance & Proof")

def render_slide_15(cr):
    """Slide 15: Cross-Project Comparative Matrix & Technical Evolution"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Synthesis & Comparison", "Cross-Project Technical Comparative Matrix", "Comparative Analysis", INDIGO)

    card_w = WIDTH - 160
    card_h = 740
    card_y = 180
    draw_card(cr, 80, card_y, card_w, card_h, top_accent=INDIGO)

    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Side-by-Side Architectural Evaluation (Projects 1, 2, and 3)")

    headers = [
        "Architectural Dimension",
        "Project 1 (Semantic HTML)",
        "Project 2 (Responsive CSS)",
        "Project 3 (Design System)"
    ]
    data = [
        [
            "Primary Objective",
            "Markup semantics, accessible document outline, and screen reader navigation.",
            "Mobile-first responsive styling, CSS Grid/Flexbox, and living style guide.",
            "Scalable design system architecture, CSS Cascade Layers, and governance."
        ],
        [
            "Styling Strategy",
            "Zero CSS permitted. 100% reliant on browser user-agent defaults.",
            "Single shared stylesheet (styles.css). Zero inline styles allowed.",
            "5-layer CSS architecture (@layer tokens..utils). Zero page CSS."
        ],
        [
            "Design Token Maturity",
            "None (browser native styling defaults only).",
            "Centralized custom properties on :root (palette, scale, spacing).",
            "Strict role-named tokens in @layer tokens (--color-action, --space-1..5)."
        ],
        [
            "Layout Mechanism",
            "Standard document flow and multi-dimensional semantic tables.",
            "Named CSS Grid template areas ('header' 'main' 'footer') & auto-fit tracks.",
            "12-column mobile-first grid engine with spans (.col-4..12) and offsets (.offset-2)."
        ],
        [
            "State Handling",
            "Native HTML5 form states (required, pattern, inputmode).",
            "CSS pseudo-classes (:hover, :focus-visible, [aria-current='page']).",
            "DOM-driven attribute states (:disabled, [aria-invalid='true']). Zero state classes."
        ],
        [
            "Responsive Strategy",
            "Fluid content flow governed by viewport meta tag.",
            "2 content-justified breakpoints in rem (35rem and 41rem).",
            "1 mobile-first grid breakpoint (48rem) + auto-collapsing single column."
        ],
        [
            "Accessibility (a11y)",
            "Skip links, ARIA landmarks, 21:1 default contrast, heading order.",
            "WCAG 2.1 AA audit (all 9 pairs pass), 400% zoom reflow, 44px targets.",
            "Built-in :focus-visible, mandatory token contrast documentation, ARIA invalid."
        ],
        [
            "Quality Assurance",
            "28-case empirical test matrix; resolved digit and whitespace defects.",
            "Chromium box model audit; resolved photo stretching and overlap defects.",
            "Multi-width proof reports; 4 development temptations resolved inside system."
        ]
    ]
    widths = [240, 480, 480, card_w - 60 - 1200]
    draw_table(cr, 110, card_y + 75, card_w - 60, headers, data, widths, row_height=70)

    draw_footer(cr, 15, 16, "Cross-Project Technical Synthesis")

def render_slide_16(cr):
    """Slide 16: Engineering Takeaways, WCAG Standards & Conclusion"""
    cr.set_source_rgb(*BG_DARK)
    cr.paint()

    draw_header(cr, "Conclusion & Best Practices", "Core Engineering Takeaways & Strategic Insights", "Portfolio Synthesis", TEAL)

    col_w = (WIDTH - 160 - 40) / 2
    card_h = 740
    card_y = 180

    # Left Card: Core Engineering Takeaways
    draw_card(cr, 80, card_y, col_w, card_h, top_accent=TEAL)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(110, card_y + 45)
    cr.show_text("Strategic Engineering Takeaways")

    y = card_y + 90
    y = draw_bullet(cr, 110, y, "1. Semantics are Irreplaceable:",
                    "Accessibility cannot be retrofitted or faked with <div> soups and CSS classes. Screen readers and keyboard navigation rely fundamentally on landmarks, heading levels, and native input attributes.",
                    col_w - 60, bullet_color=TEAL)

    y = draw_bullet(cr, 110, y + 10, "2. Content-Driven Fluidity:",
                    "Modern responsive design prioritizes fluid units (clamp(), min(), aspect-ratio, minmax()) over fragile, arbitrary device breakpoints. Layouts adapt smoothly across infinite screen sizes.",
                    col_w - 60, bullet_color=TEAL)

    y = draw_bullet(cr, 110, y + 10, "3. Cascade Layers are the Future:",
                    "CSS @layer definitively solves specificity wars and eliminates !important hacks. It allows enterprise frontend architectures to scale cleanly across teams without selector escalation.",
                    col_w - 60, bullet_color=TEAL)

    y = draw_bullet(cr, 110, y + 10, "4. Ethical Engineering & Privacy:",
                    "Data minimization is a primary engineering duty. Designing forms that refuse to collect unnecessary student data protects users far more effectively than any database security policy.",
                    col_w - 60, bullet_color=TEAL)

    y = draw_bullet(cr, 110, y + 10, "5. Strict Design Governance:",
                    "Without strict rules banning inline styles and page-specific overrides, design systems quickly erode. Systems must provide structured escape hatches (reboots, utilities) to endure.",
                    col_w - 60, bullet_color=TEAL)

    # Right Card: Repository Deliverables & Wrap-Up
    draw_card(cr, 80 + col_w + 40, card_y, col_w, card_h, top_accent=TEAL)
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, card_y + 45)
    cr.show_text("Portfolio Deliverables & Architecture Map")

    headers = ["Project Directory", "Core Deliverables Included", "Status"]
    data = [
        ["project 1/", "index, staff, schedule, register.html (4 pages + 28-case QA log)", "Complete (Pass)"],
        ["project 2/", "index, programs, contact, style-guide.html (styles.css + box audit)", "Complete (Pass)"],
        ["project 3/", "tokens, base, grid, components, utilities.css (Proof pages)", "Complete (Pass)"],
        ["project 1 (mourad)/", "Exempted / skipped per explicit user specification", "Skipped"]
    ]
    widths = [160, 420, col_w - 60 - 580]
    end_map_y = draw_table(cr, 80 + col_w + 70, card_y + 85, col_w - 60, headers, data, widths, row_height=42)

    end_summary_y = draw_code_box(cr, 80 + col_w + 70, end_map_y + 20, col_w - 60, [
        "/* Portfolio Verification Summary */",
        "[PASS] All HTML5 documents validated and accessible",
        "[PASS] WCAG 2.1 Level AA compliance verified across all color pairs",
        "[PASS] Zero horizontal scroll confirmed across 320px, 768px, and 1400px",
        "[PASS] Full keyboard navigation & skip-link functionality confirmed",
        "[PASS] Zero !important declarations across entire design system codebase"
    ], title="Quality Assurance Sign-Off")

    y2 = end_summary_y + 28
    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(24)
    cr.set_source_rgb(*TEXT_MAIN)
    cr.move_to(80 + col_w + 70, y2)
    cr.show_text("Thank You! Questions & Discussion")

    cr.select_font_face(FONT_SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(15)
    cr.set_source_rgb(*TEXT_MUTED)
    cr.move_to(80 + col_w + 70, y2 + 30)
    cr.show_text("Ready for live demonstration of Project 1, Project 2, and Project 3.")

    draw_footer(cr, 16, 16, "Portfolio Conclusion & Discussion")

# ==========================================================
# MAIN EXECUTION
# ==========================================================

def main():
    print(f"Generating presentation PDF: {OUTPUT_PDF}")
    surface = cairo.PDFSurface(OUTPUT_PDF, WIDTH, HEIGHT)
    cr = cairo.Context(surface)

    slides = [
        ("Slide 1: Cover", render_slide_1),
        ("Slide 2: Executive Summary", render_slide_2),
        ("Slide 3: Project 1 Overview", render_slide_3),
        ("Slide 4: Project 1 Form Deep Dive", render_slide_4),
        ("Slide 5: Project 1 Table & QA Deep Dive", render_slide_5),
        ("Slide 6: Project 2 Overview", render_slide_6),
        ("Slide 7: Project 2 Tokens & Contrast", render_slide_7),
        ("Slide 8: Project 2 Responsive Layout & Media", render_slide_8),
        ("Slide 9: Project 2 Box Model & Defect Log", render_slide_9),
        ("Slide 10: Project 3 Overview", render_slide_10),
        ("Slide 11: Project 3 Cascade Layers & Reboot", render_slide_11),
        ("Slide 12: Project 3 Component Specs", render_slide_12),
        ("Slide 13: Project 3 12-Col Grid & Utilities", render_slide_13),
        ("Slide 14: Project 3 Governance & Proof", render_slide_14),
        ("Slide 15: Comparative Synthesis Matrix", render_slide_15),
        ("Slide 16: Engineering Takeaways & Conclusion", render_slide_16),
    ]

    for idx, (name, render_fn) in enumerate(slides, 1):
        print(f"Rendering {idx}/16: {name}...")
        render_fn(cr)
        surface.show_page()

    surface.finish()
    print("PDF generation complete!")

if __name__ == "__main__":
    main()
