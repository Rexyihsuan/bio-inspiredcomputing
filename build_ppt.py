# -*- coding: utf-8 -*-
# SpGesture 期末報告投影片：Intro / Related Work / Method / Results / Conclusion
# 依課程要求，每頁標註「AI 生成內容 (AI-generated)」。
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

NAVY   = RGBColor(0x16, 0x2A, 0x4D)
ACCENT = RGBColor(0x4F, 0xA8, 0xD8)
GREY   = RGBColor(0x3A, 0x3A, 0x3A)
SOFT   = RGBColor(0x6B, 0x6B, 0x6B)
FAINT  = RGBColor(0xA6, 0xAD, 0xBA)
LIGHT  = RGBColor(0xF1, 0xF4, 0xF9)
CARDBG = RGBColor(0xEE, 0xF4, 0xFA)
CODEBG = RGBColor(0x1B, 0x1E, 0x29)
CODEFG = RGBColor(0xD7, 0xDD, 0xE8)
COMMENT= RGBColor(0x7E, 0x8A, 0x9E)
GREEN  = RGBColor(0x2E, 0x8B, 0x57)
RED    = RGBColor(0xB5, 0x4A, 0x4A)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
KEYW   = RGBColor(0x6F, 0xB5, 0xE8)
AMBER  = RGBColor(0xC8, 0x86, 0x1E)

ZH, MONO = "Microsoft JhengHei", "Consolas"
CIRCLE = ["1", "2", "3", "4", "5"]
AI_TAG = "AI-generated content · 本頁內容由 AI 協助生成"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def _font(run, name):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {}); rPr.append(el)
        el.set("typeface", name)


def box(slide, l, t, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE):
    sp = slide.shapes.add_shape(shape, l, t, w, h)
    sp.shadow.inherit = False
    if fill is None: sp.fill.background()
    else: sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line is None: sp.line.fill.background()
    else: sp.line.color.rgb = line; sp.line.width = Pt(lw)
    return sp


def text(slide, l, t, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space=4, font=ZH, wrap=True):
    tb = slide.shapes.add_textbox(l, t, w, h); tf = tb.text_frame
    tf.word_wrap = wrap; tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space); p.space_before = Pt(0)
        for (txt, sz, col, bold) in para:
            r = p.add_run(); r.text = txt
            r.font.size = Pt(sz); r.font.bold = bold; r.font.color.rgb = col
            _font(r, font)
    return tb


def badge(slide, l, t, d, num, fill=ACCENT):
    c = box(slide, l, t, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame; tf.word_wrap = False
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = num
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = WHITE
    _font(r, MONO)


def ai_footer(slide):
    # 課程要求：標註 AI 生成內容
    bar = box(slide, Inches(8.93), Inches(7.12), Inches(4.4), Inches(0.3),
              fill=RGBColor(0xFB, 0xF3, 0xDF))
    tf = bar.text_frame; tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_top = 0; tf.margin_bottom = 0
    tf.margin_left = Inches(0.1); tf.margin_right = Inches(0.05)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "⚠ " + AI_TAG
    r.font.size = Pt(9); r.font.color.rgb = AMBER; r.font.bold = True
    _font(r, ZH)


def header(slide, kicker, title):
    box(slide, 0, 0, SW, Inches(1.08), fill=NAVY)
    box(slide, 0, Inches(1.08), SW, Pt(3.5), fill=ACCENT)
    text(slide, Inches(0.5), Inches(0.14), Inches(12.3), Inches(0.34),
         [[(kicker, 12, ACCENT, True)]], anchor=MSO_ANCHOR.MIDDLE, font=MONO)
    text(slide, Inches(0.5), Inches(0.42), Inches(12.3), Inches(0.6),
         [[(title, 25, WHITE, True)]], anchor=MSO_ANCHOR.MIDDLE)
    ai_footer(slide)


def content_slide(kicker, title, blocks, body_size=14, lead=None):
    """blocks: list of (heading, [bullet, ...]). lead: optional intro line."""
    s = prs.slides.add_slide(BLANK)
    header(s, kicker, title)
    paras = []
    if lead:
        paras.append([(lead, body_size + 0.5, SOFT, False)])
    for head, bullets in blocks:
        paras.append([("■ " + head, body_size + 2, NAVY, True)])
        for b in bullets:
            paras.append([("     •  ", body_size, ACCENT, True),
                          (b, body_size, GREY, False)])
    text(s, Inches(0.55), Inches(1.32), Inches(12.2), Inches(5.7),
         paras, space=6)
    return s


def code_slide(file, title, lines, notes, csize=12.5):
    s = prs.slides.add_slide(BLANK)
    header(s, file, title)
    top = Inches(1.35)
    cl, cw = Inches(0.45), Inches(7.75)
    ch = SH - top - Inches(0.4)
    panel = box(s, cl, top, cw, ch, fill=CODEBG)
    tf = panel.text_frame; tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.24); tf.margin_top = Inches(0.16)
    tf.margin_right = Inches(0.08); tf.margin_bottom = Inches(0.08)
    for i, (ln, mk) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(0); p.space_before = Pt(0); p.line_spacing = 1.04
        body, _, cmt = ln.partition("  #")
        r = p.add_run(); r.text = body if body else " "
        r.font.size = Pt(csize); r.font.color.rgb = CODEFG; _font(r, MONO)
        if cmt:
            rc = p.add_run(); rc.text = "  #" + cmt
            rc.font.size = Pt(csize); rc.font.color.rgb = COMMENT; _font(rc, MONO)
        if mk is not None:
            rm = p.add_run(); rm.text = "      " + CIRCLE[mk]
            rm.font.size = Pt(csize); rm.font.bold = True
            rm.font.color.rgb = ACCENT; _font(rm, MONO)
    nx, nw = Inches(8.45), Inches(4.45)
    ntop, nbot = Inches(1.4), SH - Inches(0.5)
    gap = Inches(0.16)
    chh = (nbot - ntop - gap * (len(notes) - 1)) / len(notes)
    for i, note in enumerate(notes):
        y = ntop + (chh + gap) * i
        box(s, nx, y, nw, chh, fill=CARDBG, line=ACCENT, lw=1.0)
        d = Inches(0.42)
        badge(s, nx + Inches(0.16), y + (chh - d) / 2, d, CIRCLE[i])
        text(s, nx + Inches(0.74), y, nw - Inches(0.9), chh,
             [[(note, 14, GREY, False)]], anchor=MSO_ANCHOR.MIDDLE, space=2)
    return s


# ========================= Slide 1 : 封面 =========================
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, SW, SH, fill=NAVY)
box(s, Inches(0.9), Inches(3.75), Inches(2.4), Pt(4), fill=ACCENT)
text(s, Inches(0.9), Inches(1.95), Inches(11.5), Inches(1.1),
     [[("SpGesture：脈衝神經網路 sEMG 手勢辨識與來源無關域適應", 33, WHITE, True)]])
text(s, Inches(0.9), Inches(2.95), Inches(11.5), Inches(0.8),
     [[("Source-Free Domain-adaptive sEMG Gesture Recognition", 18, ACCENT, False)],
      [("with Jaccard Attentive Spiking Neural Network — NeurIPS 2024", 18, ACCENT, False)]])
text(s, Inches(0.9), Inches(4.05), Inches(11.5), Inches(1.1),
     [[("期末專題報告 · PyTorch / SpikingJelly 重現實作", 15, WHITE, False)],
      [("arXiv:2405.14398", 13, FAINT, False)]], space=7)
# 封面 AI 揭露框
box(s, Inches(0.9), Inches(5.7), Inches(11.5), Inches(0.95),
    fill=RGBColor(0x23, 0x3A, 0x60), line=AMBER, lw=1.25)
text(s, Inches(1.15), Inches(5.85), Inches(11.0), Inches(0.7),
     [[("⚠ AI 生成內容聲明：", 14, AMBER, True),
       ("本簡報之文字、圖表與程式碼說明均由 AI(Claude)協助生成,各頁右下角另有標註。", 13, WHITE, False)],
      [("程式碼已實際執行驗證;參考文獻與專業敘述請於正式報告前自行核對。", 12, FAINT, False)]], space=4)

# ========================= Slide 2 : 大綱 =========================
s = prs.slides.add_slide(BLANK)
header(s, "OUTLINE · 大綱", "報告架構")
items = [("1", "Introduction · 引言", "研究背景、核心挑戰與專題目標"),
         ("2", "Related Work · 相關研究", "sEMG 辨識、SNN、脈衝注意力、域適應"),
         ("3", "Method · 方法", "資料、ConvLIF、Jaccard 注意力、SFDA(含程式碼)"),
         ("4", "Results · 結果", "端到端執行與適應前後準確率"),
         ("5", "Conclusion · 結論", "成果、限制與未來工作")]
for i, (num, t, d) in enumerate(items):
    y = Inches(1.5) + Inches(1.02) * i
    box(s, Inches(0.9), y, Inches(11.5), Inches(0.86), fill=LIGHT, line=ACCENT)
    badge(s, Inches(1.1), y + Inches(0.21), Inches(0.44), num)
    text(s, Inches(1.8), y, Inches(10.4), Inches(0.86),
         [[(t, 17, NAVY, True), ("    " + d, 13, SOFT, False)]],
         anchor=MSO_ANCHOR.MIDDLE)

# ========================= 1. Introduction =========================
content_slide(
    "1 · INTRODUCTION", "引言：背景、挑戰與目標",
    [("研究背景", [
        "sEMG(表面肌電訊號):貼在前臂皮膚的電極,量測肌肉收縮的微弱電位",
        "可解碼使用者意圖手勢 → 義肢控制、VR/AR 手勢輸入、人機互動介面"]),
     ("核心挑戰", [
        "域漂移(domain shift):換姿勢、重新配戴電極、跨使用者 → 訊號分布改變,準確率大幅下降",
        "部署限制:上線後難以再蒐集帶標籤資料(隱私 + 人力成本)",
        "功耗:義肢/穿戴裝置需即時、低功耗推論"]),
     ("專題目標", [
        "重現 NeurIPS 2024 的 SpGesture:以 SNN + Jaccard 注意力 + 來源無關域適應(SFDA)同時面對上述問題",
        "原作者未公開程式碼與資料 → 採 clean-room 重現,並以合成 sEMG 端到端驗證整條 pipeline"])],
    body_size=14)

# ========================= 2. Related Work =========================
content_slide(
    "2 · RELATED WORK", "相關研究",
    [("sEMG 手勢辨識", [
        "傳統:手工特徵(RMS / MAV / 波形長度)+ SVM / LDA;常用 Ninapro 公開資料集",
        "深度學習:CNN / LSTM 端到端,準確率高但對 domain shift 敏感"]),
     ("脈衝神經網路 (SNN)", [
        "LIF 神經元 + 替代梯度(surrogate gradient)可直接訓練;框架如 SpikingJelly",
        "事件驅動、稀疏、低功耗,適合神經型態(neuromorphic)硬體"]),
     ("SNN 中的注意力", [
        "Spikformer / Spiking Self-Attention 將 Transformer 引入 SNN",
        "但點積注意力對二元脈衝不自然 → 本文改用 Jaccard 相似度"]),
     ("來源無關域適應 (SFDA)", [
        "傳統域適應需同時存取來源 + 目標資料;SFDA(如 SHOT, 2020)只用「訓練好的模型 + 無標籤目標」",
        "本文以膜電位記憶 + kNN 偽標籤 + 類別平衡實現,無需來源資料、無需標籤"])],
    body_size=13)

# ========================= 3. Method =========================
# 3-0 方法總覽(資料流)
s = prs.slides.add_slide(BLANK)
header(s, "3 · METHOD", "方法總覽:整體資料流與檔案對應")
steps = [("原始 sEMG", "8ch · 2000Hz"), ("RMS 特徵", "100ms 視窗"),
         ("ConvLIF 編碼", "→ 脈衝序列"), ("Jaccard 注意力", "脈衝相似度"),
         ("LIF 分類頭", "膜電位→logits")]
sfiles = ["synthetic.py", "synthetic.py", "conv_lif.py", "jaccard.py", "spgesture.py"]
n = len(steps); g = Inches(0.22)
bw = (SW - Inches(0.9) - g * (n - 1)) / n
for i, (t, d) in enumerate(steps):
    x = Inches(0.45) + (bw + g) * i
    box(s, x, Inches(1.7), bw, Inches(1.6), fill=LIGHT, line=ACCENT)
    text(s, x, Inches(1.8), bw, Inches(1.4),
         [[(t, 14, NAVY, True)], [(d, 11, SOFT, False)], [(sfiles[i], 10, ACCENT, False)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=6)
    if i < n - 1:
        text(s, x + bw, Inches(2.2), g, Inches(0.6), [[("→", 20, ACCENT, True)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
box(s, Inches(0.45), Inches(3.75), Inches(12.45), Inches(1.1), fill=RGBColor(0xEA,0xF4,0xEC), line=GREEN)
text(s, Inches(0.7), Inches(3.9), Inches(12.0), Inches(0.8),
     [[("SFDA(來源無關域適應):", 15, GREEN, True),
       ("換姿勢造成訊號漂移時,不用來源資料、不用目標標籤,自我恢復準確率", 14, GREY, False)],
      [("L = (1−α)·SNLL(p, 偽標籤) + α·KL(平均預測 ‖ 均勻)    →  memory.py · adapt.py",
        13, SOFT, False)]], space=6)
text(s, Inches(0.45), Inches(5.15), Inches(12.45), Inches(1.7),
     [[("三大關鍵設計", 15, NAVY, True)],
      [("•  全程脈衝多步模式 step_mode='m',張量帶時間維度 [T, B, C, L]", 13.5, GREY, False)],
      [("•  分類用 rate coding:T 步讀出膜電位取平均當 logits,此向量同時餵進 SFDA 記憶庫", 13.5, GREY, False)],
      [("•  Jaccard 相似度取代點積,對二元脈衝更自然且省算力(交集/聯集)", 13.5, GREY, False)]],
     space=5)

# 3-1 ~ 3-9 程式碼(去 AI 味 + 右側講解)
code_slide(
    "data/synthetic.py", "Method:資料處理 — RMS 特徵 + 姿勢漂移",
    [("def rms_features(raw, win_ms=100, step_ms=10, fs=2000):", None),
     ("    win  = int(fs * win_ms  / 1000)   # 100ms -> 200 點", 0),
     ("    step = int(fs * step_ms / 1000)", None),
     ("    C, S = raw.shape", None),
     ("    frames = 1 + (S - win) // step", None),
     ("    out = np.empty((C, frames), np.float32)", None),
     ("    for i in range(frames):", 1),
     ("        seg = raw[:, i*step : i*step + win]", None),
     ("        out[:, i] = np.sqrt((seg**2).mean(1) + 1e-12)", None),
     ("    return out", None),
     ("", None),
     ("def posture_shift(p):", 2),
     ("    gain, off = np.linspace(0.7, 1.3, 8), 0.0", None),
     ("    if p == 1: gain, off = gain[::-1],      0.15", None),
     ("    if p == 2: gain, off = np.roll(gain, 4), 0.30", None),
     ("    return gain.astype('float32'), off", None)],
    ["把毫秒換算成取樣點數(2000Hz 下 100ms = 200 個點)",
     "逐視窗算均方根 RMS = √(mean(x²)),把原始訊號壓成特徵序列 [C, L]",
     "每個姿勢套不同 gain / offset —— 這就是要被 SFDA 修正的「域漂移」"],
    csize=13)

code_slide(
    "models/lif.py", "Method:LIF 脈衝神經元",
    [("def make_lif(beta=0.5, vth=0.5):", None),
     ("    tau = 1 / (1 - beta)               # 論文 beta -> SJ 的 tau", 0),
     ("    return neuron.LIFNode(", None),
     ("        tau=tau,", None),
     ("        v_threshold=vth,", None),
     ("        v_reset=0.0,", None),
     ("        surrogate_function=surrogate.Sigmoid(alpha=4.0),", 1),
     ("        detach_reset=True,", None),
     ("        step_mode='m',                 # 多步:一次吃 T 步", 2),
     ("    )", None)],
    ["論文用 leak 係數 beta,SpikingJelly 用時間常數 tau;換算 tau = 1/(1−beta)",
     "脈衝不可微,用 Sigmoid 當替代梯度(surrogate)才能反向傳播訓練",
     "step_mode='m' = 多步模式,輸入帶時間維度 T,一次處理整段脈衝"],
    csize=14)

code_slide(
    "models/conv_lif.py", "Method:ConvLIF 編碼器(特徵→脈衝)",
    [("class ConvLIFEncoder(nn.Module):", None),
     ("    def __init__(self, in_ch=8, n=32, beta=0.5):", 0),
     ("        super().__init__()", None),
     ("        self.conv1, self.bn1, self.lif1 = _conv(in_ch, n), _bn(n), make_lif()", None),
     ("        self.conv2, self.bn2, self.lif2 = _conv(n, 2*n), _bn(2*n), make_lif()", None),
     ("        self.out_channels = 2 * n", None),
     ("", None),
     ("    def forward(self, x):", 1),
     ("        x = self.lif1(self.bn1(self.conv1(x)))", None),
     ("        x = self.lif2(self.bn2(self.conv2(x)))", None),
     ("        return x", None),
     ("", None),
     ("def direct_encode(x, T):               # [B,C,L] -> [T,B,C,L]", 2),
     ("    return x.unsqueeze(0).repeat(T, 1, 1, 1)", None)],
    ["兩段卷積,通道數 N → 2N,每段後面接 BatchNorm + LIF",
     "conv → bn → lif:卷積結果經過 LIF 神經元後,輸出變成 0/1 脈衝",
     "直接編碼:同一張特徵圖在 T 個時間步重複,當成 SNN 的輸入"],
    csize=12)

code_slide(
    "models/jaccard.py", "Method:Jaccard 注意力(取代點積)",
    [("def jaccard_attention(q, k, v):", None),
     ("    T, B, C, L = q.shape", None),
     ("    qf = q.permute(1, 3, 0, 2).reshape(B, L, T * C)", 0),
     ("    kf = k.permute(1, 3, 0, 2).reshape(B, L, T * C)", None),
     ("", None),
     ("    inter = qf @ kf.transpose(1, 2)            # 交集 = 內積", 1),
     ("    nq, nk = qf.sum(-1, keepdim=True), kf.sum(-1, keepdim=True)", None),
     ("    union = nq + nk.transpose(1, 2) - inter    # 聯集", None),
     ("    attn  = inter / (union + 1e-6)             # Jaccard [0,1]", 2),
     ("", None),
     ("    vf  = v.permute(1, 2, 3, 0).reshape(B, C, L, T)", None),
     ("    out = torch.einsum('bij,bcjt->bcit', attn, vf)", 3),
     ("    return out.permute(3, 0, 1, 2), attn", None)],
    ["把每個 token 的 (T, C) 攤平成一條脈衝向量,準備兩兩比對",
     "二元脈衝下:交集 = 內積 ⟨q,k⟩;聯集 = |q| + |k| − 交集",
     "Jaccard = 交集 / 聯集,值域 [0,1],直接取代 softmax(QKᵀ)",
     "得到的注意力矩陣再逐通道作用回 value 脈衝上"],
    csize=12.5)

code_slide(
    "models/spgesture.py", "Method:完整模型(編碼→注意力→分類)",
    [("class SpGesture(nn.Module):", None),
     ("    def __init__(self, in_ch=8, n=32, n_cls=10, T=8):", None),
     ("        super().__init__()", None),
     ("        self.T = T", None),
     ("        self.encoder = ConvLIFEncoder(in_ch, n)", None),
     ("        c = self.encoder.out_channels", None),
     ("        self.attn    = SpikingJaccardAttention(c)", None),
     ("        self.conv3, self.bn3, self.lif3 = ...   # 特徵頭", None),
     ("        self.readout = layer.Linear(c, n_cls, step_mode='m')", None),
     ("", None),
     ("    def forward(self, x, return_feat=False):", None),
     ("        functional.reset_net(self)         # 清空膜電位", 0),
     ("        s = self.attn(self.encoder(direct_encode(x, self.T)))", 1),
     ("        feat = self.pool(self.lif3(self.bn3(self.conv3(s)))).squeeze(-1)", None),
     ("        vmem = self.readout(feat).mean(0)  # 對 T 取平均", 2),
     ("        if return_feat:", None),
     ("            return vmem, vmem.detach(), feat.mean(0).detach()", None),
     ("        return vmem", None)],
    ["SNN 有狀態,每次 forward 都要先 reset 掉上一筆的膜電位",
     "資料流:直接編碼 → ConvLIF 編碼器 → Jaccard 注意力 → 特徵頭",
     "讀出層每步給 logits,對 T 取平均 = logits = 存進 SFDA 記憶的「膜電位」"],
    csize=11.5)

code_slide(
    "sfda/memory.py", "Method:膜電位記憶庫 + kNN 偽標籤",
    [("def update(self, idx, vmem):", None),
     ("    noise = self.delta * torch.randn_like(vmem)", 0),
     ("    self.bank[idx] = (vmem + noise).cpu()", None),
     ("    self.filled[idx] = True", None),
     ("", None),
     ("def pseudo_labels(self, vmem):", None),
     ("    bank   = self.bank[self.filled]", None),
     ("    labels = bank.argmax(1)                    # 每槽的類別", 1),
     ("    sim = normalize(vmem) @ normalize(bank).T  # cosine", 2),
     ("    knn = labels[sim.topk(self.k, 1).indices]  # k 個鄰居", None),
     ("    out = []", None),
     ("    for votes in knn:", 3),
     ("        if random() < self.p:", None),
     ("            out.append(choice(votes))          # 隨機鄰居", None),
     ("        else:", None),
     ("            out.append(mode(votes))            # 多數決", None),
     ("    return torch.tensor(out)", None)],
    ["寫入記憶時加上 δ·N(0,1) 高斯擾動,避免偽標籤過擬合到模型當下的錯誤",
     "每個記憶槽的類別,就是它所存膜電位的 argmax",
     "用 cosine 相似度,在記憶庫裡找 k 個最近鄰",
     "鄰居投票:多數決;但以機率 p 改抽隨機鄰居,防止全部塌縮到同一類"],
    csize=12)

code_slide(
    "sfda/adapt.py", "Method:SFDA 損失(SNLL + KL 平衡)",
    [("def snll(logits, target, eps=0.1):         # 平滑版 NLL", None),
     ("    logp = F.log_softmax(logits, 1)", None),
     ("    n = logits.shape[1]", None),
     ("    true = torch.full_like(logp, eps / (n - 1))", 0),
     ("    true.scatter_(1, target[:, None], 1 - eps)", None),
     ("    return -(true * logp).sum(1).mean()", None),
     ("", None),
     ("def kl_balance(logits):                    # 類別平衡", None),
     ("    p = F.softmax(logits, 1).mean(0)        # 批次平均分布", 1),
     ("    n = logits.shape[1]", None),
     ("    return (p * (p.add(1e-8).log() - log(1/n))).sum()", None)],
    ["把預測拉向偽標籤,但用 label smoothing 避免模型過度自信",
     "批次平均分布 vs 均勻分布的 KL —— 逼模型每類都預測到,防止塌縮"],
    csize=13)

code_slide(
    "sfda/adapt.py", "Method:來源無關適應主迴圈",
    [("def adapt(model, loader, n, n_cls, epochs=10, alpha=0.2):", None),
     ("    opt = Adam(model.parameters(), 1e-3)", None),
     ("    mem = Memory(n, n_cls)", None),
     ("", None),
     ("    for x, *_, idx in loader:              # warm-up", 0),
     ("        _, vmem, _ = model(x, return_feat=True)", None),
     ("        mem.update(idx, vmem)", None),
     ("", None),
     ("    for ep in range(epochs):", None),
     ("        for x, _, _, idx in loader:", None),
     ("            logits, vmem, _ = model(x, return_feat=True)", None),
     ("            pseudo = mem.pseudo_labels(vmem)        # 無真標籤", 1),
     ("            loss = (1-alpha)*snll(logits, pseudo) \\", None),
     ("                 +    alpha *kl_balance(logits)", None),
     ("            opt.zero_grad(); loss.backward(); opt.step()", None),
     ("            mem.update(idx, vmem)                   # 刷新記憶", 2),
     ("    return model", None)],
    ["先 warm-up 跑一輪,把記憶庫填滿初始的膜電位",
     "每個 batch 用 kNN 算偽標籤當監督訊號 —— 全程沒碰到真標籤 y",
     "參數更新後立刻把新的膜電位寫回記憶庫,下一輪用更準的鄰居"],
    csize=11.5)

code_slide(
    "train.py", "Method:來源域訓練(有標籤)",
    [("model = SpGesture(n_cls=10, T=8)", None),
     ("opt   = Adam(model.parameters(), 1e-3)", None),
     ("", None),
     ("for ep in range(epochs):", None),
     ("    for x, y, _ in train_loader:", None),
     ("        loss = F.cross_entropy(model(x), y)   # 標準監督", 0),
     ("        opt.zero_grad(); loss.backward(); opt.step()", None),
     ("", None),
     ("    acc = evaluate(model, val_loader)", None),
     ("    if acc >= best:", 1),
     ("        best = acc", None),
     ("        torch.save(model.state_dict(), out)", None),
     ("", None),
     ("    if tr_acc - prev < 0.002:                 # 收斂判斷", 2),
     ("        stall += 1", None),
     ("        if stall >= 5: break", None)],
    ["來源姿勢 P1+P2 是有標籤的,用最普通的 cross-entropy 監督訓練",
     "只存下驗證準確率最佳的 checkpoint,供之後 adapt.py 載入",
     "train-acc 連續 5 個 epoch 幾乎沒進步就提前停(論文的收斂規則)"],
    csize=12.5)

# ========================= 4. Results =========================
s = prs.slides.add_slide(BLANK)
header(s, "4 · RESULTS", "端到端執行與結果")
text(s, Inches(0.45), Inches(1.28), Inches(12.4), Inches(0.4),
     [[("① 安裝依賴  →  ② 來源域訓練  →  ③ 無來源資料/無標籤,適應到新姿勢", 14, GREY, False)]])
cb = box(s, Inches(0.45), Inches(1.75), Inches(12.45), Inches(1.9), fill=CODEBG)
tf = cb.text_frame; tf.word_wrap = False; tf.vertical_anchor = MSO_ANCHOR.TOP
tf.margin_left = Inches(0.24); tf.margin_top = Inches(0.16)
cmds = [("$ pip install -r requirements.txt", CODEFG),
        ("", CODEFG),
        ("$ python train.py --epochs 20 --out runs/source.pt", KEYW),
        ("    -> converged at epoch 12   best val-acc = 1.0000", GREEN),
        ("", CODEFG),
        ("$ python adapt.py --ckpt runs/source.pt --epochs 10", KEYW),
        ("$ python -m tests.smoke          # 快速驗證每個元件", COMMENT)]
for i, (t, c) in enumerate(cmds):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.alignment = PP_ALIGN.LEFT
    p.space_after = Pt(0); p.space_before = Pt(0); p.line_spacing = 1.05
    r = p.add_run(); r.text = t if t else " "
    r.font.size = Pt(13); r.font.color.rgb = c; _font(r, MONO)
box(s, Inches(0.45), Inches(3.95), Inches(6.05), Inches(1.95), fill=RGBColor(0xFB,0xEC,0xEC), line=RED)
text(s, Inches(0.45), Inches(4.16), Inches(6.05), Inches(1.55),
     [[("適應前 BEFORE", 16, RED, True)], [("目標域(新姿勢)準確率", 12.5, SOFT, False)],
      [("0.6475", 40, RED, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=3)
box(s, Inches(6.85), Inches(3.95), Inches(6.05), Inches(1.95), fill=RGBColor(0xEA,0xF5,0xEC), line=GREEN)
text(s, Inches(6.85), Inches(4.16), Inches(6.05), Inches(1.55),
     [[("適應後 AFTER  (Δ +0.3525)", 16, GREEN, True)], [("目標域(新姿勢)準確率", 12.5, SOFT, False)],
      [("1.0000", 40, GREEN, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=3)
text(s, Inches(0.45), Inches(6.05), Inches(12.45), Inches(0.9),
     [[("整個適應過程沒用任何來源資料、也沒用任何目標標籤,準確率自我恢復 +35%。",
        13.5, NAVY, True)]], space=3)

# 4-2 結果討論
content_slide(
    "4 · RESULTS · 討論", "結果分析",
    [("觀察", [
        "來源域(P1+P2):約 12 個 epoch 收斂到 ~100% within-domain 準確率",
        "目標域(P3,新姿勢):源模型直接套用僅 0.6475 → 證實 domain shift 真實存在",
        "SFDA 後恢復到 1.0000(Δ +0.3525),全程未用來源資料與目標標籤"]),
     ("為什麼有效", [
        "膜電位記憶 + kNN 偽標籤把目標樣本拉向鄰居共識;KL 類別平衡防止預測塌縮",
        "高斯擾動 δ·N(0,1) 與隨機鄰居(機率 p)避免偽標籤過擬合模型當下的錯誤"]),
     ("正確性驗證", [
        "smoke 測試涵蓋:Jaccard 自相似=1、forward 形狀、tiny 過擬合、SFDA 迴圈,全數通過"])],
    body_size=14)

# ========================= 5. Conclusion =========================
content_slide(
    "5 · CONCLUSION", "結論",
    [("總結", [
        "完整重現 SpGesture 三大元件:ConvLIF 脈衝編碼器、Jaccard 脈衝注意力、膜電位記憶 SFDA",
        "以合成 sEMG 端到端驗證:訓練 → 來源無關適應全流程可跑、可重現"]),
     ("成果", [
        "目標域在無來源資料、無標籤下,準確率自我恢復 0.6475 → 1.0000(+35%)"]),
     ("限制", [
        "使用合成資料(非論文私有資料),數字不可與論文 89% 直接比較;合成漂移較理想化",
        "超參數採論文預設值,未重新調校"]),
     ("未來工作", [
        "接真實資料集(如 Ninapro)、跨使用者域適應、實機量測神經型態硬體功耗"]),
     ("與課程關聯", [
        "涵蓋脈衝神經網路(SNN)建模、替代梯度訓練、注意力機制與來源無關域適應,並落實到生醫訊號的低功耗邊緣應用"])],
    body_size=12.5)

# ========================= References =========================
s = prs.slides.add_slide(BLANK)
header(s, "REFERENCES · 參考文獻", "參考文獻")
refs = [
    "[1] W. Guo et al. \"SpGesture: Source-Free Domain-adaptive sEMG-based Gesture Recognition with Jaccard Attentive SNN.\" NeurIPS 2024. arXiv:2405.14398",
    "[2] W. Fang et al. \"SpikingJelly: An open-source machine learning infrastructure for spiking neural networks.\" Science Advances, 2023.",
    "[3] J. Liang, D. Hu, J. Feng. \"Do We Really Need to Access the Source Data? Source Hypothesis Transfer for UDA (SHOT).\" ICML 2020.",
    "[4] Z. Zhou et al. \"Spikformer: When Spiking Neural Network Meets Transformer.\" ICLR 2023.",
    "[5] E. Neftci, H. Mostafa, F. Zenke. \"Surrogate Gradient Learning in Spiking Neural Networks.\" IEEE Signal Processing Magazine, 2019.",
    "[6] M. Atzori et al. \"Ninapro: a resource for sEMG-based hand movement recognition.\" Scientific Data, 2014.",
]
text(s, Inches(0.6), Inches(1.4), Inches(12.2), Inches(5.0),
     [[(r, 13, GREY, False)] for r in refs], space=11)
box(s, Inches(0.6), Inches(6.45), Inches(12.2), Inches(0.55),
    fill=RGBColor(0xFB,0xF3,0xDF), line=AMBER)
text(s, Inches(0.8), Inches(6.52), Inches(11.8), Inches(0.42),
     [[("⚠ 上述參考文獻由 AI 整理,書目細節(年份、出處)請於正式報告前自行核對。",
        12, AMBER, True)]], anchor=MSO_ANCHOR.MIDDLE)

out = r"c:\Users\a4908\spgesture\SpGesture_實作報告.pptx"
prs.save(out)
print("OK ->", out.encode("ascii", "replace").decode(), "| slides:", len(prs.slides._sldIdLst))
