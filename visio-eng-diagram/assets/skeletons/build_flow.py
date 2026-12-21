"""Design-idea / RTL flow diagram for the 2026-12-18 NG Unlock error-signal scheme.

Run from the item root:  python gen/build_flow.py
Outputs: new_flow.vsdx (native Visio page XML) + new_flow.png (2x preview).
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

W, H = 2040, 1540

S.begin('NG Unlock 新方案：设计思路与代码流程',
        '2026-12-18 proposal  |  LC_CPUWR（07 副本）已实现  +  reset owner（建议示意）',
        W, H)

# ===================================================================
# BAND 1 : detection inside LC_CPUWR (retained checksum + sticky flag)
# ===================================================================
S.lane(24, 92, 1992, 442, S.LANE_BLUE)
S.title_row(40, 115, 1976,
            '① 检测 / LC_CPUWR · WCK1_A 域 —— 保留 checksum 状态机，第 5 次连续合法 mismatch 置位 sticky 错误标志（已实现于 07 副本）',
            '数据来源：07…/LC_CPUWR.v  :631 / :3023-3063 / :3095-3144', S.BLUE)

# ---- top row: data path
S.card(46, 154, 276, 112, 'K1..K4 + CTRL_F → 帧数据',
       ['RX 解调、解扰（首帧明文）', '每帧给出 DATA_C / D / F', '帧首 ADDR00_F，帧尾 ADDR39_F_TEST'],
       fill=S.WHITE, stroke=S.INK, tsize=18.5, ssize=14.8)
S.arrow((322, 210), (356, 210))

S.card(356, 154, 276, 112, 'checksum 累加（保留）',
       ['xsum_a：帧首存首字节', '中间字节逐拍 XOR 累加', '帧尾拼 xdata_a → 8-bit XOR'],
       fill=S.WHITE, stroke=S.INK, tsize=19, ssize=15)
S.arrow((632, 210), (666, 210))

S.card(666, 154, 448, 112, '帧尾比较 match_a（保留）',
       ['match_a = ((xsum_a ^ xdata_a) == prev_xsum_a) && frame_end_a',
        'prev_xsum_a ← 上一完整帧的 XOR（M1 仅写入它作种子）',
        '仅当 chksum_mode=1 时 frame_start_a / frame_end_a 才产生'],
       fill='#FFF9DF', stroke=S.INK, tsize=19, ssize=14.6)
S.arrow((1114, 210), (1148, 210))

S.card(1148, 154, 330, 112, '合法比较？cmp_valid_a',
       ['cmp_valid_a = prev_valid_a & frm_seen_start_a',
        'prev_valid_a：上一帧是真实完整帧',
        'frm_seen_start_a：本帧见过 ADDR00_F'],
       fill='#E6F0FB', stroke=S.BLUE, title_color=S.BLUE, tsize=19, ssize=14.4)
S.arrow((1522, 210), (1478, 210), c=S.PURPLE)

S.card(1522, 154, 460, 112, '模式门控 chksum_mode（保留）',
       ['(R_REG07_F[3:0] != 4\'h5) && !I_TEST_REG_EN && K1_FIND_LATCH_1D',
        '= 1：监视 checksum；受保护寄存器只许 shadow + update_en_a 提交',
        '= 0：明文 / 普通直写（含复位后首帧窗口）；计数器同步清 0'],
       fill=S.PURPLE_FILL, stroke=S.PURPLE, title_color=S.PURPLE, tsize=19, ssize=14.2)

# ---- lower row: three outcomes + counter + sticky flag
S.card(46, 318, 440, 180, '合法且匹配 → 正常校验路径（保留）',
       ['match_eff_a = match_a & cmp_valid_a = 1',
        'match_cnt_a <= 1；unmatch_cnt_a <= 0',
        'update_en_a = chksum_mode ? (match_cnt_a & match_eff_a) : 0',
        '旧 match_cnt_a=1（连续匹配）→ 本帧尾 update_en_a=1',
        'shadow_xx_F → active 同值提交（含 SCREN、R_REG39_F）'],
       fill='#E7F6F0', stroke=S.TEAL, title_color=S.TEAL, tsize=18.5, ssize=14.5)
S.arrow((1180, 266), (1180, 280), (266, 280), (266, 318), c=S.TEAL)

S.card(526, 318, 420, 180, '合法 mismatch → unmatch_cnt_a 累加',
       ['frame_end_a & cmp_valid_a & !match_a：+1，封顶 5',
        '合法 match：清 0；非法比较：保持原值',
        '!chksum_mode 时同步清 0；异步复位清 0',
        '必须是“连续合法”mismatch：非法帧不计数、seed 不清零'],
       fill='#E4EFFB', stroke=S.BLUE, title_color=S.BLUE, tsize=18.5, ssize=14.6)
S.arrow((1313, 266), (1313, 298), (736, 298), (736, 318), c=S.BLUE)

S.card(982, 318, 448, 180, '第 5 次连续合法 mismatch → 置位 sticky 错误标志',
       ['frame_end_a && (unmatch_cnt_a == 3\'d4) && cmp_valid_a && !match_a',
        '→ ng_unlock_err_a <= 1\'b1（沿前计数为 4，同沿计数加到 5）',
        '无 else：置位后保持 1；后续 match / mismatch / !chksum_mode / 测试模式均不清 0',
        '唯一清 0：N_RST_NLOCK_NORMAL 异步复位（reset owner 施加 unlock reset）'],
       fill='#FFE6D9', stroke=S.CTL, title_color=S.CTL, tsize=18.5, ssize=14.2, weight=2.3)
S.arrow((946, 408), (982, 408), c=S.CTL)

S.card(1466, 318, 516, 180, '非法比较 → 不置位、不计数（保护逻辑保留）',
       ['cmp_valid_a=0 的例子：M1 种子（prev_valid=0）、幻影帧、截断帧',
        'match_eff_a=0 → 不提交；unmatch_cnt_a 保持；match_cnt_a 清 0',
        '不满足置位条件中的 cmp_valid_a，绝不置位 ng_unlock_err_a',
        'prev_xsum_a 仍可锁存，但 prev_valid_a=0 把它与后续比较隔离'],
       fill=S.GREY_FILL, stroke=S.GREY_STROKE, title_color=S.DIM, tsize=18.5, ssize=14.4)
S.arrow((1446, 266), (1446, 280), (1724, 280), (1724, 318), c=S.GREY_STROKE)

# ===================================================================
# BAND 2 : output + deleted old bypass
# ===================================================================
S.lane(24, 550, 1992, 228, S.LANE_WARM)
S.title_row(40, 573, 1976, '② 错误输出 / 旧 one-shot 直写旁路已删除', 'CPUWR 不再执行任何 NG 直写或复位动作', S.CTL)

# connector: sticky flag -> output block (routed below the title)
S.arrow((1206, 498), (1206, 594), (430, 594), (430, 606), c=S.CTL, weight=2.4)

S.card(46, 606, 768, 150, 'NG_UNLOCK_ERR = ng_unlock_err_a（新 1-bit output，已实现）',
       ['active high · WCK1_A 域触发器 Q 直出：assign NG_UNLOCK_ERR = ng_unlock_err_a（无组合毛刺源）',
        'sticky：后续合法 match / mismatch、退出 chksum_mode、I_TEST_REG_EN=1 均不清 0',
        '唯一清零点：N_RST_NLOCK_NORMAL 异步复位（reset owner 施加 unlock reset 时自动撤销）',
        '→ 送 reset owner 采样（跨时钟域，见 ③）；是否拉低 / 复位时序完全由 reset owner 负责'],
       fill='#FFE3D6', stroke=S.CTL, title_color=S.CTL, tsize=19, ssize=14.6, weight=2.2)

# deleted bypass: dashed red frame, old identifier never appears as live code
S.poly([(850, 606), (1982, 606), (1982, 756), (850, 756), (850, 606)], S.CTL, 2.4, '#FFF3EE', 'DeletedBypass', dash=2)
S.cross(878, 632, 8, S.CTL, 3.2)
S.label(896, 632, '旧 one-shot 直写旁路：23 处已全部删除（07 副本旧标识符 0 命中）', 19, S.CTL, 'l', True)
lines = [
    '旧：if (!chksum_mode || unlock_one_shot_a)  →  新：if (!chksum_mode)      （22 个受保护寄存器门控，含 SCREN）',
    '旧：R_REG39_F 门控含 one_shot                  →  新：(!chksum_mode) || update_en_a（保留 update_en_a）',
    '旧行为（已废除）：F6 整帧把可能错误的未解调 DATA 直写 active → 丢配置 / 破坏保护；现在 mismatch 帧只写 shadow，不提交',
    'chksum_mode=1：受保护寄存器只能 shadow 暂存 + update_en_a 提交；chksum_mode=0（普通 / I2C 测试 / 复位后首帧窗口）直写保留',
]
for i, t in enumerate(lines):
    fs = S.fit_size(t, 1132 - 2 * 18, 15.2)
    S.label(868, 659 + i * 23.5, t, fs, '#6B3A2A', 'l', False)
# ===================================================================
# BAND 3 : reset owner (recommendation, not implemented RTL)
# ===================================================================
S.lane(24, 792, 1992, 356, S.AMBER_SOFT, stroke='#E8C98F', weight=1.4)
S.title_row(40, 817, 1976, '③ reset owner 侧：采样 → 锁存展宽 → 施加复位（建议示意，非已实现 RTL）',
            '最终由 owner 定  ·  RESET OWNER = RECOMMENDATION ONLY', S.AMBER_D)

# connector from NG_UNLOCK_ERR output into the owner sampling chain
S.arrow((790, 756), (790, 838), (160, 838), (160, 856), c=S.AMBER, weight=2.3)

S.card(46, 856, 210, 150, '采样输入', ['NG_UNLOCK_ERR', '源域：WCK1_A', 'sticky 高电平', '（保持到被复位清除）'],
       fill=S.WHITE, stroke=S.AMBER, title_color=S.AMBER_D, tsize=19, ssize=15)
S.arrow((256, 931), (284, 931), c=S.AMBER)

S.card(284, 856, 250, 150, 'OSC_CLK 域 2FF 同步', ['ng_err_s1 <= NG_UNLOCK_ERR', 'ng_err_s2 <= ng_err_s1', '至少两级触发器；另设', 's2d 延迟一拍作边沿检测'],
       fill=S.AMBER_FILL, stroke=S.AMBER, title_color=S.AMBER_D, tsize=18.5, ssize=14.4)
S.arrow((534, 931), (562, 931), c=S.AMBER)

S.card(562, 856, 240, 150, '上升沿检测（one-shot）', ['ng_err_s2 与延迟拍 s2d', 'ng_err_rise = s2 & ~s2d', '只在新的上升沿发一次', '（不用电平重触发）'],
       fill=S.AMBER_FILL, stroke=S.AMBER, title_color=S.AMBER_D, tsize=18.5, ssize=14.4)
S.arrow((802, 931), (830, 931), c=S.AMBER)

S.card(830, 856, 306, 268, 'OSC_CLK + RSTN：hold 展宽（关键）',
       ['全部 OSC_CLK 采样；仅 RSTN 异步复位', 'ng_cnt / ng_rst_hold：上升沿装入 N', '专用 flop 锁存保持 N 拍，无毛刺', '不可用 ERR 组合门控复位！', '否则 ERR↑→reset↓→ERR 自清', '→ reset↑ 变成窄毛刺', 'owner 用自己锁存的 hold', '完成复位脉宽，不依赖 ERR 常高'],
       fill='#FFE2B5', stroke=S.AMBER_D, title_color=S.AMBER_D, tsize=17.8, ssize=14.2, weight=2.2)

# branch A : digital reset (mandatory)
S.arrow((1136, 919), (1170, 919), c=S.AMBER_D, weight=2.3)
S.card(1170, 856, 812, 126, '分支 A（核心）：驱动 N_RST_NLOCK 低 → 数字域异步清零',
       ['N_RST_NLOCK_NORMAL = 0 → SCREN→0 · 解扰 KEY/SYNC→0 · checksum FSM→0 · ng_unlock_err_a→0',
        '→ NG_UNLOCK_ERR 随异步复位自动撤销；这是正常握手，不是丢失错误证据',
        'owner 的 hold 仍在继续 → 复位脉宽完整；释放由 owner 决定（见 ④）'],
       fill='#FFFBF3', stroke=S.AMBER, title_color=S.AMBER_D, tsize=19, ssize=15, align='l', pad=18)

# branch B : PHY reset + retrain (recommended together, black-box assumptions)
S.arrow((1136, 1036), (1170, 1036), c=S.AMBER, weight=2.3, dash=2)
S.card(1170, 998, 812, 126, '分支 B（建议同时）：复位 RX PHY 宏 → 期望 CRDONE↓ → TX 重训 → CRDONE↑',
       ['BWDBL_PHY_RSTN / N_RST_PHY → 低 → 复位 RX PHY 宏 → 期望 cr_done_lane 自行下降（宏黑盒，待模拟确认）',
        'CRDONE↓ → LOCK_FREQ_DEB=0 → TX 重训 → CRDONE↑ → LOCK_FREQ_DEB=1 → 释放数字复位',
        '数字释放条件仍是 N_RST_NLOCK = RSTN & LOCK_FREQ_DEB（| I_TEST_REG_EN 旁路）；I_TEST_REG_EN=1 时 chksum_mode=0，不会置位 ERR'],
       fill='#FFFBF3', stroke=S.AMBER, title_color=S.AMBER_D, tsize=19, ssize=14.6, align='l', pad=18, stroke_dash=2)

# ===================================================================
# BAND 4 : behaviour after reset release
# ===================================================================
S.lane(24, 1164, 1992, 330, S.LANE_GREEN)
S.title_row(40, 1189, 1976, '④ 复位释放后：首帧明文直写生效（不参与 checksum）→ checksum 重建 → M1 种子 / M2 匹配 / M3 提交',
            '现有 RTL 行为（ymzhu 2026-12-18 指正）；非新增逻辑', S.TEAL)

top = 1232
h = 206
cy = top + h / 2
xs = [46, 296, 646, 902, 1170, 1438, 1706]
ws = [230, 330, 236, 248, 248, 248, 276]

S.card(xs[0], top, ws[0], h, 'G1 复位释放',
       ['N_RST_NLOCK 回高', 'N_RST_NLOCK_NORMAL→1', 'K1_FIND_LATCH_1D=0', '→ chksum_mode=0 窗口', '（TX 重训完成、', '复位释放之后）'],
       fill=S.WHITE, stroke=S.TEAL, title_color=S.TEAL, tsize=19, ssize=15)

S.card(xs[1], top, ws[1], h, 'G2 首帧：明文直接生效',
       ['TX 重训后首个 K4+CTRL_F', '+ 明文 setting 帧', '不参与 checksum：', 'chksum_mode=0 → 无 frame_start / frame_end', '状态机保持复位值', '!chksum_mode=1 → 明文 DATA', '直写 active + shadow（含 SCREN）'],
       fill='#FFF3C4', stroke=S.TEAL, title_color=S.TEAL, tsize=19, ssize=14.8, weight=2.2)

S.card(xs[2], top, ws[2], h, 'G3 K1 重新识别',
       ['K1_FIND_LATCH → 1', 'K1_FIND_LATCH_1D=1', '→ chksum_mode=1', '进入 checksum 监视', '（首帧结束后）'],
       fill=S.WHITE, stroke=S.TEAL, title_color=S.TEAL, tsize=19, ssize=15)

S.card(xs[3], top, ws[3], h, 'G4 M1：仅作种子',
       ['chksum_mode=1 后首个', '被监视完整帧', 'prev_valid_a=0', '→ cmp_valid_a=0', '不比较、不计 mismatch、', '不置 match_cnt、不提交', '只写 prev_xsum_a 作种子'],
       fill=S.WHITE, stroke=S.TEAL, title_color=S.TEAL, tsize=19, ssize=14.8)

S.card(xs[4], top, ws[4], h, 'G5 M2：匹配 M1',
       ['checksum 相同 → match_eff_a=1', 'match_cnt_a <= 1', '此时旧 match_cnt_a=0', '→ update_en_a 仍为 0', 'unmatch_cnt_a 清 0', '（仅计匹配，不提交）'],
       fill=S.WHITE, stroke=S.TEAL, title_color=S.TEAL, tsize=19, ssize=14.8)

S.card(xs[5], top, ws[5], h, 'G6 M3：匹配 → 提交',
       ['match_eff_a=1 且旧 match_cnt_a=1', '→ update_en_a=1 @ frame_end', 'shadow → active 同值提交', '（含 shadow_00_F[4] SCREN）', '此后连续匹配可持续提交', 'active 已是首帧写对的正确值'],
       fill='#E7F6F0', stroke=S.TEAL, title_color=S.TEAL, tsize=18.5, ssize=14.5)

S.card(xs[6], top, ws[6], h, 'G7 风险 / 失败路径',
       ['若首帧不是真明文：', '乱数直写 active（无保护）', '若 TX 过早切回加扰：', '被监视帧解错 → 连续 5 次', '合法 mismatch → 再次置位', 'NG_UNLOCK_ERR → 回到 ③', '由 reset owner 再次复位'],
       fill='#FFE9E2', stroke=S.CTL, title_color=S.CTL, tsize=19, ssize=14.8)

for i in range(6):
    S.arrow((xs[i] + ws[i], cy), (xs[i + 1], cy), c=S.TEAL, weight=2.3)

# footnotes inside band 4
D.label(46, 1466, '关键前提：首帧必须真明文（窗口无 checksum 保护）。若 setting 要 SCREN=1，解扰器在之后的 K3_FIND 才采 R_SCREN，TX 应在该 K3 之后再切回加扰。',
        16, S.CTL, 'l', True)
D.label(46, 1487, '否则被监视帧会解错并累计 mismatch；注意首帧由明文直写生效，不需要等 M1~M3 三帧一致才写入。', 15, S.DIM, 'l', False)

S.footer(W, H, '数据来源：07.NG解锁错误信号方案/LC_CPUWR.v（2026-12-18 提案副本，已静态核对）+ 01_RTL改动说明.md；reset owner 侧为建议示意，非已实现 RTL。',
         'logical flow, not simulation · 实线=已实现 RTL · 琥珀/虚线=owner 建议 · 2026-12-18')

S.finish('new_flow', ROOT)

# ymzhu 2026-12-18 17:30
