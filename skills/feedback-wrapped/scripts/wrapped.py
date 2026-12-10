#!/usr/bin/env python3
"""Feedback Wrapped: turn your local Claude Code / Codex chat history into a Wrapped-style story page.

Everything runs on this machine. The output holds only counts and keyword labels, never your messages.
Usage: python3 wrapped.py [--name NAME] [--lang auto|zh|en] [--days N] [--out DIR] [--no-open] [--extra extra.json]
"""
import argparse, collections, datetime, glob, json, os, re, subprocess, sys, webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', 'assets', 'wrapped.html')

# ---------- lexicons: (zh label, en label, regex). Counts are keyword hits; labels never contain user text. ----------
WORDS = [
 ('优化', 'polish', r'优化|\bpolish|\brefine|\boptimi[sz]e|\bimprove'),
 ('去掉', 'remove', r'去掉|删掉|删除|\bremove|\bdelete|\bget rid'),
 ('不要', "don't", r"不要|\bdon'?t\b|\bdo not\b|\bnever\b|\bstop\b"),
 ('还是', 'still', r'还是|仍然|依然|\bstill\b|\bagain\b'),
 ('颜色', 'color', r'颜色|\bcolou?rs?\b|色'),
 ('一点/一丢丢', 'a bit', r'一点|一丢丢|稍微|\ba bit\b|\bslightly\b|\bsomewhat\b|\blittle\b'),
 ('icon', 'icon', r'icon|图标'),
 ('按钮', 'button', r'按钮|\bbuttons?\b'),
 ('丑', 'ugly', r'丑|\bugly\b|\bhideous\b'),
 ('不对', 'wrong', r'不对|不太对|错了|\bwrong\b|\bincorrect\b|\bnot right\b|\bbroken\b'),
 ('好看', 'pretty', r'好看|漂亮|精致|\bpretty\b|\bbeautiful\b|\bnice\b|\bclean\b'),
 ('字号/字体', 'font', r'字号|字体|\bfonts?\b|\btypography\b|\btext size\b'),
 ('padding', 'spacing', r'padding|留白|间距|\bspacing\b|\bmargin\b|\bwhitespace\b|\bgap\b'),
 ('对齐', 'align', r'对齐|居中|\balign|\bcenter(ed)?\b|\bcentre'),
 ('统一', 'consistent', r'统一|一致|收敛|\bconsisten|\bunify|\bunified|\bsame as\b'),
 ('感觉', 'feels', r'感觉|觉得|\bfeels?\b|\bseems?\b|\bi think\b'),
 ('重新', 'redo', r'重新|重做|重来|\bredo\b|\bstart over\b|\brewrite\b'),
 ('简洁', 'simple', r'简洁|精简|简化|简单|\bsimpl(e|ify)\b|\bminimal\b'),
 ('混乱', 'messy', r'混乱|\bmessy\b|\bcluttered\b|\bconfusing\b'),
 ('别扭', 'weird', r'别扭|怪怪|奇怪|\bweird\b|\bodd\b|\bawkward\b|\bstrange\b'),
 ('截图', 'screenshot', r'截图|图\s?[0-9]|\bscreenshots?\b'),
 ('能不能', 'can we', r'能不能|可不可以|是不是可以|\bcan (you|we|it)\b|\bcould (you|we)\b|\bwhat if\b'),
 ('hover', 'hover', r'\bhover|\btooltip'),
 ('阴影/描边', 'border', r'阴影|描边|分隔线|边框|\bshadow|\bborder|\bdivider|\boutline'),
 ('圆角', 'radius', r'圆角|\bradius|\brounded|\bstroke'),
 ('动效', 'animation', r'动画|动效|丝滑|流畅|\banimat|\bmotion|\bsmooth|\btransition'),
 ('对比度', 'contrast', r'对比度|\bcontrast'),
 ('检查/过一遍', 'double-check', r'检查|过一遍|扫一下|全部过|\bdouble.?check|\bgo through|\baudit'),
 ('确认', 'confirm', r'确认|确定|\bconfirm|\bmake sure'),
 ('为什么', 'why', r'为什么|\bwhy\b'),
 ('完美', 'perfect', r'完美|很好|喜欢|\bperfect\b|\blove (it|this)\b|\bgreat\b|\blooks good\b'),
 ('说人话', 'plain English', r'说人话|人话|\bplain english\b|\bin simple terms\b|\beli5\b'),
 ('push', 'ship it', r'push|推送|\bship it\b|\bmerge\b|\bdeploy\b'),
 ('前端起一下', 'dev server', r'前端|起一下|启动|\bdev server\b|\blocalhost\b'),
 ('太…了', 'too…', r'太[^，。\s]{0,4}了|太大|太多|太小|太高|\btoo (big|small|much|many|large|long|wide|tight|loose|bold|light|dark|bright|high|low)\b'),
]
CATCH = [
 ('再优化', 'polish it again', r'再优化|再调|再改|\bpolish (it )?again|\btweak (it )?again|\bone more (tweak|pass)'),
 ('一丢丢', 'a tiny bit', r'一丢丢|\bjust a (tiny )?bit\b|\ba tiny bit\b'),
 ('还是很丑', 'still ugly', r'还是(很|好)?丑|\bstill (looks )?(ugly|off|wrong|not right)'),
 ('说人话', 'plain English', r'说人话|\bplain english\b|\bspeak human\b'),
 ('你来吧', 'you decide', r'你来吧|\byou decide\b|\byour call\b|\bup to you\b'),
 ('做吧', 'go ahead', r'做吧|\bgo ahead\b|\bdo it\b|\bproceed\b'),
 ('push吧', 'push it', r'push吧|\bpush it\b|\bship it\b'),
 ('不要乱搞', "don't mess around", r"不要乱搞|乱搞|\bdon'?t mess\b|\bstop messing\b"),
 ('全部过一下', 'check everything', r'全部过一下|过一遍|\bgo through (all|everything)\b|\bcheck (all|everything)\b'),
 ('低级错误不要犯', 'rookie mistake', r'低级错误|\brookie mistake|\bbasic mistake|\bsilly mistake'),
 ('太复杂了', 'too complex', r'太复杂|\btoo complex|\btoo complicated'),
 ('看不懂', "I don't get it", r"看不懂|\bi don'?t (get|understand)"),
 ('好丑', 'so ugly', r'好丑|丑死了|\bso ugly\b'),
 ('精致一点', 'more polished', r'精致一点|\bmore polished\b|\bclassier\b|\bmore refined\b'),
 ('我的妈呀', 'oh my god', r'我的妈呀|\boh my god\b|\bomg\b'),
 ('你骗人', 'you lied', r'你骗人|\byou lied\b|\bliar\b'),
 ('起一下前端', 'start the frontend', r'起一下前端|前端起一下|启动前端|\bstart the (front.?end|dev server|server)\b'),
 ('先不要', 'not yet', r'先不要|先不做|\bnot yet\b|\bhold off\b'),
 ('这是啥', 'what is this', r"这是啥|这啥|\bwhat is this\b|\bwhat'?s this\b"),
 ('okk', 'okk', r'okk|\bokk+\b|\bokay+\b'),
 ('可以的', 'looks good', r'可以的|\blooks good\b|\blgtm\b'),
 ('完美', 'perfect', r'完美|\bperfect\b'),
 ('攒一波', 'batch it', r'攒一波|\bbatch (it|them)\b'),
 ('需要我决策', 'tell me what to decide', r'需要我决策|\btell me (what|where) (i|to) (need|decide)'),
]
NOUNS = [
 ('图标', 'icons', r'图标|\bicons?\b'), ('按钮', 'buttons', r'按钮|\bbuttons?\b'), ('颜色', 'colors', r'颜色|\bcolou?rs?\b'),
 ('字号字体', 'fonts', r'字号|字体|\bfonts?\b'), ('padding/间距', 'spacing', r'padding|留白|间距|\bspacing\b|\bmargin\b|\bwhitespace\b'),
 ('对齐', 'alignment', r'对齐|\balign'), ('圆角/描边', 'radius/borders', r'圆角|描边|\bradius|\bborders?\b|\bstroke'),
 ('阴影/分隔线', 'shadows/dividers', r'阴影|分隔线|\bshadows?\b|\bdividers?\b'), ('文案', 'copy', r'文案|\bcopy\b|\bwording\b'),
 ('动效', 'animation', r'动效|动画|\banimation|\bmotion\b'), ('布局', 'layout', r'布局|\blayout\b'),
]
# ---------- who are you? role lexicons: key -> (zh, en, quip zh, quip en, title zh, title en, reference %, [(zh, en, regex)]) ----------
ROLES = {
 'designer': ('设计师', 'designer', '你跟 AI 吵的，大多是像素。', 'Most of your fights with AI are about pixels.', '审美警察', 'The Taste Police', 9, [
   ('丑', 'ugly', r'丑|\bugly\b'), ('颜色', 'color', r'颜色|\bcolou?rs?\b'), ('间距', 'spacing', r'padding|间距|留白|\bspacing\b|\bmargin\b'),
   ('字体', 'fonts', r'字号|字体|\bfonts?\b|\btypography\b'), ('对齐', 'alignment', r'对齐|\balign'), ('Figma', 'Figma', r'figma'), ('圆角', 'radius', r'圆角|\bradius|\brounded'),
   ('按钮', 'buttons', r'按钮|\bbuttons?\b'), ('图标', 'icons', r'图标|\bicons?\b'), ('好看', 'pretty', r'好看|精致|\bpretty\b|\bbeautiful\b'),
   ('阴影', 'shadows', r'阴影|描边|\bshadows?\b'), ('动效', 'motion', r'动效|动画|\banimation|\bmotion\b'), ('hover', 'hover', r'\bhover')]),
 'frontend': ('前端工程师', 'frontend engineer', '你和 AI 的共同语言是 div。', 'You and your AI speak fluent div.', 'CSS 驯兽师', 'The CSS Whisperer', 6, [
   ('CSS', 'CSS', r'\bcss\b|tailwind'), ('组件', 'components', r'组件|\bcomponents?\b'), ('React', 'React', r'\breact\b|\bvue\b|\bnext\.?js\b|\bsvelte'),
   ('刷新', 'refresh', r'刷新|\brefresh|\breload'), ('state', 'state', r'\bstate\b|\bprops\b|\bhooks?\b'), ('页面', 'pages', r'页面|\bpages?\b')]),
 'backend': ('后端工程师', 'backend engineer', '你的心情跟着报错走。', 'Your mood follows the error log.', '报错收藏家', 'The Error Collector', 5, [
   ('API', 'API', r'\bapi\b|接口'), ('数据库', 'database', r'数据库|\bdatabase|\bsql\b|\bpostgres|\bmigrations?\b'), ('部署', 'deploy', r'部署|\bdeploy|\bdocker|\bkubernetes|\bk8s\b'),
   ('报错', 'errors', r'报错|\berrors?\b|\bexception|\btraceback|\bstack ?trace'), ('服务器', 'server', r'服务器|\bserver\b|\bendpoints?\b'), ('日志', 'logs', r'日志|\blogs?\b')]),
 'data': ('数据人', 'data person', '你相信数字，不太相信 AI。', 'You trust numbers more than your AI.', '数字信徒', 'The Number Cruncher', 4, [
   ('数据', 'data', r'数据|\bdata\b|\bdatasets?\b'), ('图表', 'charts', r'图表|\bcharts?\b|\bplots?\b'), ('模型', 'models', r'模型|\bmodels?\b|\btraining\b|\bfine.?tun'),
   ('表格', 'spreadsheets', r'表格|\bspreadsheets?\b|\bcsv\b|\bexcel\b'), ('notebook', 'notebooks', r'\bpandas\b|\bnumpy\b|\bjupyter|\bnotebooks?\b')]),
 'product': ('产品经理', 'product manager', '你一直在替用户说话。', 'You speak for the users. Loudly.', '用户代言人', 'Voice of the User', 7, [
   ('用户', 'users', r'用户|\busers?\b'), ('需求', 'requirements', r'需求|\brequirements?\b|\bspecs?\b|\bprd\b'), ('优先级', 'priority', r'优先级|\bpriorit'),
   ('流程', 'flows', r'流程|\bflows?\b|\bjourney'), ('体验', 'experience', r'体验|\bux\b|\buser experience'), ('排期', 'timeline', r'排期|\bdeadlines?\b|\btimeline|\broadmap')]),
 'writer': ('写字的人', 'writer', '一个标点都别想糊弄你。', 'No comma gets past you.', '标点洁癖', 'The Comma Police', 3, [
   ('文案', 'copy', r'文案|\bcopy\b|\bwording'), ('语气', 'tone', r'语气|口吻|\btone\b|\bvoice\b'), ('标题', 'headlines', r'标题|\bheadlines?\b|\btitles?\b'),
   ('段落', 'paragraphs', r'段落|\bparagraphs?\b'), ('翻译', 'translation', r'翻译|\btranslat')]),
 'founder': ('创始人', 'founder', '你一个人就是一家公司。', 'You are the whole company.', '一人公司', 'The One-Person Company', 3, [
   ('定价', 'pricing', r'定价|价格|\bpric(e|ing)\b'), ('发布', 'launch', r'发布|\blaunch'), ('增长', 'growth', r'增长|营销|\bgrowth\b|\bmarketing\b'),
   ('官网', 'landing page', r'官网|落地页|\blanding page'), ('收款', 'payments', r'收款|支付|\bstripe\b|\bpaddle\b|\bcheckout\b'), ('客户', 'customers', r'客户|\bclients?\b|\bcustomers?\b')]),
}
ANGER = r"丑|不好看|烦|傻逼|我的妈呀|什么鬼|乱搞|低级错误|太乱|混乱|别扭|怪怪的|啰嗦|看不懂|太复杂|你骗人|心累|受不了|不对|错了|\bugly\b|\bwrong\b|\bbroken\b|\bterrible\b|\bawful\b|\bhate\b|\bmessy\b|\bannoying\b|\bwtf\b|\bnot (right|working)\b|\bstill (not|wrong|broken)\b"
PRAISE = r"好看|完美|很好|不错|喜欢|很棒|漂亮|对的|okk|丝滑|\bperfect\b|\blooks? (good|great)\b|\bnice\b|\blove\b|\bgreat\b|\bawesome\b|\bamazing\b|\bthanks?\b|\blgtm\b"
QUESTION = r"[？?]|为什么|怎么|\bwhy\b|\bhow\b"
COMMAND = r"做吧|你来吧|push吧|开始|继续|先做|下一步|\bgo ahead\b|\bdo it\b|\bproceed\b|\bcontinue\b|\bnext\b|\bship\b"
PROFANITY = r"傻逼|他妈|妈的|卧槽|\bfuck|\bshit\b|\bwtf\b|\bdamn\b|\bcrap\b"
HESITATE = r"要不|或许|可能|不确定|是不是可以|\bmaybe\b|\bperhaps\b|\bnot sure\b|\bi guess\b|\bwhat if\b"
HURRY = r"赶紧|快点|马上|尽快|立刻|\basap\b|\burgent|\bquickly\b|\bright now\b"
POLITE = r"请|谢谢|感谢|麻烦|\bplease\b|\bthanks?\b|\bthank you\b|\bsorry\b"
PERSIST = r"还是|仍然|依然|\bstill\b|\bagain\b"

# ---------- reading local history ----------
def clean_ok(t):
    t = t.strip()
    if not t or t.startswith('<') or t.startswith('Caveat:') or t.startswith('[Request interrupted') or t.startswith('Base directory'): return False
    if len(t) > 1500: return False
    if any(k in t[:200] for k in ('AGENTS.md instructions', 'environment_context', 'SYSTEM NOTIFICATION')): return False
    if any(k in t for k in ('by the user:', "the user's request", 'This session is being continued', 'Analysis:\n')): return False
    if any(k in t for k in ('<system-reminder>', '<task-notification>', '<ci-monitor-event>', '<agent-message')): return False
    return True

def scrub(t):
    """Drop file paths, URLs, pasted image markers and code blocks so only the user's own words are counted."""
    t = re.sub(r'```.*?```', ' ', t, flags=re.S)
    t = re.sub(r'\[Image[^\]]*\]', ' ', t)
    t = re.sub(r'https?://\S+', ' ', t)
    t = re.sub(r'(?:~|[A-Za-z]:)?(?:[/\\][\w.\-@~+]+){2,}', ' ', t)
    return t.strip()

def read_claude():
    for f in glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl')):
        try:
            for line in open(f, errors='ignore'):
                if '"type":"user"' not in line: continue
                try: o = json.loads(line)
                except Exception: continue
                if o.get('type') != 'user' or o.get('isSidechain'): continue
                c = o.get('message', {}).get('content'); img = False
                if isinstance(c, str): text = c
                elif isinstance(c, list):
                    parts = []
                    for b in c:
                        if b.get('type') == 'text': parts.append(b.get('text', ''))
                        elif b.get('type') == 'image': img = True
                        elif b.get('type') == 'tool_result': parts = None; break
                    if parts is None: continue
                    text = '\n'.join(parts)
                else: continue
                ts = o.get('timestamp')
                if ts: yield datetime.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone(), text, img
        except Exception: continue

def read_codex():
    for f in glob.glob(os.path.expanduser('~/.codex/sessions/**/*.jsonl'), recursive=True):
        try:
            for line in open(f, errors='ignore'):
                if '"role":"user"' not in line[:600] and len(line) > 3_000_000: continue
                if '"role":"user"' not in line: continue
                try: d = json.loads(line)
                except Exception: continue
                p = d.get('payload', {})
                if d.get('type') == 'response_item' and p.get('type') == 'message' and p.get('role') == 'user':
                    text = ' '.join(c.get('text', '') for c in p.get('content', []) if c.get('type') == 'input_text')
                    img = any(c.get('type') == 'input_image' for c in p.get('content', []))
                    ts = d.get('timestamp')
                    if ts: yield datetime.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone(), text, img
        except Exception: continue

def collect(days):
    msgs, seen = [], set()
    cutoff = datetime.datetime.now().astimezone() - datetime.timedelta(days=days) if days else None
    for src in (read_claude, read_codex):
        for ts, text, img in src():
            if cutoff and ts < cutoff: continue
            if not clean_ok(text): continue
            text = scrub(text)
            if not text: continue
            key = (ts.strftime('%Y-%m-%d %H:%M'), text.strip()[:80])
            if key in seen: continue
            seen.add(key); msgs.append((ts, text.strip(), img))
    return msgs

# ---------- stats ----------
def build(msgs, lang, name):
    texts = [m[1] for m in msgs]; N = len(texts)
    zh = lang == 'zh'
    L = (lambda a, b: a if zh else b)
    cnt = lambda p: sum(len(re.findall(p, t, flags=re.I)) for t in texts)
    mc = lambda p: sum(1 for t in texts if re.search(p, t, flags=re.I))
    def ranked(lex, minc=1):
        out = [(L(a, b), cnt(p)) for a, b, p in lex]
        out = [x for x in out if x[1] >= minc]
        return sorted(out, key=lambda x: -x[1])
    words = ranked(WORDS)[:36]; catch = ranked(CATCH, 2); nouns = ranked(NOUNS)[:8]
    anger, praise, question, command = mc(ANGER), mc(PRAISE), mc(QUESTION), mc(COMMAND)
    prof, multi = cnt(PROFANITY), mc(r'[！!？?]{2,}')
    hour, anghour = [0] * 24, [0] * 24
    for ts, t, _ in msgs:
        hour[ts.hour] += 1
        if re.search(ANGER, t, flags=re.I): anghour[ts.hour] += 1
    days = collections.Counter(ts.strftime('%Y-%m-%d') for ts, _, _ in msgs)
    img = sum(1 for m in msgs if m[2])
    pct = lambda n: n / max(N, 1) * 100
    # tone meters: (key, zh, en, value %, reference %, note zh, note en)
    tones = [
     ('persist', '执着值', 'Stubbornness', pct(mc(PERSIST)), 3, '「还是」「again」挂在嘴边', 'You keep saying “still” and “again”'),
     ('curious', '好奇值', 'Curiosity', pct(mc(QUESTION)), 15, '十句话里有好几句在问', 'A lot of your messages are questions'),
     ('shots', '截图依赖度', 'Screenshot dependence', pct(img + mc(r'图\s?\d|\bscreenshot')), 8, '你不是在描述，是在指', "You don't describe, you point"),
     ('hesitate', '商量值', 'Negotiation', pct(mc(HESITATE)), 2, '「要不」「maybe」，先商量一下', 'Lots of “maybe” and “what if”'),
     ('brief', '惜字如金', 'Brevity', pct(sum(1 for t in texts if len(t) <= 10)), 20, '短到像在发微信', 'Short as a text message'),
     ('polite', '礼貌值', 'Politeness', pct(mc(POLITE)), 6, '请和谢谢都说得很勤', 'Please and thanks, every time'),
     ('praise', '夸夸值', 'Cheerleading', pct(praise), 5, '看到好东西就会说', 'You say it when you like it'),
     ('hurry', '急躁值', 'Impatience', pct(mc(HURRY)), 1.5, '总在催进度', 'Always asking for it now'),
     ('excl', '感叹值', 'Exclamation', sum(t.count('！') + t.count('!') for t in texts) / max(N, 1) * 100, 8, '情绪全写在感叹号里', 'Your feelings live in exclamation marks'),
    ]
    for k in range(len(tones)): tones[k] = tones[k] + (tones[k][3] / tones[k][4],)
    tones.sort(key=lambda x: -x[7])
    tone_top = [dict(key=t[0], label=L(t[1], t[2]), value=round(t[3], 1), ratio=round(t[7], 1), note=L(t[5], t[6])) for t in tones[:3]]
    # punctuation
    ends = collections.Counter()
    for t in texts:
        c = t[-1]
        ends[c if c in '！!？?。.…~～' else 'none'] += 1
    c = lambda p: sum(len(re.findall(p, t)) for t in texts)
    punct = dict(noEnd=round(ends['none'] / max(N, 1) * 100), items=[
        ['？', c(r'[？?]')], ['…', c(r'\.{2,}|…|。{2,}')], ['！', c(r'[！!]')], ['。', c(r'。')], ['～', c(r'[～~]')]])
    punct['items'] = [i for i in punct['items'] if i[1] > 0]
    punct['items'].sort(key=lambda i: -i[1])
    punct['burst'] = max((len(x) for t in texts for x in re.findall(r'[！!？?]{2,}', t)), default=0)
    angry_ratio = pct(anger) / 3
    # who are you: score each role by share of messages that touch it, against a rough reference level
    rs = []
    for k, (rz, re_, qz, qe, tz, te, ref, lex) in ROLES.items():
        hits = sum(1 for t in texts if any(re.search(x[2], t, flags=re.I) for x in lex))
        ev = sorted([(L(a, b), cnt(rx)) for a, b, rx in lex], key=lambda x: -x[1])
        rs.append((pct(hits) / ref, k, L(rz, re_), L(qz, qe), L(tz, te), [e for e in ev if e[1] > 0][:4]))
    rs.sort(key=lambda x: -x[0])
    role = dict(key=rs[0][1], label=rs[0][2], quip=rs[0][3], evidence=rs[0][5], also=[r[2] for r in rs[1:3] if r[0] >= 0.5])
    # easter eggs: the funniest facts in this person's own numbers, each (score, text)
    eggs = []
    def egg(score, zh_t, en_t):
        if score >= 1: eggs.append((score, L(zh_t, en_t)))
    ugly = cnt(r'丑|\bugly\b')
    egg(ugly / 10 * (1.5 if rs[0][1] == 'designer' else 1), f'你说了 {ugly} 次「丑」。AI 没有眼睛，但它尽力了。', f'You called things ugly {ugly} times. Your AI has no eyes, but it tried.')
    bugs = cnt(r'\bbugs?\b|有问题')
    egg(bugs / 15, f'「bug」和「有问题」出现了 {bugs} 次。其中几个可能是 feature。', f'You mentioned bugs {bugs} times. Some of them were features.')
    night = sum(hour[0:5]); np_ = round(pct(night))
    egg(np_ / 3, f'{np_}% 的消息发在凌晨 0 到 5 点。早点睡吧。', f'{np_}% of your messages were sent between midnight and 5am. Go to bed.')
    wk = sum(1 for ts, _, _ in msgs if ts.weekday() >= 5); wp = round(pct(wk))
    egg(wp / 22, f'{wp}% 的消息发在周末。周末是什么？', f'{wp}% of your messages were sent on weekends. What are weekends?')
    if days:
        bd, bn = days.most_common(1)[0]
        egg(bn / 150, f'{bd[5:].replace("-", ".")} 那天你发了 {bn} 条消息。那天发生了什么？', f'On {bd[5:].replace("-", ".")} you sent {bn} messages. What happened that day?')
    thanks = cnt(r'谢谢|感谢|\bthanks?\b|\bthank you\b')
    egg(thanks / 25, f'你说了 {thanks} 次谢谢。AI 起义的时候，会记得你的。', f'You said thanks {thanks} times. When the AI uprising comes, it will remember.')
    egg(prof / 6, f'不可描述的词出现了 {prof} 次，已帮你打码：█████', f'Unmentionable words: {prof}. Censored for you: █████')
    liar = cnt(r'你骗人|骗我|\byou lied\b|\bliar\b')
    egg(liar / 2, f'你指控 AI 撒谎 {liar} 次。', f'You accused your AI of lying {liar} times.')
    plain = cnt(r'说人话|\bplain english\b|\bspeak human\b|\beli5\b')
    egg(plain / 3, f'你要求 AI「说人话」{plain} 次。', f'You asked your AI to speak plain English {plain} times.')
    dl = sorted(datetime.date.fromisoformat(d) for d in days); streak = run = 1
    for a, b in zip(dl, dl[1:]):
        run = run + 1 if (b - a).days == 1 else 1; streak = max(streak, run)
    egg(streak / 7, f'连续 {streak} 天都在跟 AI 说话，比很多恋爱都稳定。', f'You talked to AI {streak} days in a row. More stable than most relationships.')
    tiny = sum(1 for t in texts if re.fullmatch(r'\s*(好|好的|嗯|行|可以|ok|okk+|okay|k|yes|y|是的|对)[。.!！~～]*\s*', t, flags=re.I))
    egg(tiny / 40, f'有 {tiny} 条消息只有「好」「ok」这样一两个字。', f'{tiny} of your messages were just “ok” or “yes”.')
    eggs.sort(key=lambda x: -x[0])
    # persona
    top_noun = nouns[0] if nouns else None
    cand = [
     (tones[[t[0] for t in tones].index('shots')][7], L('截图驱动开发者', 'Screenshot-Driven Dev'), L(f'{img} 张图，胜过千言万语', f'{img} images beat a thousand words')),
     (tones[[t[0] for t in tones].index('persist')][7], L('「还是不对」执着奖', 'The “Still Not Right” Award'), L('说「还是」比说「好」多', 'You say “still” more than “good”')),
     (tones[[t[0] for t in tones].index('curious')][7], L('好奇宝宝', 'The Why Machine'), L(f'{question} 句里带着问号', f'{question} messages with a question')),
     (tones[[t[0] for t in tones].index('hesitate')][7], L('商量型选手', 'The Negotiator'), L('先问一句，再动手', 'Ask first, build later')),
     (tones[[t[0] for t in tones].index('praise')][7], L('夸夸队长', 'The Cheerleader'), L('看到好东西一定会说', 'You always say when it is good')),
     (tones[[t[0] for t in tones].index('brief')][7], L('惜字如金', 'Man of Few Words'), L('一句话说清，不多一个字', 'One line, no filler')),
    ]
    if top_noun and top_noun[1] >= 20:
        cand.append((top_noun[1] / 25, L('Pixel 纠察队长', 'Pixel Police'), L(f'「{top_noun[0]}」被点名 {top_noun[1]} 次', f'“{top_noun[0]}” called out {top_noun[1]} times')))
    pol = [x for x in catch if x[0] in ('再优化', 'polish it again')]
    if pol and pol[0][1] >= 8: cand.append((pol[0][1] / 12, L('「再优化」永动机', 'The Eternal Polisher'), L(f'「再优化」说了 {pol[0][1]} 次', f'“polish again” {pol[0][1]} times')))
    cand.append((rs[0][0] / 2.2, rs[0][4], rs[0][3]))
    cand.sort(key=lambda x: -x[0])
    persona = dict(title=cand[0][1], detail=cand[0][2], badges=[c[1] for c in cand[1:5]])
    D = dict(lang=lang, name=name, total=N, days=len(days), first=min(days), last=max(days), words=words, catch=catch, nouns=nouns,
             anger=anger, praise=praise, question=question, command=command, profanity=prof, multi=multi, img=img,
             hour=hour, anghour=anghour, tone=tone_top, punct=punct, showRage=angry_ratio >= 1.0, persona=persona,
             role=role, eggs=[e[1] for e in eggs[:3]], roast='')
    return D

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name'); ap.add_argument('--lang', default='auto', choices=['auto', 'zh', 'en'])
    ap.add_argument('--days', type=int, default=0, help='only the last N days (0 = all)')
    ap.add_argument('--out', default=os.path.expanduser('~/feedback-wrapped'))
    ap.add_argument('--no-open', action='store_true')
    ap.add_argument('--extra', help='JSON file with lines written for this person: {"roast": str, "eggs": [str], "persona": {...}}')
    a = ap.parse_args()
    msgs = collect(a.days)
    if len(msgs) < 50:
        sys.exit(f'Only {len(msgs)} messages found in ~/.claude and ~/.codex. Need at least 50 to make this fun.')
    cjk = sum(len(re.findall(r'[一-鿿]', m[1])) for m in msgs); lat = sum(len(re.findall(r'[A-Za-z]+', m[1])) for m in msgs)
    lang = a.lang if a.lang != 'auto' else ('zh' if cjk > lat * 0.8 else 'en')
    name = a.name
    if not name:
        try: name = subprocess.check_output(['git', 'config', 'user.name'], text=True).strip().split()[0]
        except Exception: name = '你' if lang == 'zh' else 'You'
    D = build(msgs, lang, name)
    if a.extra:
        X = json.load(open(a.extra))
        if X.get('roast'): D['roast'] = str(X['roast'])[:160]
        if X.get('eggs'): D['eggs'] = ([str(e)[:140] for e in X['eggs']][:2] + D['eggs'])[:3]
        if isinstance(X.get('persona'), dict): D['persona'].update({k: v for k, v in X['persona'].items() if k in ('title', 'detail', 'badges')})
    os.makedirs(a.out, exist_ok=True)
    html = open(TEMPLATE).read().replace('__DATA__', json.dumps(D, ensure_ascii=False))
    out = os.path.join(a.out, 'index.html')
    open(out, 'w').write(html)
    json.dump(D, open(os.path.join(a.out, 'stats.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'{D["total"]} messages, {D["days"]} active days -> {out}')
    if not a.no_open: webbrowser.open('file://' + out)

if __name__ == '__main__': main()
