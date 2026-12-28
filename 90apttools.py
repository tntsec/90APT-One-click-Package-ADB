# -*- coding: utf-8 -*-
"""90APT一键包ADBv5.2

界面风格：Fluent 11 · 柔光玻璃（单窗口 App Shell：顶栏 → 左参数卡片 + 右状态卡片 → 底部状态栏）
功能：管理员提权 → 选择软件（调试模式 / 德赛西威ADB）→ 复制对应 APK 为 html/3.0.apk
→ 写入 hosts(192.168.137.1 dzsms.gwm.com.cn) → 启动 nginx(80/443) → 一键关闭回滚。
"""

import ctypes
import datetime
import os
import shutil
import subprocess
import sys
import tempfile

import tkinter as tk
from tkinter import font as tkfont, messagebox


# --------------------------------------------------------------------------
# Fluent 11 · 柔光玻璃 设计令牌（D:/work/UI_STYLE_GUIDE_FLUENT.md）
# --------------------------------------------------------------------------
FONT_FAMILY = "Microsoft YaHei UI"
MONO_FAMILY = "Consolas"

BG_SOLID = "#F0F1FB"                    # 卡片画布底（与渐变底色近似）
BG_TOP, BG_MID, BG_BOT = "#EDF1FB", "#F2EFFA", "#EEF4FB"
HEADER_BG = "#F7F9FE"                   # 顶栏（半透明白 55% 近似）
CARD_BG = "#FFFFFF"
BORDER = "#DCE0EC"
BORDER_INPUT = "#CACFDA"
DIVIDER = "#EEEFF1"
ROW_ALT = "#F8F9FA"
HEAD_BG = "#F7F8FB"
DETAIL_BG = "#F8F8F9"
PILL_BG = "#FAFBFE"

TEXT = "#18181B"
TEXT_SECONDARY = "#52525B"
SLATE = "#6B6B76"
MUTED = "#9A9AA6"

PRIMARY = "#5B5BD6"
PRIMARY_HOVER = "#4C4CC4"
PRIMARY_ACTIVE = "#4141B0"
PRIMARY_DISABLED = "#C3C4F0"
PRIMARY_SOFT = "#EEF0FF"
SELECT_BG = "#E4E7FF"

SEG_BG, SEG_SEL_BG, SEG_SEL_FG, SEG_SEL_BORDER = "#F1F2F8", "#FFFFFF", "#4C4CC4", "#E6E8F0"

GREEN, GREEN_DARK, GREEN_SOFT = "#0E9F6E", "#0B7F58", "#E6F6F0"
AMBER, AMBER_DARK, AMBER_SOFT = "#C27803", "#B45309", "#FDF3E1"
RED, RED_DARK, RED_SOFT = "#D64545", "#C53030", "#FBEAEA"
NEUTRAL_SOFT = "#F1F2F6"

R_CARD, R_CTL = 10, 6

_UI_SCALE = 1.0


def px(n):
    """逻辑像素 → 物理像素（随 DPI 缩放）。"""
    return max(1, int(round(n * _UI_SCALE)))


def fnt(size, weight="normal"):
    return (FONT_FAMILY, size, weight)


def mono_fnt(size, weight="normal"):
    return (MONO_FAMILY, size, weight)


def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def run_as_admin():
    """以管理员身份重新拉起自身；成功拉起返回 True。"""
    if is_admin():
        return True
    try:
        if getattr(sys, "frozen", False):
            params = subprocess.list2cmdline(sys.argv[1:])
            exe = sys.executable
        else:
            params = subprocess.list2cmdline(sys.argv)
            exe = sys.executable
        rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
        return int(rc) > 32
    except Exception:
        return False


def is_running_in_archive():
    """检测是否在压缩包内直接运行（压缩软件临时解压目录特征）。"""
    if not getattr(sys, "frozen", False):
        return False
    try:
        exe = os.path.normcase(os.path.abspath(sys.executable))
        temp_root = os.path.normcase(os.path.abspath(tempfile.gettempdir()))
        if not exe.startswith(temp_root + os.sep):
            return False
        rel = exe[len(temp_root):].strip("\\/")
        top = rel.split(os.sep)[0].lower() if rel else ""
        markers = (
            "rar$", "7z", "bandi", "360zip", "360se", "haozip", "2345",
            "winrar", "wrar", "uniextract", "temp1_", "zip$", "bnz",
        )
        return any(top.startswith(mk) for mk in markers)
    except Exception:
        return False


# --------------------------------------------------------------------------
# 版权声明 / 路径与常量
# --------------------------------------------------------------------------
COPYRIGHT_TEXT = (
    "本文和工具不是为了让“车友”在使用车机时，自己进行破解使用。然而，我认为每个人都应该有测试和备份自己车机程序的选择。"
    "本文原理和工具完全免费，仅供研究车机原理测试使用，任何个人和组织不得以任何形式进行出售，任何商业行为与我本人没有任何关系，"
    "并非我的本意。如果你车机有任何问题，请前往长城4S店处理。\n\n"
    "本人不鼓励自行破解，对于不正确的使用，请自行承担责任。我不会同意以任何形式进行车机破解和不负责任的非法使用。"
    "当且仅当你拥有了软件的完整副本时，那么你可以将这些程序用于备份目的，且仅用于备份目的。"
    "最终用户许可协议(EULA)的影响如何，还有待观察，它不能取代法律，请务必牢记。"
    "此外，不对使用工具可能发生的损失或任何数据错误承担任何责任。\n\n"
    "如果你使用本工具，则表示你自动同意上述书面协议，因此，有关 EULA 影响的任何责任和后果请自负。"
    "根据《计算机软件保护条例》的第十七条规定：为了学习和研究软件内含的设计思想和原理，通过安装、显示、传输或者存储软件等方式使用软件的，"
    "可以不经软件著作权人许可，不向其支付报酬。本文和工具作为原理研究、交流使用，完全免费，任何人不得用于商业用途，"
    "且下载后请务必于 24 小时内删除，如果是付费获得，那么你肯定被骗了！！！\n\n"
    "计算机软件保护条例\n"
    "https://www.gov.cn/gongbao/content/2013/content_2339471.htm"
)


if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ICON_PATH = os.path.join(getattr(sys, "_MEIPASS", BASE_DIR), "icon.ico")
HTML_DIR = os.path.join(BASE_DIR, "html")
NGINX_EXE = os.path.join(BASE_DIR, "nginx.exe")
LOG_DIR = os.path.join(BASE_DIR, "logs")
HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"
TARGET_ENTRY = "192.168.137.1 dzsms.gwm.com.cn"
# 软件选项 → 源文件名候选（按顺序回退匹配）
APK_SOURCE = {
    "调试模式": ("调试模式.apk", "安波福.apk"),
    "德赛西威ADB": ("德赛西威ADB.apk", "德赛西威无线ADB.apk", "华阳.apk"),
}

APK_TARGET = os.path.join(HTML_DIR, "3.0.apk")
APK_URL_TEXT = "dzsms.gwm.com.cn/3.0.apk"


def resolve_apk(selected):
    """返回 (实际使用的文件名, 绝对路径)；均不存在时路径为 None。"""
    candidates = APK_SOURCE.get(selected, ())
    for name in candidates:
        path = os.path.join(HTML_DIR, name)
        if os.path.isfile(path):
            return name, path
    return (candidates[0] if candidates else "", None)

CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0
SUBPROC_ENC = "mbcs" if os.name == "nt" else "utf-8"


# --------------------------------------------------------------------------
# 绘制辅助
# --------------------------------------------------------------------------
def _hex_to_rgb(c):
    return int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)


def mix_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a, b = _hex_to_rgb(c1), _hex_to_rgb(c2)
    return "#%02X%02X%02X" % tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def round_rect(canvas, x0, y0, x1, y1, r, **kw):
    r = max(0.0, min(float(r), (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    pts = [
        x0 + r, y0, x1 - r, y0,
        x1, y0, x1, y0 + r,
        x1, y1 - r, x1, y1,
        x1 - r, y1, x0 + r, y1,
        x0, y1, x0, y1 - r,
        x0, y0 + r, x0, y0,
    ]
    return canvas.create_polygon(pts, smooth=True, splinesteps=36, **kw)


class GradientBackground(tk.Canvas):
    """窗口底：冷蓝 → 淡紫 → 冷蓝渐变（按行插值近似 135° 渐变）。"""

    def __init__(self, master):
        super().__init__(master, highlightthickness=0, bd=0, bg=BG_BOT)
        self._job = None
        self.bind("<Configure>", self._schedule)

    def _schedule(self, _event=None):
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(20, self._redraw)

    def _redraw(self):
        self._job = None
        w, h = self.winfo_width(), self.winfo_height()
        if w < 2 or h < 2:
            return
        self.delete("all")
        step = 2
        for y in range(0, h, step):
            t = y / max(1, h - 1)
            if t < 0.55:
                color = mix_color(BG_TOP, BG_MID, t / 0.55)
            else:
                color = mix_color(BG_MID, BG_BOT, (t - 0.55) / 0.45)
            self.create_line(0, y, w, y, fill=color, width=step + 1)


# --------------------------------------------------------------------------
# 基础控件
# --------------------------------------------------------------------------
class ToolTip:
    """深色 Tooltip：延迟 450ms，靠近右缘自动左移。"""

    def __init__(self, widget, text_getter, delay=450):
        self.widget = widget
        self.text_getter = text_getter
        self.delay = delay
        self._after = None
        self._tip = None
        widget.bind("<Enter>", self._on_enter, add="+")
        widget.bind("<Leave>", self._on_leave, add="+")
        widget.bind("<ButtonPress>", self._on_leave, add="+")

    def _on_enter(self, _event=None):
        self._cancel()
        self._after = self.widget.after(self.delay, self._show)

    def _on_leave(self, _event=None):
        self._cancel()
        self._hide()

    def _cancel(self):
        if self._after:
            try:
                self.widget.after_cancel(self._after)
            except Exception:
                pass
            self._after = None

    def _show(self):
        self._after = None
        text = self.text_getter() if callable(self.text_getter) else str(self.text_getter)
        if not text:
            return
        self._hide()
        tip = tk.Toplevel(self.widget)
        tip.wm_overrideredirect(True)
        tip.configure(bg=TEXT)
        lbl = tk.Label(tip, text=text, bg=TEXT, fg="#FFFFFF", font=fnt(9),
                       padx=px(9), pady=px(5), justify="left")
        lbl.pack()
        tip.update_idletasks()
        tw = tip.winfo_reqwidth()
        x = self.widget.winfo_rootx()
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + px(6)
        sw = self.widget.winfo_screenwidth()
        if x + tw > sw - px(8):
            x = max(px(8), sw - px(8) - tw)
        tip.geometry("+%d+%d" % (int(x), int(y)))
        self._tip = tip

    def _hide(self):
        if self._tip is not None:
            try:
                self._tip.destroy()
            except Exception:
                pass
            self._tip = None


class RoundButton(tk.Canvas):
    """圆角 6 按钮：primary / secondary / ghost，三态 + 禁用态。"""

    _STYLES = {
        "primary": {
            "bg": {"normal": PRIMARY, "hover": PRIMARY_HOVER, "active": PRIMARY_ACTIVE, "disabled": PRIMARY_DISABLED},
            "fg": {"normal": "#FFFFFF", "hover": "#FFFFFF", "active": "#FFFFFF", "disabled": "#FFFFFF"},
            "bd": {"normal": "", "hover": "", "active": "", "disabled": ""},
            "weight": "bold",
        },
        "secondary": {
            "bg": {"normal": CARD_BG, "hover": "#F7F8FC", "active": "#EEF0F7", "disabled": "#F5F6FA"},
            "fg": {"normal": TEXT, "hover": TEXT, "active": TEXT, "disabled": MUTED},
            "bd": {"normal": BORDER_INPUT, "hover": BORDER_INPUT, "active": BORDER_INPUT, "disabled": SEG_SEL_BORDER},
            "weight": "normal",
        },
        "ghost": {
            "bg": {"normal": None, "hover": "#EFF1F7", "active": "#E6EAF3", "disabled": None},
            "fg": {"normal": TEXT_SECONDARY, "hover": TEXT_SECONDARY, "active": TEXT_SECONDARY, "disabled": "#CFD3DE"},
            "bd": {"normal": "", "hover": "", "active": "", "disabled": ""},
            "weight": "normal",
        },
    }

    def __init__(self, master, text, command=None, kind="primary", width=None,
                 height=34, padx=16, parent_bg=CARD_BG, font_size=10, radius=R_CTL):
        super().__init__(master, bg=parent_bg, highlightthickness=0, bd=0)
        self._parent_bg = parent_bg
        self._kind = kind
        self._command = command
        self._text = text
        self._font_spec = (FONT_FAMILY, font_size, self._STYLES[kind]["weight"])
        self._font = tkfont.Font(family=FONT_FAMILY, size=font_size, weight=self._STYLES[kind]["weight"])
        self._padx = px(padx)
        self._radius = px(radius)
        self._disabled = False
        self._hover = False
        self._pressed = False
        self._text_id = None
        self._bg_id = None
        self._req_w = px(width) if width else self._natural_width()
        self._req_h = px(height)
        self.configure(width=self._req_w, height=self._req_h, cursor="arrow")
        self.bind("<Configure>", lambda e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _natural_width(self):
        return self._font.measure(self._text) + 2 * self._padx

    def _state(self):
        if self._disabled:
            return "disabled"
        if self._pressed:
            return "active"
        if self._hover:
            return "hover"
        return "normal"

    def _redraw(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            w, h = self._req_w, self._req_h
        st = self._state()
        style = self._STYLES[self._kind]
        bg = style["bg"][st] or self._parent_bg
        fg = style["fg"][st]
        bd = style["bd"][st]
        if self._bg_id:
            self.delete(self._bg_id)
        self._bg_id = round_rect(self, 1, 1, w - 1, h - 1, self._radius,
                                 fill=bg, outline=bd, width=1)
        self._text_id = self.create_text(w / 2.0, h / 2.0, text=self._text,
                                         fill=fg, font=self._font_spec)

    def _on_enter(self, _e=None):
        if self._disabled:
            return
        self._hover = True
        self.configure(cursor="hand2")
        self._redraw()

    def _on_leave(self, _e=None):
        self._hover = False
        self._pressed = False
        self.configure(cursor="arrow")
        self._redraw()

    def _on_press(self, _e=None):
        if self._disabled:
            return
        self._pressed = True
        self._redraw()

    def _on_release(self, e=None):
        if self._disabled:
            return
        was_pressed = self._pressed
        self._pressed = False
        inside = True
        if e is not None:
            inside = (0 <= e.x <= self.winfo_width()) and (0 <= e.y <= self.winfo_height())
        self._hover = inside
        self._redraw()
        if was_pressed and inside:
            self.invoke()

    def invoke(self):
        if not self._disabled and callable(self._command):
            self._command()

    def set_enabled(self, enabled):
        enabled = bool(enabled)
        if self._disabled == (not enabled):
            return
        self._disabled = not enabled
        self._hover = False
        self._pressed = False
        self.configure(cursor="hand2" if enabled else "arrow")
        self._redraw()

    def set_text(self, text):
        if text == self._text:
            return
        self._text = text
        self._redraw()


class Pill(tk.Canvas):
    """全圆角徽章 / 胶囊。"""

    def __init__(self, master, text="", fg=TEXT_SECONDARY, bg=PILL_BG,
                 parent_bg=HEADER_BG, font_size=9, weight="normal",
                 padx=10, pady=4, outline=""):
        super().__init__(master, bg=parent_bg, highlightthickness=0, bd=0)
        self._font = tkfont.Font(family=FONT_FAMILY, size=font_size, weight=weight)
        self._padx, self._pady = px(padx), px(pady)
        self._fg, self._bg, self._outline = fg, bg, outline
        self._text = text
        self._bg_id = None
        self._text_id = None
        self._resize()
        self.bind("<Configure>", lambda e: self._redraw())

    def _resize(self):
        w = self._font.measure(self._text) + 2 * self._padx
        h = self._font.metrics("linespace") + 2 * self._pady
        self.configure(width=w, height=h)
        self._pw, self._ph = w, h
        self._redraw()

    def _redraw(self):
        w, h = self._pw, self._ph
        if self._bg_id:
            self.delete(self._bg_id)
        self._bg_id = round_rect(self, 0, 0, w - 1, h - 1, h / 2.0,
                                 fill=self._bg, outline=self._outline or self._bg, width=1)
        self._text_id = self.create_text(w / 2.0, h / 2.0, text=self._text,
                                         fill=self._fg, font=self._font)

    def set(self, text=None, fg=None, bg=None, outline=None):
        if text is not None:
            self._text = text
        if fg is not None:
            self._fg = fg
        if bg is not None:
            self._bg = bg
        if outline is not None:
            self._outline = outline
        self._resize()


class SegmentedControl(tk.Canvas):
    """浅灰槽 #F1F2F8 + 白色浮起块分段选择器。"""

    def __init__(self, master, options, on_change=None, height=34, font_size=10):
        super().__init__(master, bg=CARD_BG, highlightthickness=0, bd=0)
        self.options = list(options)
        self.on_change = on_change
        self.value = None
        self._enabled = True
        self._hover = -1
        self._font_normal = tkfont.Font(family=FONT_FAMILY, size=font_size)
        self._font_bold = tkfont.Font(family=FONT_FAMILY, size=font_size, weight="bold")
        self._h = px(height)
        self.configure(height=self._h, width=px(240), cursor="arrow")
        self.bind("<Configure>", lambda e: self._redraw())
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def set_enabled(self, enabled):
        self._enabled = bool(enabled)
        self._hover = -1
        self.configure(cursor="hand2" if enabled else "arrow")
        self._redraw()

    def set_value(self, value):
        if value in self.options and value != self.value:
            self.value = value
            self._redraw()

    def _index_at(self, x):
        w = self.winfo_width()
        if w <= 4 or not self.options:
            return -1
        cell = (w - px(4)) / float(len(self.options))
        idx = int((x - px(2)) // cell)
        if 0 <= idx < len(self.options):
            return idx
        return -1

    def _on_motion(self, e):
        if not self._enabled:
            return
        idx = self._index_at(e.x)
        if idx != self._hover:
            self._hover = idx
            self._redraw()

    def _on_leave(self, _e=None):
        if self._hover != -1:
            self._hover = -1
            self._redraw()

    def _on_click(self, e):
        if not self._enabled:
            return
        idx = self._index_at(e.x)
        if idx < 0:
            return
        val = self.options[idx]
        if val != self.value:
            self.value = val
            self._redraw()
            if callable(self.on_change):
                self.on_change(val)

    def _redraw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            w, h = px(240), self._h
        round_rect(self, 0, 0, w - 1, h - 1, px(R_CTL), fill=SEG_BG, outline="")
        n = max(1, len(self.options))
        cell = (w - px(4)) / float(n)
        pad = px(2)
        for i, opt in enumerate(self.options):
            x0 = pad + i * cell
            x1 = x0 + cell
            selected = (opt == self.value)
            if selected:
                round_rect(self, x0 + 1, pad, x1 - 1, h - pad, px(R_CTL),
                           fill=SEG_SEL_BG, outline=SEG_SEL_BORDER, width=1)
                fg = SEG_SEL_FG if self._enabled else SLATE
                f = self._font_bold
            else:
                if self._hover == i and self._enabled:
                    round_rect(self, x0 + 2, pad + 1, x1 - 2, h - pad - 1, px(R_CTL),
                               fill="#ECEEF6", outline="")
                fg = TEXT_SECONDARY if self._enabled else MUTED
                f = self._font_normal
            self.create_text((x0 + x1) / 2.0, h / 2.0, text=opt, fill=fg, font=f)


class Card(tk.Canvas):
    """白色圆角 10 卡片（1px BORDER 描边），内部 body 为普通 Frame。"""

    def __init__(self, master, padx=14, pady=12, radius=R_CARD, auto_height=True,
                 fill=CARD_BG, outline=BORDER, outer_bg=BG_SOLID):
        super().__init__(master, bg=outer_bg, highlightthickness=0, bd=0)
        self._padx, self._pady = px(padx), px(pady)
        self._radius = px(radius)
        self._fill, self._outline = fill, outline
        self._auto = auto_height
        self.body = tk.Frame(self, bg=fill)
        self._win = self.create_window(self._padx, self._pady, anchor="nw", window=self.body)
        self._bg_id = None
        self._job = None
        self.bind("<Configure>", lambda e: self._schedule())
        self.body.bind("<Configure>", self._on_body)

    def _on_body(self, _e=None):
        if not self._auto:
            return
        h = self.body.winfo_reqheight() + 2 * self._pady
        if int(float(self.cget("height"))) != h:
            self.configure(height=h)

    def _schedule(self):
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(1, self._redraw)

    def _redraw(self):
        self._job = None
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        if self._bg_id:
            self.delete(self._bg_id)
        self._bg_id = round_rect(self, 0.5, 0.5, w - 1.5, h - 1.5, self._radius,
                                 fill=self._fill, outline=self._outline, width=1)
        self.tag_lower(self._bg_id)
        self.coords(self._win, self._padx, self._pady)
        iw = max(1, w - 2 * self._padx)
        self.itemconfig(self._win, width=iw)
        if not self._auto:
            self.itemconfig(self._win, height=max(1, h - 2 * self._pady))


class StatusRow(tk.Frame):
    """右栏状态行：8px 圆点 + 名称 + 右对齐值。"""

    def __init__(self, master, name, parent_bg=CARD_BG):
        super().__init__(master, bg=parent_bg)
        self._parent_bg = parent_bg
        d = px(10)
        self.dot = tk.Canvas(self, width=d, height=d, bg=parent_bg, highlightthickness=0, bd=0)
        self.dot.pack(side=tk.LEFT, padx=(0, px(8)))
        self._dot_id = self.dot.create_oval(px(1), px(1), px(9), px(9), fill=MUTED, outline="")
        self.name = tk.Label(self, text=name, font=fnt(9), fg=TEXT, bg=parent_bg)
        self.name.pack(side=tk.LEFT)
        self.value = tk.Label(self, text="—", font=fnt(9), fg=SLATE, bg=parent_bg)
        self.value.pack(side=tk.RIGHT)

    def set(self, text, color=SLATE):
        self.value.configure(text=text, fg=color)
        self.dot.itemconfigure(self._dot_id, fill=color)


class CopyrightDialog(tk.Toplevel):
    """启动版权声明：倒计时 10 秒后「同意 / 拒绝」才可用，拒绝则退出程序。"""

    COUNTDOWN = 10

    def __init__(self, master):
        super().__init__(master)
        self.accepted = False
        self._remaining = self.COUNTDOWN
        self._job = None
        self.title("版权声明 · 90APT一键包ADBv5.2")
        self.configure(bg=BG_SOLID)
        self.resizable(False, False)
        try:
            if os.path.isfile(ICON_PATH):
                self.iconbitmap(default=ICON_PATH)
        except Exception:
            pass
        w, h = px(680), px(600)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2 - px(10))
        self.geometry("%dx%d+%d+%d" % (w, h, x, y))
        self.protocol("WM_DELETE_WINDOW", lambda: None)

        pad = px(22)
        tk.Label(self, text="版权声明", font=fnt(17, "bold"), fg=TEXT,
                 bg=BG_SOLID).pack(anchor="w", padx=pad, pady=(px(18), 0))
        tk.Label(self, text="90APT一键包ADBv5.2 · 使用前请完整阅读以下声明",
                 font=fnt(9), fg=SLATE, bg=BG_SOLID).pack(anchor="w", padx=pad,
                                                          pady=(px(2), px(10)))

        # 底部按钮区先占位（side=BOTTOM），避免文本区把按钮挤出窗口
        foot = tk.Frame(self, bg=BG_SOLID)
        foot.pack(side=tk.BOTTOM, fill=tk.X, padx=pad, pady=(px(12), px(16)))
        self.tip_label = tk.Label(foot, text="", font=fnt(9), fg=SLATE,
                                  bg=BG_SOLID, anchor="w", justify="left")
        self.tip_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.btn_reject = RoundButton(foot, "拒绝", command=self._reject,
                                      kind="secondary", width=96, height=36, padx=12,
                                      parent_bg=BG_SOLID, font_size=10)
        self.btn_reject.pack(side=tk.RIGHT)
        self.btn_agree = RoundButton(foot, "同意（%ds）" % self.COUNTDOWN,
                                     command=self._agree, kind="primary", width=112,
                                     height=36, padx=12, parent_bg=BG_SOLID, font_size=10)
        self.btn_agree.pack(side=tk.RIGHT, padx=(0, px(8)))
        self.btn_reject.set_enabled(False)
        self.btn_agree.set_enabled(False)

        box = tk.Frame(self, bg=CARD_BG, highlightthickness=1,
                       highlightbackground=BORDER, highlightcolor=BORDER)
        box.pack(fill=tk.BOTH, expand=True, padx=pad)
        self.text = tk.Text(box, bg=CARD_BG, fg=TEXT_SECONDARY, font=fnt(9),
                            wrap="word", relief=tk.FLAT, bd=0, highlightthickness=0,
                            padx=px(14), pady=px(12), spacing1=px(2), spacing3=px(4),
                            selectbackground=SELECT_BG, selectforeground=TEXT,
                            cursor="arrow", height=14, width=60)
        self.text.insert("1.0", COPYRIGHT_TEXT)
        self.text.configure(state=tk.DISABLED)
        self.text.pack(fill=tk.BOTH, expand=True)
        self.text.bind("<MouseWheel>", self._on_wheel)
        box.bind("<MouseWheel>", self._on_wheel)
        self.text.yview_moveto(0.0)

        self._update_countdown_ui()
        self._job = self.after(1000, self._tick)
        self.bind("<Destroy>", self._on_destroy)
        self.lift()
        self.focus_force()
        try:
            self.attributes("-topmost", True)
            self.after(300, lambda: self.winfo_exists() and self.attributes("-topmost", False))
        except Exception:
            pass

    def _on_wheel(self, event):
        try:
            self.text.yview_scroll(int(-event.delta / 120), "units")
        except Exception:
            pass
        return "break"

    def _update_countdown_ui(self):
        self.tip_label.configure(
            text="请阅读以上声明，%d 秒后可选择「同意」或「拒绝」" % self._remaining)
        self.btn_agree.set_text("同意（%ds）" % self._remaining)

    def _tick(self):
        self._job = None
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        self._remaining -= 1
        if self._remaining > 0:
            self._update_countdown_ui()
            self._job = self.after(1000, self._tick)
            return
        self._remaining = 0
        self.btn_agree.set_text("同意")
        self.btn_reject.set_enabled(True)
        self.btn_agree.set_enabled(True)
        self.tip_label.configure(
            text="倒计时结束：点击「同意」继续使用，点击「拒绝」退出程序")

    def _agree(self):
        if self._remaining > 0:
            return
        self.accepted = True
        self._close()

    def _reject(self):
        if self._remaining > 0:
            return
        self.accepted = False
        self._close()

    def _close(self):
        if self._job:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        self.destroy()

    def _on_destroy(self, event):
        if event.widget is self and self._job:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None


# --------------------------------------------------------------------------
# 主程序
# --------------------------------------------------------------------------
class HotspotApp:
    def __init__(self, root, admin_ok=True):
        self.root = root
        self.admin_ok = admin_ok

        # ---- 运行状态 ----
        self.selected = "调试模式"
        self.running = False
        self.starting = False
        self.nginx_proc = None
        self.firewall_on = None

        root.title("90APT一键包ADBv5.2")
        root.configure(bg=BG_SOLID)
        try:
            if os.path.isfile(ICON_PATH):
                root.iconbitmap(default=ICON_PATH)
        except Exception:
            pass
        root.minsize(px(1020), px(690))
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w = max(px(1020), min(px(1220), sw - px(24)))
        h = max(px(690), min(px(708), sh - px(72)))
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2 - px(6))
        root.geometry("%dx%d+%d+%d" % (w, h, x, y))

        # 背景渐变
        self.bg = GradientBackground(root)
        self.bg.place(x=0, y=0, relwidth=1, relheight=1)

        self._build_header()
        self._build_left_card()
        self._build_right_card()
        self._build_statusbar()

        root.bind("<Configure>", self._on_root_configure)
        root.bind("<Control-Return>", lambda e: self.btn_start.invoke())
        root.bind("<Escape>", lambda e: self.btn_stop.invoke())

        self._bootstrap()

    # ------------------------------------------------------------------ 顶栏
    def _build_header(self):
        self.header = tk.Frame(self.root, bg=HEADER_BG, height=px(66))
        line = tk.Frame(self.header, bg=BORDER, height=1)
        line.place(relx=0, rely=1.0, y=-1, relwidth=1, height=1)

        title_box = tk.Frame(self.header, bg=HEADER_BG)
        title_box.pack(side=tk.LEFT, pady=px(9), padx=(px(16), 0))
        tk.Label(title_box, text="90APT一键包ADB", font=fnt(17, "bold"), fg=TEXT,
                 bg=HEADER_BG).pack(anchor="w")
        tk.Label(title_box, text="调试模式无线 ADB · 热点本地 HTTPS 下发",
                 font=fnt(9), fg=SLATE, bg=HEADER_BG).pack(anchor="w", pady=(px(1), 0))

        right = tk.Frame(self.header, bg=HEADER_BG)
        right.pack(side=tk.RIGHT, padx=(0, px(16)))
        for text in ("无线 ADB", "本地 HTTPS 下发", "自动 hosts"):
            p = Pill(right, text=text, fg=TEXT_SECONDARY, bg=PILL_BG, parent_bg=HEADER_BG,
                     padx=12, pady=4)
            p.pack(side=tk.LEFT, padx=(0, px(6)))
        tk.Label(right, text="v5.2", font=fnt(9), fg=MUTED,
                 bg=HEADER_BG).pack(side=tk.LEFT, padx=(px(2), 0))

    # ------------------------------------------------------------ 左栏参数卡
    def _build_left_card(self):
        self.left_card = Card(self.root, padx=14, pady=12, auto_height=True)
        b = self.left_card.body

        head = tk.Frame(b, bg=CARD_BG)
        head.pack(fill=tk.X)
        tk.Label(head, text="部署参数", font=fnt(11, "bold"), fg=TEXT,
                 bg=CARD_BG).pack(side=tk.LEFT)
        Pill(head, text="两个软件", fg=PRIMARY, bg=PRIMARY_SOFT, parent_bg=CARD_BG,
             padx=8, pady=2).pack(side=tk.RIGHT)

        tk.Label(b, text="选择软件", font=fnt(10), fg=TEXT, bg=CARD_BG,
                 anchor="w").pack(fill=tk.X, pady=(px(12), 0))
        tk.Label(b, text="选择后自动匹配对应调试包并同步为 html/3.0.apk",
                 font=fnt(9), fg=MUTED, bg=CARD_BG, anchor="w",
                 justify="left", wraplength=px(262)).pack(fill=tk.X, pady=(px(2), px(8)))

        self.seg = SegmentedControl(b, ["调试模式", "德赛西威ADB"],
                                    on_change=self._on_type_change, height=34)
        self.seg.set_value("调试模式")
        self.seg.pack(fill=tk.X)

        self._divider(b, px(12), px(10))

        self.v_source = self._kv_row(b, "来源 APK", "未选择")
        self._kv_row(b, "下发文件", "html/3.0.apk")
        self.v_size = self._kv_row(b, "文件大小", "—")
        self._kv_row(b, "下发地址", APK_URL_TEXT, mono=True)

        self._divider(b, px(10), px(10))

        tip = Card(b, padx=10, pady=8, radius=R_CTL, auto_height=True,
                   fill=DETAIL_BG, outline=DIVIDER, outer_bg=CARD_BG)
        tip.pack(fill=tk.X)
        tip.body.configure(bg=DETAIL_BG)
        tk.Label(tip.body,
                 text="使用前请手动开启 Windows 移动热点，车机连接热点后打开「智能手册」触发更新。",
                 font=fnt(9), fg=SLATE, bg=DETAIL_BG, justify="left",
                 anchor="w", wraplength=px(246)).pack(fill=tk.X)

        # 校验 / 提示行（行内显示，不弹窗）
        hint_holder = tk.Frame(b, bg=CARD_BG, height=px(36))
        hint_holder.pack(fill=tk.X, pady=(px(6), px(2)))
        hint_holder.pack_propagate(False)
        self.hint_label = tk.Label(hint_holder, text="", font=fnt(9), fg=MUTED,
                                   bg=CARD_BG, anchor="nw", justify="left",
                                   wraplength=px(272))
        self.hint_label.pack(fill=tk.BOTH, expand=True)

        self.btn_start = RoundButton(b, "一键启动", command=self.start_all,
                                     kind="primary", height=38, padx=16, font_size=10)
        self.btn_start.pack(fill=tk.X)
        ToolTip(self.btn_start, self._start_tooltip)

        self.btn_stop = RoundButton(b, "一键关闭", command=self.stop_all,
                                    kind="secondary", height=34, padx=10, font_size=10)
        self.btn_stop.pack(fill=tk.X, pady=(px(8), 0))
        ToolTip(self.btn_stop, lambda: "移除 hosts 并停止 nginx（Esc）")

        self.btn_fw = RoundButton(b, "关闭防火墙", command=self._toggle_firewall,
                                  kind="secondary", height=34, padx=10, font_size=10)
        self.btn_fw.pack(fill=tk.X, pady=(px(8), 0))
        ToolTip(self.btn_fw, lambda: "关闭 / 开启 Windows 防火墙（全部配置文件）")

    def _divider(self, parent, top=10, bottom=10):
        f = tk.Frame(parent, bg=DIVIDER, height=1)
        f.pack(fill=tk.X, pady=(top, bottom))

    def _kv_row(self, parent, key, value, mono=False):
        row = tk.Frame(parent, bg=CARD_BG)
        row.pack(fill=tk.X, pady=px(3))
        tk.Label(row, text=key, font=fnt(9), fg=SLATE, bg=CARD_BG).pack(side=tk.LEFT)
        val = tk.Label(row, text=value, font=mono_fnt(9) if mono else fnt(9),
                       fg=TEXT, bg=CARD_BG, anchor="e")
        val.pack(side=tk.RIGHT)
        return val

    # ------------------------------------------------------------ 右栏状态卡
    def _build_right_card(self):
        self.right_card = Card(self.root, padx=14, pady=12, auto_height=False)
        b = self.right_card.body

        head = tk.Frame(b, bg=CARD_BG)
        head.pack(fill=tk.X)
        tk.Label(head, text="运行状态", font=fnt(11, "bold"), fg=TEXT,
                 bg=CARD_BG).pack(side=tk.LEFT)
        self.state_pill = Pill(head, text="未运行", fg=SLATE, bg=NEUTRAL_SOFT,
                               parent_bg=CARD_BG, padx=10, pady=3)
        self.state_pill.pack(side=tk.RIGHT)

        tk.Label(b, text="实时反映 hosts 解析、下发文件、nginx 服务与 Windows 防火墙。",
                 font=fnt(9), fg=SLATE, bg=CARD_BG, anchor="w").pack(fill=tk.X,
                                                                      pady=(px(4), px(8)))

        rows = [("row_hosts", "hosts 解析"),
                ("row_apk", "下发文件"),
                ("row_nginx", "nginx 服务"),
                ("row_fw", "Windows 防火墙")]
        for i, (attr, name) in enumerate(rows):
            row = StatusRow(b, name)
            row.pack(fill=tk.X, pady=px(7))
            setattr(self, attr, row)
            if i < len(rows) - 1:
                tk.Frame(b, bg=DIVIDER, height=1).pack(fill=tk.X)

        self._divider(b, px(10), px(8))

        log_head = tk.Frame(b, bg=CARD_BG)
        log_head.pack(fill=tk.X, pady=(0, px(6)))
        tk.Label(log_head, text="运行日志", font=fnt(9, "bold"), fg=TEXT_SECONDARY,
                 bg=CARD_BG).pack(side=tk.LEFT)
        btn_open = RoundButton(log_head, "打开日志目录", command=self._open_log_dir,
                               kind="ghost", height=24, padx=8, font_size=9)
        btn_open.pack(side=tk.RIGHT)

        log_wrap = tk.Frame(b, bg=DETAIL_BG, highlightthickness=1,
                            highlightbackground=DIVIDER, highlightcolor=DIVIDER)
        log_wrap.pack(fill=tk.BOTH, expand=True)
        self.log_text = tk.Text(log_wrap, bg=DETAIL_BG, fg=TEXT_SECONDARY, font=fnt(9),
                                relief=tk.FLAT, bd=0, highlightthickness=0, wrap="word",
                                padx=px(10), pady=px(8), state=tk.DISABLED,
                                cursor="arrow", selectbackground=SELECT_BG,
                                selectforeground=TEXT, spacing1=px(1), spacing3=px(2))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.tag_configure("info", foreground=TEXT_SECONDARY)
        self.log_text.tag_configure("ok", foreground=GREEN_DARK)
        self.log_text.tag_configure("warn", foreground=AMBER_DARK)
        self.log_text.tag_configure("err", foreground=RED_DARK)
        self.log_text.tag_configure("muted", foreground=MUTED)

    # ------------------------------------------------------------ 底部状态栏
    def _build_statusbar(self):
        self.status = tk.Canvas(self.root, bg=BG_BOT, highlightthickness=0, bd=0,
                                height=px(34))
        self._status_text = "就绪 · 调试模式 · 点击「一键启动」开始部署"
        self._status_color = MUTED
        self._status_right = "教程 gwm.90apt.com"
        self.status.bind("<Configure>", lambda e: self._draw_status())

    def _draw_status(self):
        c = self.status
        c.delete("all")
        y = c.winfo_height() / 2.0
        d = px(8)
        c.create_oval(px(16), y - d / 2.0, px(16) + d, y + d / 2.0,
                      fill=self._status_color, outline="")
        c.create_text(px(16) + d + px(8), y, text=self._status_text, anchor="w",
                      fill=SLATE, font=fnt(9))
        c.create_text(max(px(40), c.winfo_width() - px(16)), y, text=self._status_right,
                      anchor="e", fill=SLATE, font=fnt(9))

    def _set_status(self, text, state="neutral"):
        colors = {"neutral": MUTED, "success": GREEN, "primary": PRIMARY,
                  "warn": AMBER, "error": RED}
        self._status_text = text
        self._status_color = colors.get(state, MUTED)
        self._draw_status()

    # ------------------------------------------------------------------ 布局
    def _on_root_configure(self, event):
        if event.widget is self.root:
            self._layout()

    def _layout(self):
        W, H = self.root.winfo_width(), self.root.winfo_height()
        if W <= 1 or H <= 1:
            return
        header_h = px(66)
        margin = px(16)
        gap = px(14)
        left_w = px(306)
        top = header_h + px(12)
        sb_h = px(34)
        bottom = H - sb_h - px(8)

        self.header.place(x=0, y=0, width=W, height=header_h)
        self.left_card.place(x=margin, y=top, width=left_w)
        right_x = margin + left_w + gap
        right_w = max(px(360), W - margin - right_x)
        self.right_card.place(x=right_x, y=top, width=right_w,
                              height=max(px(320), bottom - top))
        self.status.place(x=0, y=H - sb_h, width=W, height=sb_h)
        self._draw_status()

    # ------------------------------------------------------------ 提示与日志
    def _set_hint(self, text, kind="error"):
        colors = {"error": RED_DARK, "ok": GREEN_DARK, "info": MUTED, "warn": AMBER_DARK}
        self.hint_label.configure(text=text, fg=colors.get(kind, RED_DARK))

    def _log(self, message, level="info"):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, "[%s] %s\n" % (ts, message), level)
        self.log_text.configure(state=tk.DISABLED)
        self.log_text.see(tk.END)

    def _start_tooltip(self):
        if self.starting:
            return "正在启动 nginx，请稍候"
        if self.running:
            return "服务运行中；如需重来请先「一键关闭」"
        if not self.selected:
            return "请先选择软件"
        return "复制调试包 → 写入 hosts → 启动 nginx（Ctrl+Enter）"

    def _open_log_dir(self):
        try:
            os.makedirs(LOG_DIR, exist_ok=True)
            os.startfile(LOG_DIR)
        except Exception as e:
            self._log("无法打开日志目录：%s" % e, "warn")

    # ------------------------------------------------------------ 业务：文件
    def check_hosts_entry(self):
        try:
            with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
                return TARGET_ENTRY in f.read()
        except Exception:
            return False

    def add_hosts_entry(self, quiet=False):
        if not self.admin_ok:
            if not quiet:
                self._set_hint("未获得管理员权限，无法写入 hosts 文件")
                self._log("写入 hosts 失败：缺少管理员权限", "err")
            return False
        try:
            with open(HOSTS_PATH, "a", encoding="utf-8") as f:
                f.write("\n%s\n" % TARGET_ENTRY)
        except Exception as e:
            if not quiet:
                self._set_hint("写入 hosts 失败：%s" % e)
                self._log("写入 hosts 失败：%s" % e, "err")
            return False
        # 写入后回读校验，确认真正生效（未生效通常是被安全软件拦截或重定向）
        if not self.check_hosts_entry():
            if not quiet:
                self._set_hint("hosts 写入后未生效，可能被杀毒软件拦截", "error")
                self._log("hosts 写入后校验失败，可能被杀毒软件拦截", "err")
            return False
        return True

    def remove_hosts_entry(self, quiet=False):
        try:
            with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            new_lines = [ln for ln in lines if TARGET_ENTRY not in ln]
            with open(HOSTS_PATH, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            return True
        except Exception as e:
            if not quiet:
                self._set_hint("移除 hosts 记录失败：%s" % e)
                self._log("移除 hosts 记录失败：%s" % e, "err")
            return False

    def manage_apk_files(self):
        if not os.path.isdir(HTML_DIR):
            self._set_hint("未找到 html 目录：%s" % HTML_DIR)
            self._log("未找到 html 目录", "err")
            return False
        source_name, source_apk = resolve_apk(self.selected)
        if not source_apk:
            expect = " 或 ".join(APK_SOURCE.get(self.selected, ()))
            self._set_hint("未找到 %s，请确认程序目录完整" % (expect or "对应 APK"))
            self._log("缺少源文件：%s" % (expect or "?"), "err")
            return False
        try:
            if os.path.exists(APK_TARGET):
                os.remove(APK_TARGET)
            shutil.copy2(source_apk, APK_TARGET)
            self._log("已同步 %s → html/3.0.apk" % source_name, "ok")
            return True
        except Exception as e:
            self._set_hint("复制 APK 失败：%s" % e)
            self._log("复制 APK 失败：%s" % e, "err")
            return False

    # ------------------------------------------------------------ 业务：nginx
    def _nginx_running_now(self):
        try:
            r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq nginx.exe", "/NH"],
                               capture_output=True, text=True, encoding=SUBPROC_ENC, errors="replace",
                               creationflags=CREATE_NO_WINDOW)
            return "nginx.exe" in (r.stdout or "").lower()
        except Exception:
            return False

    def start_all(self):
        if self.starting or self.running:
            return
        # 1) 管理员权限检测
        self.admin_ok = is_admin()
        if not self.admin_ok:
            self._set_hint("未获得管理员权限，无法写入 hosts 文件", "error")
            self._log("启动中止：没有管理员权限", "err")
            self._sync_controls()
            self._refresh_status()
            messagebox.showerror(
                "权限不足",
                "当前程序没有管理员权限，无法写入 hosts 文件并启动服务。\n"
                "请关闭程序后右键选择「以管理员身份运行」再试。",
                parent=self.root)
            return
        # 2) 禁止在压缩包内直接运行
        if is_running_in_archive():
            self._set_hint("检测到在压缩包内直接运行，请先完整解压", "error")
            self._log("启动中止：检测到在压缩包内运行", "err")
            self._sync_controls()
            self._refresh_status()
            messagebox.showerror(
                "禁止在压缩包内运行",
                "检测到程序正在压缩包内直接运行。\n"
                "请先将整个压缩包完整解压到文件夹，再运行程序。",
                parent=self.root)
            return
        if not self.selected:
            return
        self._set_hint("")
        if not self.manage_apk_files():
            return
        if not self.check_hosts_entry():
            if not self.add_hosts_entry():
                self._set_hint("hosts 写入失败，可能被杀毒软件拦截", "error")
                self._log("hosts 写入失败，可能被杀毒软件拦截", "err")
                self._refresh_status()
                messagebox.showerror(
                    "hosts 写入失败",
                    "写入 hosts 文件未成功，可能被杀毒软件 / 安全软件拦截。\n"
                    "请暂时关闭杀毒软件后重试，或确认已以管理员身份运行。",
                    parent=self.root)
                return
            self._log("已写入 hosts：%s" % TARGET_ENTRY, "ok")
        else:
            self._log("hosts 解析记录已存在，跳过写入", "info")

        if not os.path.isfile(NGINX_EXE):
            self._set_hint("未找到 nginx.exe，请确认程序目录完整")
            self._log("未找到 nginx.exe", "err")
            self._refresh_status()
            return

        try:
            self.nginx_proc = subprocess.Popen([NGINX_EXE], cwd=BASE_DIR)
        except Exception as e:
            self.remove_hosts_entry(quiet=True)
            self._set_hint("启动 nginx 失败：%s" % e)
            self._log("启动 nginx 失败：%s" % e, "err")
            self._refresh_status()
            return

        self.starting = True
        self._set_hint("正在写入 hosts 并启动 nginx …", "info")
        self._log("nginx 已拉起，等待监听 80 / 443 …", "info")
        self._set_status("正在启动 nginx 服务 …", "primary")
        self._sync_controls()
        self._refresh_status()
        self.root.after(1500, self._finish_start)

    def _finish_start(self):
        self.starting = False
        rc = self.nginx_proc.poll() if self.nginx_proc else 0
        if rc is not None:
            self.remove_hosts_entry(quiet=True)
            self.nginx_proc = None
            self._set_hint("nginx 启动失败，请检查 80 / 443 端口是否被占用")
            self._log("nginx 启动失败（退出码 %s），已回滚 hosts" % rc, "err")
            self._set_status("启动失败 · nginx 未运行", "error")
            self._sync_controls()
            self._refresh_status()
            return

        self.running = True
        self._set_hint("服务运行中 · 等待车机打开「智能手册」触发更新", "ok")
        self._log("服务已启动：https://dzsms.gwm.com.cn → 本地 html/3.0.apk", "ok")
        self._log("请在车机打开「智能手册」触发更新", "info")
        self._set_status("运行中 · 等待车机连接热点 192.168.137.1", "success")
        self._sync_controls()
        self._refresh_status()

    def stop_all(self):
        if self.starting or not self.running:
            return
        self.remove_hosts_entry()
        try:
            subprocess.run(["taskkill", "/f", "/im", "nginx.exe"],
                           capture_output=True, text=True, encoding=SUBPROC_ENC, errors="replace",
                           creationflags=CREATE_NO_WINDOW)
        except Exception as e:
            self._log("停止 nginx 失败：%s" % e, "err")
        self.running = False
        self.nginx_proc = None
        self._log("已移除 hosts 记录并停止 nginx", "ok")
        self._set_hint("已停止 · hosts 记录与 nginx 均已清理", "info")
        self._set_status("已停止 · hosts 与 nginx 均已清理", "neutral")
        self._sync_controls()
        self._refresh_status()

    # ------------------------------------------------------------ 业务：防火墙
    def _query_firewall(self):
        try:
            r = subprocess.run(["netsh", "advfirewall", "show", "allprofiles", "state"],
                               capture_output=True, text=True, encoding=SUBPROC_ENC, errors="replace",
                               creationflags=CREATE_NO_WINDOW)
            out = r.stdout or ""
            for line in out.splitlines():
                low = line.lower()
                is_state = ("状态" in line) or ("state" in low) or ("狀態" in line)
                if not is_state:
                    continue
                if "禁用" in line or "关闭" in line:
                    continue
                if ("启用" in line or "开启" in line or "打开" in line
                        or " on" in low):
                    return True
            return False
        except Exception:
            return None

    def _toggle_firewall(self):
        if self.starting:
            return
        self._set_hint("")
        if not self.admin_ok:
            self._set_hint("切换防火墙需要管理员权限")
            self._log("切换防火墙失败：缺少管理员权限", "err")
            return
        turning_off = bool(self.firewall_on)
        target = "off" if turning_off else "on"
        try:
            r = subprocess.run(["netsh", "advfirewall", "set", "allprofiles", "state", target],
                               capture_output=True, text=True, encoding=SUBPROC_ENC, errors="replace",
                               creationflags=CREATE_NO_WINDOW)
        except Exception as e:
            self._set_hint("切换防火墙失败：%s" % e)
            self._log("切换防火墙失败：%s" % e, "err")
            return
        if r.returncode != 0:
            lines = (r.stderr or r.stdout or "").strip().splitlines()
            msg = lines[-1] if lines else ("退出码 %s" % r.returncode)
            self._set_hint("切换防火墙失败：%s" % msg)
            self._log("切换防火墙失败：%s" % msg, "err")
            self._refresh_status()
            return
        if turning_off:
            self._set_hint("防火墙已关闭 · 热点通信不再受拦截", "ok")
            self._log("防火墙已关闭（热点通信不再受拦截）", "ok")
        else:
            self._set_hint("防火墙已开启 · 可能拦截车机对热点网段的访问", "warn")
            self._log("防火墙已开启", "info")
        self._refresh_status()

    # ------------------------------------------------------------ 状态刷新
    def _on_type_change(self, value):
        self.selected = value
        self._update_apk_info()
        self._set_hint("已选择 %s · 点击「一键启动」开始部署" % value, "info")
        self._log("已选择软件：%s" % value, "info")
        self._set_status("已选择 %s · 点击「一键启动」开始部署" % value, "primary")
        self._sync_controls()
        self._refresh_status()

    def _update_apk_info(self):
        if not self.selected:
            self.v_source.configure(text="未选择", fg=TEXT)
            self.v_size.configure(text="—", fg=TEXT)
            return
        name, path = resolve_apk(self.selected)
        self.v_source.configure(text=name or "未找到", fg=TEXT)
        if path:
            size = os.path.getsize(path)
            self.v_size.configure(text="%d KB" % max(1, size // 1024), fg=TEXT)
        else:
            self.v_size.configure(text="文件缺失", fg=RED_DARK)

    def _sync_controls(self):
        busy = self.starting
        can_start = bool(self.selected) and not self.running and not busy
        self.btn_start.set_enabled(can_start)
        self.btn_stop.set_enabled(self.running and not busy)
        self.btn_fw.set_enabled(not busy and self.admin_ok)
        self.seg.set_enabled(not self.running and not busy)

    def _refresh_status(self):
        # hosts
        if self.check_hosts_entry():
            self.row_hosts.set(TARGET_ENTRY, GREEN_DARK)
        else:
            self.row_hosts.set("未写入", SLATE)

        # 下发文件
        if os.path.isfile(APK_TARGET):
            size_kb = max(1, os.path.getsize(APK_TARGET) // 1024)
            color = GREEN_DARK if self.selected else SLATE
            self.row_apk.set("3.0.apk · %d KB" % size_kb, color)
        else:
            self.row_apk.set("未生成", MUTED)

        # nginx
        nginx_ok = self._nginx_running_now() if (self.running or self.starting) else False
        if self.starting:
            self.row_nginx.set("启动中 …", PRIMARY)
        elif self.running and nginx_ok:
            self.row_nginx.set("监听 80 / 443", GREEN_DARK)
        elif self.running:
            self.row_nginx.set("进程已退出", RED_DARK)
        else:
            if self._nginx_running_now():
                self.row_nginx.set("检测到残留进程", AMBER_DARK)
            else:
                self.row_nginx.set("未启动", SLATE)

        # 防火墙
        self.firewall_on = self._query_firewall()
        if self.firewall_on is None:
            self.row_fw.set("无法检测", AMBER_DARK)
            self.btn_fw.set_text("切换防火墙")
        elif self.firewall_on:
            self.row_fw.set("已启用 · 可能拦截热点", AMBER_DARK)
            self.btn_fw.set_text("关闭防火墙")
        else:
            self.row_fw.set("已关闭", GREEN_DARK)
            self.btn_fw.set_text("开启防火墙")

        # 状态徽章
        if self.starting:
            self.state_pill.set("启动中", fg=PRIMARY, bg=PRIMARY_SOFT)
        elif self.running and nginx_ok:
            self.state_pill.set("运行中", fg=GREEN_DARK, bg=GREEN_SOFT)
        elif self.running:
            self.state_pill.set("异常", fg=RED_DARK, bg=RED_SOFT)
        else:
            self.state_pill.set("未运行", fg=SLATE, bg=NEUTRAL_SOFT)

    # ------------------------------------------------------------ 启动初始化
    def _bootstrap(self):
        self._log("工作目录：%s" % BASE_DIR, "muted")
        self._update_apk_info()
        fw = self._query_firewall()
        if fw is True:
            self._log("检测到 Windows 防火墙已启用，热点通信可能被拦截", "warn")
        elif fw is False:
            self._log("Windows 防火墙当前已关闭", "muted")
        if not self.admin_ok:
            self._log("未获得管理员权限，hosts 与防火墙操作将不可用", "warn")
            self._set_hint("未获得管理员权限，请以管理员身份运行", "warn")
        else:
            self._set_hint("点击「一键启动」写入 hosts 并启动 nginx", "info")
        if self.check_hosts_entry():
            self._log("检测到已存在 hosts 解析记录", "info")
        if self._nginx_running_now():
            self._log("检测到 nginx.exe 正在运行", "warn")
        self._sync_controls()
        self._refresh_status()
        if self.admin_ok:
            self._set_status("就绪 · %s · 点击「一键启动」开始部署" % self.selected,
                             "primary")
        self.root.after(1, self._layout)


def main():
    # 启动时自动 UAC 提权；提权被取消/失败则弹窗提示启动失败并退出
    admin_ok = is_admin()
    if not admin_ok:
        if run_as_admin():
            sys.exit(0)
        enable_dpi_awareness()
        tip_root = tk.Tk()
        tip_root.withdraw()
        try:
            if os.path.isfile(ICON_PATH):
                tip_root.iconbitmap(default=ICON_PATH)
        except Exception:
            pass
        messagebox.showerror(
            "启动失败",
            "程序启动失败：未获得管理员权限（UAC 提权被取消或执行失败）。\n"
            "本工具需要管理员权限才能写入 hosts 并启动本地服务。\n"
            "请右键程序选择「以管理员身份运行」后重试。",
            parent=tip_root)
        tip_root.destroy()
        return

    enable_dpi_awareness()
    root = tk.Tk()
    root.title("90APT一键包ADBv5.2")

    global _UI_SCALE
    dpi = root.winfo_fpixels("1i")
    _UI_SCALE = max(1.0, min(2.0, dpi / 96.0))
    try:
        root.tk.call("tk", "scaling", dpi / 72.0)
    except Exception:
        pass

    # 启动即弹出授权声明，倒计时 10 秒后才可点击「同意 / 拒绝」
    root.withdraw()
    dialog = CopyrightDialog(root)
    root.wait_window(dialog)
    if not dialog.accepted:
        root.destroy()
        return

    HotspotApp(root, admin_ok=admin_ok)
    root.deiconify()
    root.lift()
    root.mainloop()


if __name__ == "__main__":
    main()
