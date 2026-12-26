"""
Classic Bingo Game - Pygame GUI
Dual Theme (Light Mode & Dark Mode), crisp desktop controls (Minimize, Close),
and clean integration with game.py backend (terminal_game.py stays standalone).
"""

import math
import sys
import pygame

import game

# ---------------------------------------------------------------------------
# Window & Layout Constants
# ---------------------------------------------------------------------------
WIDTH, HEIGHT = 960, 720
TITLE_BAR_H = 40
FPS = 60

BINGO_LETTERS = ["B", "I", "N", "G", "O"]

# ---------------------------------------------------------------------------
# Theme Palettes (Light Mode = exact crisp white/black version)
# ---------------------------------------------------------------------------
LIGHT_THEME = {
    "name": "light",
    "bg": (255, 255, 255),
    "surface": (248, 248, 250),
    "card_bg": (255, 255, 255),
    "title_bg": (255, 255, 255),
    "tile_idle": (255, 255, 255),
    "border": (15, 15, 18),
    "shadow": (15, 15, 18),
    "text": (15, 15, 18),
    "text_muted": (90, 96, 110),
    "unmarked_text": (15, 15, 18),
    "bingo_unlit_bg": (255, 255, 255),
    "bingo_unlit_text": (180, 185, 196),
    "blue": (37, 99, 235),
    "blue_hover": (29, 78, 216),
    "blue_tint": (219, 234, 254),
    "purple": (124, 58, 237),
    "purple_hover": (109, 40, 217),
    "purple_tint": (237, 233, 254),
    "green": (16, 185, 129),
    "green_hover": (5, 150, 105),
    "yellow": (250, 204, 21),
    "yellow_hover": (234, 179, 8),
    "orange": (249, 115, 22),
    "red": (239, 68, 68),
    "gray_btn": (241, 245, 249),
    "gray_btn_hover": (226, 232, 240),
    "ctrl_hover": (226, 232, 240),
    "strike_outline": (15, 15, 18),
    "white": (255, 255, 255),
    "black": (15, 15, 18),
}

DARK_THEME = {
    "name": "dark",
    "bg": (14, 14, 18),
    "surface": (26, 27, 34),
    "card_bg": (24, 25, 32),
    "title_bg": (20, 21, 27),
    "tile_idle": (36, 38, 48),        # dark graphite box (not white)
    "border": (78, 82, 98),
    "shadow": (0, 0, 0),
    "text": (255, 255, 255),
    "text_muted": (156, 163, 175),
    "unmarked_text": (255, 255, 255), # white unmarked numbers
    "bingo_unlit_bg": (34, 36, 46),
    "bingo_unlit_text": (92, 96, 112),
    "blue": (59, 130, 246),
    "blue_hover": (96, 165, 250),
    "blue_tint": (30, 58, 110),
    "purple": (139, 92, 246),
    "purple_hover": (167, 139, 250),
    "purple_tint": (62, 36, 110),
    "green": (16, 185, 129),
    "green_hover": (52, 211, 153),
    "yellow": (250, 204, 21),
    "yellow_hover": (253, 224, 71),
    "orange": (249, 115, 22),
    "red": (239, 68, 68),
    "gray_btn": (42, 44, 56),
    "gray_btn_hover": (60, 64, 80),
    "ctrl_hover": (48, 50, 64),
    "strike_outline": (0, 0, 0),
    "white": (255, 255, 255),
    "black": (15, 15, 18),
}


# ---------------------------------------------------------------------------
# Helper UI Primitives
# ---------------------------------------------------------------------------
def make_font(size, bold=False):
    for name in ("segoeui", "arial", "dejavusans", None):
        if name is None:
            return pygame.font.Font(None, size)
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            if f:
                return f
        except Exception:
            continue
    return pygame.font.Font(None, size)


def draw_box(surface, rect, fill_color, border_color, shadow_color=None, border_w=3, radius=12, shadow_offset=0):
    """Draw a crisp bordered box with an optional hard offset drop shadow."""
    r = pygame.Rect(rect)
    if shadow_offset > 0 and shadow_color is not None:
        sh = r.move(shadow_offset, shadow_offset)
        pygame.draw.rect(surface, shadow_color, sh, border_radius=radius)
    pygame.draw.rect(surface, fill_color, r, border_radius=radius)
    if border_w > 0:
        pygame.draw.rect(surface, border_color, r, width=border_w, border_radius=radius)


def draw_centered_text(surface, text, font, color, center):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=center)
    surface.blit(rendered, rect)
    return rect


class Button:
    def __init__(self, rect, text, font, radius=12, shadow=4, border_w=3):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.radius = radius
        self.shadow = shadow
        self.border_w = border_w

    def is_hovered(self, pos):
        return self.rect.collidepoint(pos)

    def draw(self, surface, mouse_pos, color, hover_color, text_color, border_color, shadow_color):
        hovered = self.is_hovered(mouse_pos)
        fill = hover_color if hovered else color
        draw_rect = self.rect.move(-1, -1) if (hovered and self.shadow > 0) else self.rect
        draw_box(
            surface,
            draw_rect,
            fill_color=fill,
            border_color=border_color,
            shadow_color=shadow_color,
            border_w=self.border_w,
            radius=self.radius,
            shadow_offset=self.shadow + (1 if hovered and self.shadow > 0 else 0),
        )
        draw_centered_text(surface, self.text, self.font, text_color, draw_rect.center)


# ---------------------------------------------------------------------------
# Main GUI Application
# ---------------------------------------------------------------------------
class BingoApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Classic Bingo")

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
        self.clock = pygame.time.Clock()

        # Default to Light mode (current crisp white version)
        self.theme = LIGHT_THEME

        # Window dragging state
        self.dragging = False
        self.drag_start_mouse = (0, 0)

        # Fonts
        self.font_title = make_font(54, bold=True)
        self.font_subtitle = make_font(20, bold=True)
        self.font_h2 = make_font(32, bold=True)
        self.font_btn = make_font(24, bold=True)
        self.font_btn_sm = make_font(19, bold=True)
        self.font_bingo = make_font(36, bold=True)
        self.font_bingo_sm = make_font(22, bold=True)
        self.font_tile = make_font(32, bold=True)
        self.font_tile_sm = make_font(19, bold=True)
        self.font_body = make_font(19, bold=True)
        self.font_small = make_font(15, bold=True)
        self.font_xs = make_font(14, bold=True)

        # App state
        # Screens: "menu", "play", "handoff", "gameover"
        self.screen_name = "menu"
        self.mode = None  # "multiplayer" | "system"
        self.active_player = 1  # 1 or 2
        self.result = None  # "p1_win" | "p2_win" | "draw_both" | "draw_exhaust"
        self.last_picked = None
        self.last_picked_by = None

        # Animation timers (ms)
        self.now = 0
        self.p1_letter_anim = [0] * 5
        self.p2_letter_anim = [0] * 5
        self.prev_score1 = 0
        self.prev_score2 = 0

        # System turn timing
        self.system_thinking = False
        self.system_pick_at = 0
        self.system_flash_until = 0

        # Title bar controls: Theme toggle | Minimize | Close (NO maximize)
        ctrl_w = 48
        self.btn_close_rect = pygame.Rect(WIDTH - ctrl_w, 0, ctrl_w, TITLE_BAR_H)
        self.btn_min_rect = pygame.Rect(WIDTH - ctrl_w * 2, 0, ctrl_w, TITLE_BAR_H)
        self.btn_theme_rect = pygame.Rect(WIDTH - ctrl_w * 2 - 118, 6, 108, TITLE_BAR_H - 12)

        # Screen buttons
        self.btn_multi = Button(
            (WIDTH // 2 - 195, 336, 390, 66),
            "Multiplayer (2 Players)",
            font=self.font_btn,
        )
        self.btn_system = Button(
            (WIDTH // 2 - 195, 424, 390, 66),
            "Play with System",
            font=self.font_btn,
        )
        self.btn_handoff = Button(
            (WIDTH // 2 - 175, 426, 350, 64),
            "Show My Board",
            font=self.font_btn,
        )
        self.btn_play_again = Button(
            (WIDTH // 2 - 220, 636, 200, 52),
            "Play Again",
            font=self.font_btn_sm,
        )
        self.btn_main_menu = Button(
            (WIDTH // 2 + 20, 636, 200, 52),
            "Main Menu",
            font=self.font_btn_sm,
        )
        self.btn_back_menu = Button(
            (24, TITLE_BAR_H + 16, 110, 38),
            "← Menu",
            font=self.font_small,
            radius=10,
            shadow=3,
            border_w=2,
        )

        # Single-board geometry
        self.board_size = 415
        self.board_x = (WIDTH - self.board_size) // 2
        self.board_y = 232
        self.cell_gap = 9
        self.cell_size = (self.board_size - self.cell_gap * 4) // 5

        self.running = True

    # -----------------------------------------------------------------------
    # Theme & Title Bar Controls
    # -----------------------------------------------------------------------
    def toggle_theme(self):
        self.theme = DARK_THEME if self.theme["name"] == "light" else LIGHT_THEME

    def _minimize_window(self):
        pygame.display.iconify()

    def _draw_title_bar(self, mouse_pos):
        t = self.theme
        pygame.draw.rect(self.screen, t["title_bg"], (0, 0, WIDTH, TITLE_BAR_H))
        pygame.draw.line(self.screen, t["border"], (0, TITLE_BAR_H - 1), (WIDTH, TITLE_BAR_H - 1), 3)

        # Mini colorful app dots + title
        dot_colors = [t["blue"], t["purple"], t["yellow"], t["green"]]
        for i, col in enumerate(dot_colors):
            cx = 20 + i * 16
            cy = TITLE_BAR_H // 2
            pygame.draw.circle(self.screen, col, (cx, cy), 5)
            pygame.draw.circle(self.screen, t["border"], (cx, cy), 5, 1)

        title_surf = self.font_small.render("Classic Bingo", True, t["text"])
        self.screen.blit(title_surf, (92, (TITLE_BAR_H - title_surf.get_height()) // 2))

        # --- Theme Toggle Button (visible on EVERY screen) ---
        th_hover = self.btn_theme_rect.collidepoint(mouse_pos)
        th_fill = t["yellow"] if th_hover else t["gray_btn"]
        th_fg = t["black"] if th_hover else t["text"]
        draw_box(
            self.screen,
            self.btn_theme_rect,
            fill_color=th_fill,
            border_color=t["border"],
            border_w=2,
            radius=8,
            shadow_offset=0,
        )
        # Small sun/moon indicator circle
        icon_cx = self.btn_theme_rect.left + 16
        icon_cy = self.btn_theme_rect.centery
        if t["name"] == "light":
            pygame.draw.circle(self.screen, t["black"], (icon_cx, icon_cy), 6)
            pygame.draw.circle(self.screen, th_fill, (icon_cx + 3, icon_cy - 2), 4)
            label = "Dark"
        else:
            pygame.draw.circle(self.screen, t["yellow"] if not th_hover else t["black"], (icon_cx, icon_cy), 6)
            label = "Light"
        draw_centered_text(
            self.screen,
            label,
            self.font_xs,
            th_fg,
            (self.btn_theme_rect.centerx + 8, self.btn_theme_rect.centery),
        )

        # --- Minimize button ---
        min_hover = self.btn_min_rect.collidepoint(mouse_pos)
        if min_hover:
            pygame.draw.rect(self.screen, t["ctrl_hover"], self.btn_min_rect)
        pygame.draw.line(
            self.screen,
            t["border"],
            (self.btn_min_rect.left, 0),
            (self.btn_min_rect.left, TITLE_BAR_H),
            2,
        )
        mcx, mcy = self.btn_min_rect.center
        pygame.draw.line(self.screen, t["text"], (mcx - 7, mcy + 4), (mcx + 7, mcy + 4), 2)

        # --- Close button ---
        close_hover = self.btn_close_rect.collidepoint(mouse_pos)
        if close_hover:
            pygame.draw.rect(self.screen, t["red"], self.btn_close_rect)
        pygame.draw.line(
            self.screen,
            t["border"],
            (self.btn_close_rect.left, 0),
            (self.btn_close_rect.left, TITLE_BAR_H),
            2,
        )
        ccx, ccy = self.btn_close_rect.center
        x_col = t["white"] if close_hover else t["text"]
        pygame.draw.line(self.screen, x_col, (ccx - 6, ccy - 6), (ccx + 6, ccy + 6), 2)
        pygame.draw.line(self.screen, x_col, (ccx + 6, ccy - 6), (ccx - 6, ccy + 6), 2)

    # -----------------------------------------------------------------------
    # Game Flow Control
    # -----------------------------------------------------------------------
    def start_game(self, mode):
        self.mode = mode
        game.reset_game()
        self.active_player = 1
        self.result = None
        self.last_picked = None
        self.last_picked_by = None
        self.prev_score1 = 0
        self.prev_score2 = 0
        self.p1_letter_anim = [0] * 5
        self.p2_letter_anim = [0] * 5
        self.system_thinking = False
        self.system_pick_at = 0
        self.system_flash_until = 0
        self.screen_name = "play"

    def _update_letter_animations(self):
        s1 = min(5, game.get_score(1))
        s2 = min(5, game.get_score(2))
        for i in range(self.prev_score1, s1):
            self.p1_letter_anim[i] = self.now
        for i in range(self.prev_score2, s2):
            self.p2_letter_anim[i] = self.now
        self.prev_score1 = s1
        self.prev_score2 = s2

    def _handle_number_pick(self, num, picker):
        if not game.bingo1(num):
            return

        self.last_picked = num
        self.last_picked_by = picker

        outcome = game.evaluate_turn()
        self._update_letter_animations()

        if outcome != "continue":
            self.result = outcome
            self.system_thinking = False
            self.screen_name = "gameover"
            return

        if self.mode == "multiplayer":
            self.active_player = 2 if self.active_player == 1 else 1
            self.screen_name = "handoff"
        else:
            if picker == 1:
                self.active_player = 2
                self.system_thinking = True
                self.system_pick_at = self.now + 750
            else:
                self.active_player = 1
                self.system_thinking = False
                self.system_flash_until = self.now + 1200

    def _get_cell_rect(self, row, col):
        x = self.board_x + col * (self.cell_size + self.cell_gap)
        y = self.board_y + row * (self.cell_size + self.cell_gap)
        return pygame.Rect(x, y, self.cell_size, self.cell_size)

    def _cell_center(self, row, col, bx, by, cell_size, gap):
        return (
            bx + col * (cell_size + gap) + cell_size // 2,
            by + row * (cell_size + gap) + cell_size // 2,
        )

    # -----------------------------------------------------------------------
    # Drawing Helpers
    # -----------------------------------------------------------------------
    def draw_bingo_strip(self, player, cx, cy, size="lg"):
        t = self.theme
        score = min(5, game.get_score(player))
        anims = self.p1_letter_anim if player == 1 else self.p2_letter_anim

        box = 52 if size == "lg" else 36
        gap = 14 if size == "lg" else 8
        total_w = 5 * box + 4 * gap
        start_x = cx - total_w // 2
        font = self.font_bingo if size == "lg" else self.font_bingo_sm

        for i, letter in enumerate(BINGO_LETTERS):
            lit = i < score
            scale = 1.0
            if lit and anims[i] > 0:
                elapsed = self.now - anims[i]
                if elapsed < 450:
                    prog = elapsed / 450.0
                    scale = 1.0 + 0.28 * math.sin(prog * math.pi)

            cur = int(box * scale)
            rect = pygame.Rect(0, 0, cur, cur)
            rect.center = (start_x + i * (box + gap) + box // 2, cy)

            if lit:
                draw_box(
                    self.screen,
                    rect,
                    fill_color=t["yellow"],
                    border_color=t["border"],
                    shadow_color=t["shadow"],
                    border_w=3,
                    radius=10,
                    shadow_offset=3,
                )
                draw_centered_text(self.screen, letter, font, t["black"], rect.center)
            else:
                draw_box(
                    self.screen,
                    rect,
                    fill_color=t["bingo_unlit_bg"],
                    border_color=t["border"],
                    border_w=2,
                    radius=10,
                    shadow_offset=0,
                )
                draw_centered_text(self.screen, letter, font, t["bingo_unlit_text"], rect.center)

    def draw_board(self, arena, marked, bx, by, cell_size, gap, accent, tint, interactive=False, mouse_pos=(0, 0), small=False):
        t = self.theme
        font = self.font_tile_sm if small else self.font_tile
        completed_patterns = game.get_completed_patterns(marked)

        completed_cells = set()
        for pat in completed_patterns:
            completed_cells.update(pat)

        # Outer box container with drop shadow
        board_px = cell_size * 5 + gap * 4
        pad = 12 if small else 16
        frame = pygame.Rect(bx - pad, by - pad, board_px + pad * 2, board_px + pad * 2)
        draw_box(
            self.screen,
            frame,
            fill_color=t["card_bg"],
            border_color=t["border"],
            shadow_color=t["shadow"],
            border_w=3 if small else 4,
            radius=16,
            shadow_offset=5 if small else 7,
        )

        for r in range(5):
            for c in range(5):
                val = arena[r][c]
                is_marked = marked[r][c]
                is_last = (val == self.last_picked)
                is_complete = (r, c) in completed_cells

                rect = pygame.Rect(
                    bx + c * (cell_size + gap),
                    by + r * (cell_size + gap),
                    cell_size,
                    cell_size,
                )

                hovered = interactive and not is_marked and rect.collidepoint(mouse_pos)

                if is_marked:
                    if is_complete:
                        fill = t["yellow"]
                        text_col = t["black"]
                    elif is_last:
                        fill = t["orange"]
                        text_col = t["white"]
                    else:
                        fill = t["green"]
                        text_col = t["white"]
                    b_col = t["border"]
                    bw = 2 if small else 3
                else:
                    fill = tint if hovered else t["tile_idle"]
                    text_col = t["white"] if (hovered and t["name"] == "dark") else (accent if hovered else t["unmarked_text"])
                    b_col = accent if hovered else t["border"]
                    bw = 2 if small else (3 if hovered else 2)

                draw_box(
                    self.screen,
                    rect,
                    fill_color=fill,
                    border_color=b_col,
                    border_w=bw,
                    radius=8 if small else 10,
                    shadow_offset=0,
                )
                draw_centered_text(self.screen, str(val), font, text_col, rect.center)

        # Bold strike lines over completed patterns
        line_w = 4 if small else 7
        for pat in completed_patterns:
            p_start = self._cell_center(pat[0][0], pat[0][1], bx, by, cell_size, gap)
            p_end = self._cell_center(pat[-1][0], pat[-1][1], bx, by, cell_size, gap)
            pygame.draw.line(self.screen, t["strike_outline"], p_start, p_end, line_w + 4)
            pygame.draw.line(self.screen, t["yellow"], p_start, p_end, line_w)

    # -----------------------------------------------------------------------
    # Screens
    # -----------------------------------------------------------------------
    def render_menu(self, mouse_pos):
        t = self.theme
        self.screen.fill(t["bg"])

        # Colorful animated BINGO title tiles
        bx = WIDTH // 2
        box, gap = 68, 16
        start_x = bx - (5 * box + 4 * gap) // 2
        tile_colors = [t["blue"], t["yellow"], t["green"], t["purple"], t["orange"]]
        text_colors = [t["white"], t["black"], t["white"], t["white"], t["white"]]
        for i, ch in enumerate(BINGO_LETTERS):
            phase = (self.now / 650.0) + i * 0.55
            y_off = int(math.sin(phase) * 6)
            rect = pygame.Rect(start_x + i * (box + gap), 118 + y_off, box, box)
            draw_box(
                self.screen,
                rect,
                fill_color=tile_colors[i],
                border_color=t["border"],
                shadow_color=t["shadow"],
                border_w=4,
                radius=14,
                shadow_offset=5,
            )
            draw_centered_text(self.screen, ch, self.font_title, text_colors[i], rect.center)

        draw_centered_text(self.screen, "CLASSIC 5×5 BINGO", self.font_subtitle, t["text_muted"], (WIDTH // 2, 232))
        draw_centered_text(self.screen, "Choose a Game Mode", self.font_h2, t["text"], (WIDTH // 2, 286))

        self.btn_multi.draw(self.screen, mouse_pos, t["blue"], t["blue_hover"], t["white"], t["border"], t["shadow"])
        self.btn_system.draw(self.screen, mouse_pos, t["purple"], t["purple_hover"], t["white"], t["border"], t["shadow"])

        # Fair Play Rules box
        note_rect = pygame.Rect(WIDTH // 2 - 280, 528, 560, 128)
        draw_box(
            self.screen,
            note_rect,
            fill_color=t["surface"],
            border_color=t["border"],
            shadow_color=t["shadow"],
            border_w=3,
            radius=14,
            shadow_offset=5,
        )
        lines = [
            "Fair Play Rules",
            "• Only the active player's board is shown during each turn.",
            "• Selected numbers mark universally on both players' boards.",
            "• First to complete 5 lines wins (simultaneous = draw).",
        ]
        for idx, line in enumerate(lines):
            f = self.font_btn_sm if idx == 0 else self.font_small
            c = t["text"] if idx == 0 else t["text_muted"]
            draw_centered_text(self.screen, line, f, c, (WIDTH // 2, 554 + idx * 25))

    def render_play(self, mouse_pos):
        t = self.theme
        self.screen.fill(t["bg"])
        self.btn_back_menu.draw(self.screen, mouse_pos, t["gray_btn"], t["yellow"], t["text"] if not self.btn_back_menu.is_hovered(mouse_pos) else t["black"], t["border"], t["shadow"])

        display_player = 1 if self.mode == "system" else self.active_player
        accent = t["blue"] if display_player == 1 else t["purple"]
        tint = t["blue_tint"] if display_player == 1 else t["purple_tint"]

        if self.mode == "system":
            header = "Your Arena (Player 1)"
            if self.system_thinking:
                sub = "System is choosing a number..."
                sub_col = t["purple"]
            elif self.now < self.system_flash_until and self.last_picked_by == 2:
                sub = f"System picked {self.last_picked} — Marked on both boards! Your turn."
                sub_col = t["orange"]
            else:
                sub = "Click any unmarked number to play"
                sub_col = t["text_muted"]
        else:
            header = f"Player {display_player}'s Arena"
            sub = f"Click any unmarked number  •  Turn: Player {display_player}"
            sub_col = t["text_muted"]

        draw_centered_text(self.screen, header, self.font_h2, accent, (WIDTH // 2, 74))

        # Active player's BINGO progress (opponent's stays hidden for fairness)
        self.draw_bingo_strip(display_player, WIDTH // 2, 134, size="lg")
        draw_centered_text(self.screen, sub, self.font_body, sub_col, (WIDTH // 2, 190))

        arena = game.player1_arena if display_player == 1 else game.player2_arena
        marked = game.player1_marked if display_player == 1 else game.player2_marked
        interactive = not self.system_thinking

        self.draw_board(
            arena,
            marked,
            self.board_x,
            self.board_y,
            self.cell_size,
            self.cell_gap,
            accent,
            tint,
            interactive=interactive,
            mouse_pos=mouse_pos,
            small=False,
        )

        # Footer pill
        marked_count = len(game.overall_marked)
        last_txt = f"Last picked: {self.last_picked}" if self.last_picked is not None else "Last picked: —"
        footer_rect = pygame.Rect(WIDTH // 2 - 290, 668, 580, 34)
        draw_box(self.screen, footer_rect, fill_color=t["surface"], border_color=t["border"], border_w=2, radius=10)
        draw_centered_text(
            self.screen,
            f"Marked: {marked_count} / 25    •    {last_txt}    •    Lines: {game.get_score(display_player)} / 5",
            self.font_small,
            t["text"],
            footer_rect.center,
        )

    def render_handoff(self, mouse_pos):
        t = self.theme
        self.screen.fill(t["bg"])
        self.btn_back_menu.draw(self.screen, mouse_pos, t["gray_btn"], t["yellow"], t["text"] if not self.btn_back_menu.is_hovered(mouse_pos) else t["black"], t["border"], t["shadow"])

        next_p = self.active_player
        prev_p = 2 if next_p == 1 else 1
        accent = t["blue"] if next_p == 1 else t["purple"]
        hover = t["blue_hover"] if next_p == 1 else t["purple_hover"]

        card = pygame.Rect(WIDTH // 2 - 285, 198, 570, 340)
        draw_box(self.screen, card, fill_color=t["card_bg"], border_color=t["border"], shadow_color=t["shadow"], border_w=4, radius=18, shadow_offset=8)

        badge = pygame.Rect(WIDTH // 2 - 170, 232, 340, 40)
        draw_box(self.screen, badge, fill_color=t["yellow"], border_color=t["border"], border_w=2, radius=10)
        draw_centered_text(self.screen, f"Player {prev_p} selected {self.last_picked}", self.font_body, t["black"], badge.center)

        draw_centered_text(self.screen, "Marked universally on both boards!", self.font_small, t["text_muted"], (WIDTH // 2, 294))
        draw_centered_text(self.screen, f"Pass to Player {next_p}", self.font_h2, accent, (WIDTH // 2, 352))
        draw_centered_text(self.screen, "Other player's board is hidden for fairness.", self.font_small, t["text_muted"], (WIDTH // 2, 392))

        self.btn_handoff.text = f"Show Player {next_p}'s Board"
        self.btn_handoff.draw(self.screen, mouse_pos, accent, hover, t["white"], t["border"], t["shadow"])

    def render_gameover(self, mouse_pos):
        t = self.theme
        self.screen.fill(t["bg"])

        p2_label = "System" if self.mode == "system" else "Player 2"

        if self.result == "p1_win":
            headline = "Player 1 Wins!  BINGO!"
            banner_bg = t["blue"]
            banner_fg = t["white"]
        elif self.result == "p2_win":
            headline = f"{p2_label} Wins!  BINGO!"
            banner_bg = t["purple"]
            banner_fg = t["white"]
        elif self.result == "draw_both":
            headline = "Draw! Both Players Hit BINGO!"
            banner_bg = t["yellow"]
            banner_fg = t["black"]
        else:
            headline = "Draw! All 25 Numbers Marked."
            banner_bg = t["yellow"]
            banner_fg = t["black"]

        banner = pygame.Rect(WIDTH // 2 - 290, 62, 580, 52)
        draw_box(self.screen, banner, fill_color=banner_bg, border_color=t["border"], shadow_color=t["shadow"], border_w=3, radius=12, shadow_offset=4)
        draw_centered_text(self.screen, headline, self.font_h2, banner_fg, banner.center)

        draw_centered_text(
            self.screen,
            f"Final move: {self.last_picked}  •  Total marked: {len(game.overall_marked)} / 25  •  Boards revealed",
            self.font_small,
            t["text_muted"],
            (WIDTH // 2, 134),
        )

        # Reveal BOTH boards side-by-side
        small_cell = 56
        small_gap = 7
        small_board = small_cell * 5 + small_gap * 4  # 308 px
        left_bx = WIDTH // 2 - small_board - 44
        right_bx = WIDTH // 2 + 44
        by = 278

        draw_centered_text(self.screen, f"Player 1  ({game.get_score(1)} lines)", self.font_btn_sm, t["blue"], (left_bx + small_board // 2, 178))
        self.draw_bingo_strip(1, left_bx + small_board // 2, 224, size="sm")
        self.draw_board(game.player1_arena, game.player1_marked, left_bx, by, small_cell, small_gap, t["blue"], t["blue_tint"], small=True)

        draw_centered_text(self.screen, f"{p2_label}  ({game.get_score(2)} lines)", self.font_btn_sm, t["purple"], (right_bx + small_board // 2, 178))
        self.draw_bingo_strip(2, right_bx + small_board // 2, 224, size="sm")
        self.draw_board(game.player2_arena, game.player2_marked, right_bx, by, small_cell, small_gap, t["purple"], t["purple_tint"], small=True)

        self.btn_play_again.draw(self.screen, mouse_pos, t["green"], t["green_hover"], t["white"], t["border"], t["shadow"])
        self.btn_main_menu.draw(self.screen, mouse_pos, t["yellow"], t["yellow_hover"], t["black"], t["border"], t["shadow"])

    # -----------------------------------------------------------------------
    # Event Handling & Main Loop
    # -----------------------------------------------------------------------
    def handle_click(self, pos):
        # Title bar controls (always active on every screen)
        if self.btn_close_rect.collidepoint(pos):
            self.running = False
            return
        if self.btn_min_rect.collidepoint(pos):
            self._minimize_window()
            return
        if self.btn_theme_rect.collidepoint(pos):
            self.toggle_theme()
            return

        if self.screen_name == "menu":
            if self.btn_multi.is_hovered(pos):
                self.start_game("multiplayer")
            elif self.btn_system.is_hovered(pos):
                self.start_game("system")
            return

        if self.screen_name in ("play", "handoff") and self.btn_back_menu.is_hovered(pos):
            game.Game_on = False
            self.screen_name = "menu"
            return

        if self.screen_name == "handoff":
            if self.btn_handoff.is_hovered(pos):
                self.screen_name = "play"
            return

        if self.screen_name == "play":
            if self.system_thinking:
                return
            display_player = 1 if self.mode == "system" else self.active_player
            arena = game.player1_arena if display_player == 1 else game.player2_arena
            marked = game.player1_marked if display_player == 1 else game.player2_marked

            for r in range(5):
                for c in range(5):
                    if marked[r][c]:
                        continue
                    if self._get_cell_rect(r, c).collidepoint(pos):
                        self._handle_number_pick(arena[r][c], display_player)
                        return
            return

        if self.screen_name == "gameover":
            if self.btn_play_again.is_hovered(pos):
                self.start_game(self.mode)
            elif self.btn_main_menu.is_hovered(pos):
                self.screen_name = "menu"

    def run(self):
        while self.running:
            self.now = pygame.time.get_ticks()
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = event.pos
                    if (
                        pos[1] < TITLE_BAR_H
                        and not self.btn_min_rect.collidepoint(pos)
                        and not self.btn_close_rect.collidepoint(pos)
                        and not self.btn_theme_rect.collidepoint(pos)
                    ):
                        try:
                            win = pygame.Window.from_display_module()
                            self.dragging = True
                            self.drag_start_mouse = (
                                win.position[0] + pos[0],
                                win.position[1] + pos[1],
                            )
                        except Exception:
                            self.dragging = False
                    else:
                        self.handle_click(pos)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self.dragging = False
                elif event.type == pygame.MOUSEMOTION and self.dragging:
                    try:
                        win = pygame.Window.from_display_module()
                        cur_abs = (win.position[0] + event.pos[0], win.position[1] + event.pos[1])
                        dx = cur_abs[0] - self.drag_start_mouse[0]
                        dy = cur_abs[1] - self.drag_start_mouse[1]
                        win.position = (win.position[0] + dx, win.position[1] + dy)
                        self.drag_start_mouse = (
                            win.position[0] + event.pos[0],
                            win.position[1] + event.pos[1],
                        )
                    except Exception:
                        self.dragging = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if self.screen_name != "menu":
                        game.Game_on = False
                        self.screen_name = "menu"

            # Execute delayed System move in single-player mode
            if self.screen_name == "play" and self.mode == "system" and self.system_thinking:
                if self.now >= self.system_pick_at:
                    choice = game.get_system_choice()
                    if choice is not None:
                        self._handle_number_pick(choice, 2)

            if self.screen_name == "menu":
                self.render_menu(mouse_pos)
            elif self.screen_name == "play":
                self.render_play(mouse_pos)
            elif self.screen_name == "handoff":
                self.render_handoff(mouse_pos)
            elif self.screen_name == "gameover":
                self.render_gameover(mouse_pos)

            self._draw_title_bar(mouse_pos)
            pygame.draw.rect(self.screen, self.theme["border"], (0, 0, WIDTH, HEIGHT), 3)

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    BingoApp().run()
