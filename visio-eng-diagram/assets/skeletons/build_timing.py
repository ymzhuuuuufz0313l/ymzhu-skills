"""Logical timing diagram for the 2026-12-18 NG Unlock error-signal scheme.

Panel A: error set + reset-owner handshake (reset owner is a recommendation).
Panel B: first plaintext frame after reset release, then M1/M2/M3 checksum recovery.
Event-compressed horizontal axis: this is a logical illustration, NOT a simulation.

Run from the item root:  python gen/build_timing.py
Outputs: new_timing.vsdx + new_timing.png (2x preview).
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
os.chdir(ROOT)
sys.path.insert(0, str(HERE))

import ngstyle as S
import drawing as D

W, H = 2040, 1400
X0, X1 = 470, 1992
LX = 438

S.begin('NG Unlock 新方案：时序图（逻辑示意）',
        'logical timing, not simulation  |  reset-owner circuit is a recommendation, not implemented RTL  |  2026-12-18',
        W, H)

GREEN_T = '#145C48'
GREEN_S = '#23815F'
GREEN_F = '#DDF3E7'
BLUE_F = '#DCEBFA'
AMBER_T = '#7A5200'
AMBER_S = '#C99312'
AMBER_F = '#FFF3C4'
PURPLE = '#6B4C9A'
GREY_F = '#EDF0F3'
GREY_T = '#5C6E7C'


def row_label(y, text, color=S.INK, size=17.2):
    fs = S.fit_size(text, LX - 26, size, True, 13.5)
    S.label(LX, y, text, fs, color, 'r', True)


def tint(x0, x1, y0, y1, fill):
    S.box(x0, y0, x1 - x0, y1 - y0, fill, None, 0)


def guide(x, y0, y1, color='#DCE5ED', weight=1.1):
    S.poly([(x, y0), (x, y1)], color, weight, None, 'Guide')


def step(y, changes, color, weight=2.7, init=0, dash=None, xs=X0, xe=X1, amp=12.0, name='Waveform'):
    cur = init
    pts = [(xs, y - amp if cur else y + amp)]
    for x, val in changes:
        pts.append((x, y - amp if cur else y + amp))
        pts.append((x, y - amp if val else y + amp))
        cur = val
    pts.append((xe, y - amp if cur else y + amp))
    S.poly(pts, color, weight, None, name, False, dash)


def pulse(y, starts, width, color, weight=2.7, xs=X0, xe=X1, amp=12.0):
    changes = []
    for a in starts:
        changes += [(a, 1), (a + width, 0)]
    step(y, changes, color, weight, 0, None, xs, xe, amp)


def busrow(y, spans, size=17.0, half=16.0, minsize=12.0):
    for a, b, t, fill, stroke, tc in spans:
        pts = [(a, y), (a + 7, y - half), (b - 7, y - half), (b, y), (b - 7, y + half), (a + 7, y + half), (a, y)]
        S.poly(pts, stroke, 1.6, fill, 'BusSeg')
        fs = S.fit_size(t, b - a - 16, size, True, minsize)
        if S.measure(t, fs, True) > b - a - 14:
            print('  [warn bus label too wide]', t)
        S.label((a + b) / 2, y, t, fs, tc, 'c', True)


def badge(x, y, text, fill, r=11, fs=13):
    S.disc(x, y, r, fill, S.WHITE, 1.2)
    S.label(x, y - 0.5, text, fs, S.WHITE, 'c', True)


def footnote(y, text, color='#243E53', size=15.2, maxw=1948, minfs=13.2):
    fs = S.fit_size(text, maxw, size, False, minfs)
    if fs < size - 0.9:
        print('  [footnote shrunk to %.2f]' % fs, text[:28])
    S.label(44, y, text, fs, color, 'l', False)


# =====================================================================
# PANEL A : sticky error set + reset-owner handshake
# =====================================================================
PA_Y, PA_H = 92, 686
S.lane(24, PA_Y, 1992, PA_H, '#FAFCFE', '#D3E0EB', 1.4)
S.title_row(44, 116, 1954, 'Panel A — 错误置位与复位握手（逻辑示意；横轴按事件压缩，不是等周期采样）',
            'F0 种子 + F1..F5 五次连续合法 mismatch  →  第 5 次帧尾置位  ·  reset owner 侧为建议', S.BLUE)

YA = 182
P = 34
RA = [YA + i * P for i in range(14)]
r_frame, r_fe, r_cnt, r_err, r_dw, r_ghost, r_chk, r_s1, r_s2, r_hold, r_phy, r_nr, r_crd, r_deb = RA
TOP_TINT, BOT_TINT = 158, RA[-1] + 24

# tinted regions (behind everything)
tint(1110, 1238, TOP_TINT, BOT_TINT, '#FDEFEA')   # F5, the fifth mismatch
tint(1302, 1610, TOP_TINT, BOT_TINT, '#FFF7E4')   # owner hold / reset applied
tint(1610, 1992, TOP_TINT, BOT_TINT, '#F0F5F8')   # retrain window

# timing event coordinates
B = [470, 598, 726, 854, 982, 1110, 1238]          # frame cell boundaries
E = B[1:]                                            # frame_end of F0..F5
T_ERR_UP = 1242
T_S1_UP, T_S2_UP = 1268, 1290
T_HOLD_UP = 1308
T_NR_FALL = 1312
T_DW_UP = 1316
T_ERR_DN = 1318
T_S1_DN, T_S2_DN = 1340, 1362
T_PHY_FALL = 1316
T_CRD_FALL = 1470
T_DEB_FALL = 1505
T_HOLD_DN = 1608
T_PHY_RISE = 1608
T_CRD_RISE = 1880
T_DEB_RISE = 1920
T_NR_RISE = 1935

# guides + badges
for gx in (T_ERR_UP, T_S2_UP, T_HOLD_UP, T_ERR_DN, T_CRD_FALL, T_HOLD_DN, T_DEB_FALL, T_DEB_RISE, T_NR_RISE, T_CRD_RISE):
    guide(gx, RA[0] - 24, BOT_TINT)
badge(1242, 153, '①', S.CTL, 11, 13)
badge(1290, 153, '②', PURPLE, 10.5, 12.5)
badge(1316, 153, '③④', S.AMBER_D, 15, 12.2)
badge(1470, 153, '⑤', '#2E6B8E', 11, 13)
badge(1608, 153, '⑥', S.AMBER_D, 11, 13)
badge(1880, 153, '⑦', S.TEAL, 11, 13)

# ---- row 1: frames F0..F5
row_label(r_frame, '帧（frame）', S.INK, 17.5)
busrow(r_frame, [
    (B[0], B[1], 'F0 种子', BLUE_F, S.BLUE, S.BLUE),
    (B[1], B[2], 'F1 错', '#FDECE7', S.CTL, S.CTL),
    (B[2], B[3], 'F2 错', '#FDECE7', S.CTL, S.CTL),
    (B[3], B[4], 'F3 错', '#FDECE7', S.CTL, S.CTL),
    (B[4], B[5], 'F4 错', '#FDECE7', S.CTL, S.CTL),
    (B[5], B[6], 'F5 错（第5次）', '#FBD9CE', S.CTL, S.CTL),
    (B[6], X1, '空闲 / 复位 / 重训：无有效配置帧被 checksum 监视', GREY_F, '#B8C4CE', GREY_T),
], size=16.8)

# ---- row 2: frame_end_a pulses
row_label(r_fe, 'frame_end_a', S.BLUE)
pulse(r_fe, [e - 10 for e in E], 10, S.BLUE, 2.7)

# ---- row 3: unmatch_cnt_a
row_label(r_cnt, 'unmatch_cnt_a[2:0]', S.BLUE)
cnt_spans = [(B[0], B[2], '0', BLUE_F, S.BLUE, S.BLUE),
             (B[2], B[3], '1', BLUE_F, S.BLUE, S.BLUE),
             (B[3], B[4], '2', BLUE_F, S.BLUE, S.BLUE),
             (B[4], B[5], '3', BLUE_F, S.BLUE, S.BLUE),
             (B[5], B[6], '4', BLUE_F, S.BLUE, S.BLUE),
             (B[6], T_ERR_DN, '5（饱和）', '#CFE2F7', S.BLUE, S.BLUE),
             (T_ERR_DN, X1, '0（异步清 0）', GREY_F, '#B8C4CE', GREY_T)]
busrow(r_cnt, cnt_spans, size=16.8)

# ---- row 4: ng_unlock_err_a = NG_UNLOCK_ERR
row_label(r_err, 'ng_unlock_err_a = NG_UNLOCK_ERR', S.CTL, 17.0)
step(r_err, [(T_ERR_UP, 1), (T_ERR_DN, 0)], S.CTL, 3.1)

# ---- row 5: direct-write enable !chksum_mode
row_label(r_dw, '!chksum_mode（直写使能）', S.TEAL, 17.0)
step(r_dw, [(T_DW_UP, 1)], S.TEAL, 2.7)

# ---- row 6: ghost of the deleted one-shot (counterfactual, dashed)
row_label(r_ghost, '旧 unlock_one_shot_a（已删除）', '#9B5A4E', 16.0)
step(r_ghost, [(B[6], 1), (B[6] + 128, 0)], '#B56A5A', 2.3, 0, 2)
S.cross(B[6] + 64, r_ghost - 12, 9, S.CTL, 3.2)
S.label(B[6] + 142, r_ghost - 12, '旧：F6 整帧直写一帧 —— 已废除，仅反事实示意', 14.2, S.CTL, 'l', False)

# ---- row 7: chksum_mode
row_label(r_chk, 'chksum_mode', S.BLUE)
step(r_chk, [(T_DW_UP, 0)], S.BLUE, 2.7, 1)

# ---- rows 8/9: 2FF synchronizer in OSC_CLK (names illustrative)
row_label(r_s1, 'ng_err_s1（OSC_CLK 2FF）', PURPLE, 16.6)
step(r_s1, [(T_S1_UP, 1), (T_S1_DN, 0)], PURPLE, 2.5)
row_label(r_s2, 'ng_err_s2（OSC_CLK 2FF）', PURPLE, 16.6)
step(r_s2, [(T_S2_UP, 1), (T_S2_DN, 0)], PURPLE, 2.5)

# ---- row 10: owner hold (recommended RTL)
row_label(r_hold, 'ng_rst_hold（RSTN 域，建议）', S.AMBER_D, 16.8)
step(r_hold, [(T_HOLD_UP, 1), (T_HOLD_DN, 0)], S.AMBER_D, 3.0)

# ---- row 11: PHY reset outputs (recommended, active low)
row_label(r_phy, 'BWDBL_PHY_RSTN / N_RST_PHY（建议）', S.AMBER, 16.2)
step(r_phy, [(T_PHY_FALL, 0), (T_PHY_RISE, 1)], S.AMBER, 2.6, 1)

# ---- row 12: N_RST_NLOCK / NORMAL
row_label(r_nr, 'N_RST_NLOCK / _NORMAL', S.TEAL, 17.0)
step(r_nr, [(T_NR_FALL, 0), (T_NR_RISE, 1)], S.TEAL, 3.1, 1)

# ---- row 13: CRDONE (analog macro output, black-box assumption)
row_label(r_crd, 'CRDONE（宏输出，待确认）', '#2E6B8E', 16.8)
step(r_crd, [(T_CRD_FALL, 0), (T_CRD_RISE, 1)], '#2E6B8E', 2.7, 1)

# ---- row 14: LOCK_FREQ_DEB
row_label(r_deb, 'LOCK_FREQ_DEB（去抖后）', S.BLUE, 16.8)
step(r_deb, [(T_DEB_FALL, 0), (T_DEB_RISE, 1)], S.BLUE, 2.7, 1)

# ---- Panel A footnotes
fa = 660
footnote(fa + 0 * 22, '①  F5 frame_end：沿前 unmatch_cnt_a=4、cmp_valid_a=1、!match_a → ng_unlock_err_a↑（同沿计数→5 饱和）。F0 仅作种子：prev_valid_a=0 → 不比较、不计 mismatch。', '#243E53')
footnote(fa + 1 * 22, '②  ng_err_s1 / s2 在 OSC_CLK 域两级同步，s2d 再延迟一拍 → ng_err_rise = s2 & ~s2d。   ③  下一 OSC 沿装入计数 N 并置 ng_rst_hold↑（专用 flop，仅 RSTN 异步复位）→ N_RST_NLOCK↓ / _NORMAL↓，数字域立即异步清零。', '#243E53')
footnote(fa + 2 * 22, '④  N_RST_NLOCK_NORMAL↓ 异步清 ng_unlock_err_a → NG_UNLOCK_ERR↓；此时 hold 仍为 1，复位脉宽完整（ERR 自清是正常握手）。F0..F5 期间 !chksum_mode=0，无受保护寄存器被直写。', '#243E53')
footnote(fa + 3 * 22, '⑤  若 owner 同时拉低 BWDBL_PHY_RSTN / N_RST_PHY：期望 CRDONE↓ → LOCK_FREQ_DEB↓（宏黑盒行为，待模拟/系统确认）。   ⑥  hold 计数结束↓：PHY 复位释放并开始重训；数字域仍因 LOCK_FREQ_DEB=0 保持复位。', '#243E53')
footnote(fa + 4 * 22, '⑦  重训完成 CRDONE↑ → LOCK_FREQ_DEB↑ → N_RST_NLOCK↑ 释放，进入 Panel B。   红色虚线与红叉为旧 unlock_one_shot_a 的反事实示意（它在 F5 后置位、下一帧 F6 直写一帧）——新 RTL 已无此路径。', '#7A3B30')

# =====================================================================
# PANEL B : after reset release - plaintext first frame, then M1/M2/M3
# =====================================================================
PB_Y, PB_H = 794, 562
S.lane(24, PB_Y, 1992, PB_H, '#F8FCF9', '#CDE5D7', 1.4)
S.title_row(44, 818, 1954, 'Panel B — 复位后重发与 checksum 恢复（逻辑示意；同一张图的延续，非等周期）',
            '首帧明文直写生效（不参与 checksum） → K1 重新识别 → M1 种子 / M2 匹配 / M3 提交', S.TEAL)

YB = 842
PB = 42
RB = [YB + i * PB for i in range(10)]
(b_nr, b_lat, b_chk, b_frm, b_fs, b_fe, b_dw, b_act, b_uen, b_cmp) = RB

REL = 560
S0_END = 800
K1_RISE = 812
CHK_RISE = 822
M0, M1_, M2_, M3_ = 836, 1186, 1536, 1886          # M1..M3 frame cell boundaries
END_B = 1992
TOP_B, BOT_B = 832, RB[-1] + 24

# tint first-frame window (chksum_mode=0 spans reset release -> K1 relatch)
tint(REL, M0, TOP_B, BOT_B, '#FFF9E3')
tint(M0, END_B, TOP_B, BOT_B, '#F1FAF5')

for gx in (REL, K1_RISE, CHK_RISE, M0, M1_, M2_, M3_):
    guide(gx, TOP_B, BOT_B, '#D8E7DD', 1.1)

# ---- rows
row_label(b_nr, 'N_RST_NLOCK_NORMAL', S.TEAL, 17.0)
step(b_nr, [(REL, 1)], S.TEAL, 3.0, 0)

row_label(b_lat, 'K1_FIND_LATCH_1D', S.BLUE, 17.0)
step(b_lat, [(K1_RISE, 1)], S.BLUE, 2.6, 0)

row_label(b_chk, 'chksum_mode', S.BLUE, 17.0)
step(b_chk, [(CHK_RISE, 1)], S.BLUE, 2.8, 0)

row_label(b_frm, '帧类型', S.INK, 17.2)
busrow(b_frm, [
    (X0, REL, '复位中', GREY_F, '#B8C4CE', GREY_T),
    (REL, S0_END, 'S0 首帧 K4+CTRL_F+明文 setting', AMBER_F, AMBER_S, AMBER_T),
    (M0, M1_, 'M1（被监视）', BLUE_F, S.BLUE, S.BLUE),
    (M1_, M2_, 'M2（被监视）', BLUE_F, S.BLUE, S.BLUE),
    (M2_, M3_, 'M3（被监视）', BLUE_F, S.BLUE, S.BLUE),
], size=16.8)

row_label(b_fs, 'frame_start_a', S.BLUE)
pulse(b_fs, [M0, M1_, M2_], 10, S.BLUE, 2.7)

row_label(b_fe, 'frame_end_a', S.BLUE)
pulse(b_fe, [M1_ - 10, M2_ - 10, M3_ - 10], 10, S.BLUE, 2.7)

row_label(b_dw, '!chksum_mode（首帧直写）', S.TEAL, 16.8)
step(b_dw, [(CHK_RISE, 0)], S.TEAL, 2.9, 1)

row_label(b_act, '受保护 active（含 SCREN）', S.INK, 16.8)
busrow(b_act, [
    (X0, REL, '复位值 0', GREY_F, '#B8C4CE', GREY_T),
    (REL, S0_END, '首帧逐拍直写（含 SCREN）', AMBER_F, AMBER_S, AMBER_T),
    (S0_END, END_B, '已生效 = TX setting 值（含 SCREN） · shadow 同步更新 · 后续仅同值提交', GREEN_F, GREEN_S, GREEN_T),
], size=16.8)

row_label(b_uen, 'update_en_a', S.CTL)
pulse(b_uen, [M3_ - 12], 12, S.CTL, 3.1)

row_label(b_cmp, '被监视帧 checksum 比较', S.INK, 16.8)
busrow(b_cmp, [
    (X0, REL, '复位', GREY_F, '#B8C4CE', GREY_T),
    (REL, M0, 'S0：不参与 checksum（无帧边界）', '#FFF3C4', AMBER_S, AMBER_T),
    (M0, M1_, 'M1：仅作种子（prev_valid=0，不比较）', BLUE_F, S.BLUE, S.BLUE),
    (M1_, M2_, 'M2：匹配 → match_cnt_a=1', GREEN_F, GREEN_S, GREEN_T),
    (M2_, M3_, 'M3：再匹配 → update_en_a=1 同值提交', '#C9EEDC', '#1F7A5C', GREEN_T),
], size=16.8)

# tiny in-row annotation (only where it cannot touch another row)
S.label(M3_ + 4, b_uen - 1, 'M3 帧尾提交', 13.2, S.CTL, 'l', False)

# ---- Panel B footnotes
fb = 1262
footnote(fb + 0 * 22, '①  复位释放（N_RST_NLOCK_NORMAL↑）：K1_FIND_LATCH_1D 仍为 0 → chksum_mode=0 窗口。S0 首帧在窗口内：不产生 frame_start_a / frame_end_a，状态机保持复位值，不计 mismatch、不置错。', '#1D4A40')
footnote(fb + 1 * 22, '②  S0 期间 !chksum_mode=1：明文 DATA 逐拍直写 active + shadow（含 SCREN）→ 直接生效，不需要等 M1~M3；前提：首帧必须是真明文（窗口无 checksum 保护）。', '#1D4A40')
footnote(fb + 2 * 22, '③  K1 重新识别 → K1_FIND_LATCH_1D↑ → chksum_mode↑。M1 仅写 prev_xsum_a 作种子（prev_valid_a=0，不比较、不计 mismatch、不提交）；M2 与 M1 一致 → match_cnt_a=1（旧值 0，update_en_a=0）；M3 再一致 → update_en_a=1 @ frame_end，shadow→active 同值提交。', '#1D4A40')
footnote(fb + 3 * 22, '④  setting 要 SCREN=1 时：解扰器在之后的 K3_FIND 才采 R_SCREN，TX 应在该 K3 之后再切回加扰（或保持明文覆盖 M1~M3 更稳妥）；TX 过早切加扰则被监视帧解错，连续 5 次合法 mismatch 将再次置位 NG_UNLOCK_ERR（回 Panel A）。', '#7A3B30')

# ---- footer
S.footer(W, H, '数据来源：07.NG解锁错误信号方案/LC_CPUWR.v（2026-12-18 提案副本）与 06 阶段分析（复位后首帧规则按 2026-12-18 ymzhu 指正）。',
         'logical timing, not simulation · reset-owner circuit is a recommendation · no RTL simulation was run · 2026-12-18')

S.finish('new_timing', ROOT)

# ymzhu 2026-12-18 17:30
