#!/usr/bin/env python3
"""Chuyển giáo trình LaTeX (main.tex + hinhhocfractal.sty + references.bib) thành dữ liệu sách sống (book.json).
Giữ nguyên đánh số LaTeX: chương/mục/tiểu mục, định nghĩa–định lý (theo tiểu mục), phương trình (theo chương),
nhãn \\label / \\ref / \\eqref, trích dẫn \\cite theo kiểu unsrt."""
import re, json, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'src'
tex = open(f'{SRC}/main.tex', encoding='utf-8').read()
sty = open(f'{SRC}/hinhhocfractal.sty', encoding='utf-8').read()
bib = open(f'{SRC}/references.bib', encoding='utf-8').read()

# ---------------------------------------------------------------- tiện ích
def strip_comments(s):
    out = []
    for line in s.split('\n'):
        i = 0; cut = None
        while i < len(line):
            if line[i] == '\\': i += 2; continue
            if line[i] == '%': cut = i; break
            i += 1
        out.append(line if cut is None else line[:cut])
    return '\n'.join(out)

def match_brace(s, i):
    """s[i]=='{' -> chỉ số của '}' tương ứng."""
    d = 0; j = i
    while j < len(s):
        c = s[j]
        if c == '\\': j += 2; continue
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return j
        j += 1
    return len(s) - 1

def read_group(s, i):
    """bỏ khoảng trắng, đọc {..} -> (nội dung, chỉ số sau)."""
    while i < len(s) and s[i] in ' \t\n': i += 1
    if i < len(s) and s[i] == '{':
        j = match_brace(s, i); return s[i+1:j], j + 1
    if i < len(s) and s[i] == '\\':
        m = re.match(r'\\[A-Za-z]+|\\.', s[i:]); return m.group(0), i + len(m.group(0))
    return (s[i] if i < len(s) else ''), i + 1

def read_opt(s, i):
    j = i
    while j < len(s) and s[j] in ' \t': j += 1
    if j < len(s) and s[j] == '[':
        d = 0; k = j
        while k < len(s):
            if s[k] == '[': d += 1
            elif s[k] == ']':
                d -= 1
                if d == 0: return s[j+1:k], k + 1
            elif s[k] == '{': k = match_brace(s, k)
            k += 1
    return None, i

# ---------------------------------------------------------------- macro KaTeX từ .sty
def katex_macros(sty):
    st = strip_comments(sty); M = {}
    skip = {'dn','hdn','vd','hvd','cvd','hcvd','nx','hnx','cy','hcy','hq','hhq','dl','hdl','md','hmd','bd','hbd','kd','hkd',
            'cm','hcm','ed','n','sm','me','cen','nhd','hol','FractalMatha','FractalMathc','FractalMathH','FractalMathk',
            'FractalMathl','FractalMathr','FractalMathS','FractalMathv','a','c','k','l','r','v'}
    for m in re.finditer(r'\\def\\([A-Za-z]+)((?:#\d)*)\s*\{', st):
        name, params = m.group(1), m.group(2)
        j = match_brace(st, m.end() - 1); body = st[m.end():j].strip()
        if name in skip or '\\begin' in body or '\\end' in body: continue
        M['\\' + name] = body
    for m in re.finditer(r'\\newcommand\{\\([A-Za-z]+)\}(?:\[(\d)\])?\s*\{', st):
        name = m.group(1); j = match_brace(st, m.end() - 1); body = st[m.end():j].strip()
        if '\\begin' in body or '\\end' in body or name in skip: continue
        body = body.replace('\\ensuremath', '')
        M['\\' + name] = body
    for m in re.finditer(r'\\DeclareMathOperator\{\\([A-Za-z]+)\}\{([^}]*)\}', st):
        M['\\' + m.group(1)] = '\\operatorname{%s}' % m.group(2)
    M['\\mbox'] = '\\text{#1}'
    M.update({'\\a': '\\alpha', '\\c': '\\dots', '\\H': '\\mathcal{H}', '\\k': '\\emptyset', '\\l': '\\longrightarrow',
              '\\r': '\\right', '\\S': '\\mathbb{S}', '\\v': '\\infty', '\\su': '\\operatorname{supp}',
              '\\to': '\\rightarrow', '\\dg': '\\operatorname{deg}', '\\deg': '\\operatorname{deg}'})
    for k in ['\\ps', '\\f', '\\fr', '\\df']: pass
    return M
MACROS = katex_macros(sty)

# ---------------------------------------------------------------- tài liệu tham khảo
def parse_bib(b):
    E = {}
    for m in re.finditer(r'@(\w+)\{([^,]+),(.*?)\n\}', b, re.S):
        typ, key, body = m.group(1).lower(), m.group(2).strip(), m.group(3)
        f = {}
        for fm in re.finditer(r'(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}', body):
            f[fm.group(1).lower()] = re.sub(r'\{([^{}]*)\}', r'\1', fm.group(2)).replace('\\&', '&').replace('--', '–')
        E[key] = (typ, f)
    return E
BIB = parse_bib(bib)
def bib_text(key):
    typ, f = BIB[key]
    au = f.get('author', '').replace(' and ', ', ')
    t = f.get('title', '')
    if typ == 'book':
        return f"{au}, *{t}*, {f.get('publisher','')}, {f.get('year','')}."
    s = f"{au}, {t}, *{f.get('journal','')}*"
    if f.get('volume'): s += f" **{f['volume']}**"
    if f.get('year'): s += f" ({f['year']})"
    if f.get('pages'): s += f", {f['pages']}"
    return s + '.'

# ---------------------------------------------------------------- tiền xử lý
body = tex[tex.index('\\begin{document}') + len('\\begin{document}'): tex.index('\\end{document}')]
body = strip_comments(body)
# sửa riêng: khối Dirac viết bằng cách bật/tắt $ bên trong array (LaTeX chấp nhận, KaTeX thì không)
body = re.sub(r'\\left\\\{\s*\\begin\{array\}\{l\}\s*1\s*\$\s*nếu\s*\$\\\\\s*0\$\s*nếu\s*\$\\\\\s*\\end\{array\}\s*\\right\.\s*\\begin\{array\}\{\*\{20\}\{c\}\}\s*\{a \\in A\}\s*\\\\\s*\{a \\notin A\.\}\s*\\\\\s*\\end\{array\}',
              lambda m: r'\begin{cases} 1 & \text{nếu } a \in A,\\ 0 & \text{nếu } a \notin A. \end{cases}', body)
SHORT = {'dn': 'dinhnghia', 'vd': 'vidu', 'cvd': 'cacvidu', 'nx': 'nhanxet', 'cy': 'chuy', 'hq': 'hequa', 'dl': 'theorem',
         'md': 'proposition', 'bd': 'lemma', 'kd': 'Khangdinh'}
for k, env in SHORT.items():
    body = re.sub(r'\\h%s(?![A-Za-z])' % k, r'\\end{%s}' % env, body)
    body = re.sub(r'\\%s(?![A-Za-z])' % k, r'\\begin{%s}' % env, body)
body = re.sub(r'\\hcm(?![A-Za-z])', r'\\end{proof}', body)
body = re.sub(r'\\cm(?![A-Za-z])', r'\\begin{proof}', body)

THM = {'dinhnghia': ('def', 'Định nghĩa'), 'vidu': ('ex', 'Ví dụ'), 'cacvidu': ('ex', 'Các ví dụ'), 'nhanxet': ('rem', 'Nhận xét'),
       'chuy': ('rem', 'Chú ý'), 'hequa': ('thm', 'Hệ quả'), 'theorem': ('thm', 'Định lí'), 'proposition': ('thm', 'Mệnh đề'),
       'lemma': ('thm', 'Bổ đề'), 'Khangdinh': ('thm', 'Khẳng định'),
       'thm': ('thm', 'Định lý'), 'cor': ('thm', 'Hệ quả'), 'lem': ('thm', 'Bổ đề'), 'prop': ('thm', 'Mệnh đề'),
       'defn': ('def', 'Định nghĩa'), 'rem': ('rem', 'Nhận xét'), 'exam': ('ex', 'Ví dụ'), 'note': ('rem', 'Chú ý')}
MATHENV = ['equation', 'equation*', 'align', 'align*', 'gather', 'gather*', 'multline', 'multline*', 'eqnarray', 'eqnarray*']

# ---------------------------------------------------------------- trạng thái đánh số
C = {'ch': 0, 'sec': 0, 'sub': 0, 'thm': 0, 'eq': 0, 'tab': 0}
LABEL = {}; LAST = ['']
CITED = []

def roman(n):
    return ['', 'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii'][n] if n < 13 else str(n)

# ---------------------------------------------------------------- toán
def top_split_rows(s):
    rows = []; d = 0; i = 0; start = 0; envd = 0
    while i < len(s):
        if s.startswith('\\begin{', i): envd += 1; i += 7; continue
        if s.startswith('\\end{', i): envd -= 1; i += 5; continue
        c = s[i]
        if c == '\\' and i + 1 < len(s) and s[i+1] == '\\' and d == 0 and envd == 0:
            rows.append(s[start:i]); i += 2; start = i; continue
        if c == '\\': i += 2; continue
        if c == '{': d += 1
        elif c == '}': d -= 1
        i += 1
    rows.append(s[start:]); return rows

def fix_math(m):
    m = re.sub(r'\\(eq)?ref\{([^}]*)\}', lambda x: '\\text{%s}' % (('(\x01R:%s\x01)' if x.group(1) else '\x01R:%s\x01') % x.group(2)), m)
    m = m.replace('\\vskip', '').replace('\\noindent', '')
    m = re.sub(r'\\hspace\s*\*?\s*\{', r'\\hspace{', m)
    m = re.sub(r'\\label\{[^}]*\}', '', m)
    m = re.sub(r'\\hfill\b', '', m)
    m = re.sub(r'\*\{(\d+)\}\{(\w)\}', lambda x: x.group(2) * min(int(x.group(1)), 12), m)
    m = re.sub(r'\n\s*\n', '\n', m)
    m = m.rstrip()
    while m.endswith('\\') and not m.endswith('\\\\'):
        m = m[:-1].rstrip()
    return m

def take_labels(m):
    return re.findall(r'\\label\{([^}]*)\}', m)

def display(env, content):
    """trả về mã TeX cho KaTeX (chế độ display), đánh số như LaTeX."""
    ch = C['ch']
    if env in ('equation', 'gather', 'align', 'multline', 'eqnarray'):
        rows = [content] if env in ('equation', 'multline') else top_split_rows(content)
        out = []
        for r in rows:
            if not r.strip() and env != 'equation': out.append(r); continue
            if re.search(r'\\(notag|nonumber)\b', r):
                for l in take_labels(r): LABEL[l] = LAST[0]
                out.append(re.sub(r'\\(notag|nonumber)\b', '', r)); continue
            C['eq'] += 1; num = f'{ch}.{C["eq"]}'; LAST[0] = num
            for l in take_labels(r): LABEL[l] = num
            out.append(fix_math(r) + ' \\tag{%s}' % num)
        if env == 'equation':
            inner = out[0]
            return inner
        if env == 'eqnarray': env = 'align'
        return '\\begin{%s}%s\\end{%s}' % (env, '\\\\'.join(fix_math(x) if '\\tag' not in x else x for x in out), env)
    if env.endswith('*'):
        for l in take_labels(content): LABEL[l] = LAST[0]
        base = env[:-1]
        if base == 'equation': return fix_math(content)
        if base == 'eqnarray': base = 'align'
        return '\\begin{%s*}%s\\end{%s*}' % (base, fix_math(content), base)
    return fix_math(content)

# ---------------------------------------------------------------- văn bản
def enum_label(opt, k):
    if opt is None: return f'{k})'
    o = re.sub(r'\\(it|bf|rm|em)\s*', '', opt).strip()
    if 'i' in o and 'a' not in o: lab = roman(k)
    elif 'a' in o: lab = 'abcdefghijklmnopqrstuvwxyz'[k-1]
    elif 'A' in o: lab = 'ABCDEFGHIJ'[k-1]
    elif 'I' in o: lab = roman(k).upper()
    else: lab = str(k)
    return re.sub(r'[iaAI1]', lab, o, count=1)

TEXTCMD_BOLD = {'textbf', 'bf', 'bfseries'}; TEXTCMD_IT = {'textit', 'it', 'em', 'emph', 'sl', 'itshape', 'textsl'}

def text_render(s):
    """LaTeX chế độ văn bản (đã thay toán bằng chỗ giữ) -> markdown nội dòng; '\n\n' = ngắt đoạn."""
    out = []; i = 0; n = len(s)
    while i < n:
        c = s[i]
        if c == '\\':
            m = re.match(r'\\([A-Za-z]+)\*?|\\(.)', s[i:], re.S)
            if not m: i += 1; continue
            name = m.group(1) or m.group(2); i += len(m.group(0))
            if m.group(2) is not None:
                ch = m.group(2)
                if ch == '\\': out.append('\n\n'); continue
                if ch in ' ,;:!>\n\t': out.append(' '); continue
                if ch in '%&_#{}$': out.append(ch); continue
                if ch == '-': continue
                out.append(''); continue
            if name in ('textbf',) or name in ('textit', 'emph', 'textsl', 'underline', 'textrm', 'text', 'mbox', 'textsf', 'texttt',
                                                'centerline', 'cen', 'rightline', 'leftline', 'hbox'):
                arg, i = read_group(s, i); inner = text_render(arg).strip()
                if name == 'textbf': out.append(f'**{inner}**' if inner else '')
                elif name in ('textit', 'emph', 'textsl'): out.append(f'*{inner}*' if inner else '')
                elif name in ('centerline', 'cen', 'rightline', 'leftline'): out.append('\n\n' + inner + '\n\n')
                else: out.append(inner)
                continue
            if name in ('bf', 'it', 'em', 'sl', 'rm', 'sf', 'tt', 'bfseries', 'itshape', 'normalfont', 'small', 'large', 'Large',
                        'footnotesize', 'scriptsize', 'normalsize', 'centering', 'selectfont'):
                out.append({'bf': '\x02B', 'bfseries': '\x02B', 'it': '\x02I', 'em': '\x02I', 'sl': '\x02I', 'itshape': '\x02I'}.get(name, '')); continue
            if name in ('vskip', 'vspace', 'hskip', 'hspace', 'kern'):
                if s[i:i+1] in '{*' or s[i:].lstrip().startswith('{'):
                    if s[i:i+1] == '*': i += 1
                    _, i = read_group(s, i)
                else:
                    mm = re.match(r'\s*-?[\d.]+\s*(cm|mm|pt|em|ex|in|bp)', s[i:]); i += len(mm.group(0)) if mm else 0
                out.append(' ' if name in ('hskip', 'hspace', 'kern') else ''); continue
            if name in ('noindent', 'n', 'indent', 'medskip', 'smallskip', 'bigskip', 'me', 'sm', 'hfill', 'newpage', 'pagebreak',
                        'clearpage', 'centering', 'linebreak', 'nolinebreak', 'protect', 'relax', 'null', 'quad', 'qquad', 'enspace', 'thinspace'):
                out.append(' '); continue
            if name in ('par',): out.append('\n\n'); continue
            if name in ('pretolerance', 'tolerance', 'arraystretch'):
                mm = re.match(r'\s*=?\s*\d+', s[i:]); i += len(mm.group(0)) if mm else 0; continue
            if name in ('phantom', 'hphantom', 'vphantom'):
                _, i = read_group(s, i); out.append(' '); continue
            if name == 'renewcommand':
                _, i = read_group(s, i); _, i = read_group(s, i); continue
            if name == 'label':
                arg, i = read_group(s, i); LABEL[arg] = LAST[0]; continue
            if name in ('ref', 'eqref', 'pageref'):
                arg, i = read_group(s, i); out.append(('(\x01R:%s\x01)' if name == 'eqref' else '\x01R:%s\x01') % arg); continue
            if name in ('cite', 'citep', 'citet'):
                _, i = read_opt(s, i); arg, i = read_group(s, i)
                ks = [k.strip() for k in arg.split(',') if k.strip()]
                for k in ks:
                    if k not in CITED: CITED.append(k)
                out.append('[' + '; '.join('@' + k for k in ks) + ']'); continue
            if name == 'item':
                opt, i = read_opt(s, i); out.append('\x03ITEM' + ('\x04' + text_render(opt).strip() + '\x04' if opt is not None else '') + '\x03'); continue
            if name in ('begin', 'end'):
                env, i = read_group(s, i)
                if name == 'begin':
                    if env in ('enumerate', 'itemize'):
                        opt, i = read_opt(s, i); out.append('\x03%s%s\x03' % ('ENUM' if env == 'enumerate' else 'ITEMIZE', '\x04' + opt + '\x04' if opt else ''))
                    elif env == 'tabular':
                        _, i = read_group(s, i); j = s.find('\\end{tabular}', i); out.append(table_md(s[i:j])); i = j + len('\\end{tabular}')
                    elif env in ('table', 'figure'):
                        _, i = read_opt(s, i)
                    elif env == 'center': out.append('\n\n')
                else:
                    if env in ('enumerate', 'itemize'): out.append('\x03END\x03')
                    elif env == 'center': out.append('\n\n')
                continue
            if name == 'caption':
                arg, i = read_group(s, i); C['tab'] += 1; LAST[0] = f'{C["ch"]}.{C["tab"]}'
                out.append(f'\n\n**Bảng {C["ch"]}.{C["tab"]}.** ' + text_render(arg).strip() + '\n\n'); continue
            if name in ('ldots', 'dots', 'cdots'): out.append('…'); continue
            if name == 'today': continue
            # lệnh lạ: giữ nội dung đối số đầu (nếu có ngoặc)
            if s[i:i+1] == '{':
                arg, i = read_group(s, i); out.append(text_render(arg))
            continue
        if c == '{':
            j = match_brace(s, i); inner = text_render(s[i+1:j]); i = j + 1
            if '\x02B' in inner:
                inner = inner.replace('\x02B', '').strip(); out.append(f'**{inner}**' if inner else '')
            elif '\x02I' in inner:
                inner = inner.replace('\x02I', '').strip(); out.append(f'*{inner}*' if inner else '')
            else: out.append(inner)
            continue
        if c == '}': i += 1; continue
        if c == '~': out.append('\u00a0'); i += 1; continue
        if s.startswith('``', i): out.append('“'); i += 2; continue
        if s.startswith("''", i): out.append('”'); i += 2; continue
        if s.startswith('---', i): out.append('—'); i += 3; continue
        if s.startswith('--', i): out.append('–'); i += 2; continue
        out.append('\u2217' if c == '*' else c); i += 1
    r = ''.join(out)
    return r.replace('\x02B', '').replace('\x02I', '')

def table_md(t):
    t = re.sub(r'\\hline', '', t)
    rows = [r.strip() for r in top_split_rows(t) if r.strip()]
    cells = [[text_render(c).strip() for c in r.split('&')] for r in rows]
    if not cells: return ''
    md = '| ' + ' | '.join(cells[0]) + ' |\n|' + '---|' * len(cells[0]) + '\n'
    for r in cells[1:]: md += '| ' + ' | '.join(r) + ' |\n'
    return '\n\n\x05TABLE' + md + '\x05\n\n'

def lists_to_md(r):
    """xử lý các dấu \x03ENUM/ITEM/END\x03 thành đoạn có nhãn."""
    stack = []
    def rep(m):
        tok = m.group(1)
        if tok.startswith('ENUM') or tok.startswith('ITEMIZE'):
            opt = re.search('\x04(.*)\x04', tok); stack.append(['e' if tok.startswith('ENUM') else 'i', opt.group(1) if opt else None, 0]); return '\n\n'
        if tok == 'END':
            if stack: stack.pop()
            return '\n\n'
        if tok.startswith('ITEM'):
            lab = re.search('\x04(.*)\x04', tok)
            if not stack: stack.append(['i', None, 0])
            top = stack[-1]; top[2] += 1
            if lab: L = lab.group(1)
            elif top[0] == 'e': L = enum_label(top[1], top[2])
            else: L = '•'
            ind = '\u2003' * (len(stack) - 1)
            if L in ('-', '•', '$\\bullet$'): return '\n\n\x06LI' + ind + '• '
            return '\n\n\x06LI' + ind + f'**{L}** '
        return ''
    return re.sub('\x03([^\x03]*)\x03', rep, r)

def tex2md(s):
    """một khối LaTeX -> markdown (các đoạn, công thức riêng dòng là khối $$)."""
    parts = []; buf = []; i = 0; n = len(s); MATH = []
    def ph(x): MATH.append(x); return '\x00%d\x00' % (len(MATH) - 1)
    while i < n:
        if s.startswith('\\$', i): buf.append('\\$'); i += 2; continue
        if s.startswith('$$', i):
            j = s.find('$$', i + 2); content = s[i+2:j]; i = j + 2
            for l in take_labels(content): LABEL[l] = LAST[0]
            buf.append('\x00D%d\x00' % len(MATH)); MATH.append(fix_math(content)); continue
        if s.startswith('\\[', i):
            j = s.find('\\]', i + 2); content = s[i+2:j]; i = j + 2
            buf.append('\x00D%d\x00' % len(MATH)); MATH.append(fix_math(content)); continue
        if s[i] == '$':
            j = i + 1
            while j < n and not (s[j] == '$' and s[j-1] != '\\'): j += 1
            content = s[i+1:j]; i = j + 1
            for l in take_labels(content): LABEL[l] = LAST[0]
            buf.append('\x00%d\x00' % len(MATH)); MATH.append(fix_math(content).replace('\n', ' ')); continue
        if s.startswith('\\(', i):
            j = s.find('\\)', i); content = s[i+2:j]; i = j + 2
            buf.append('\x00%d\x00' % len(MATH)); MATH.append(fix_math(content).replace('\n', ' ')); continue
        m = re.match(r'\\begin\{(%s)\}' % '|'.join(re.escape(e) for e in MATHENV), s[i:])
        if m:
            env = m.group(1); end = '\\end{%s}' % env; j = s.find(end, i + len(m.group(0)))
            content = s[i+len(m.group(0)):j]; i = j + len(end)
            buf.append('\x00D%d\x00' % len(MATH)); MATH.append(display(env, content)); continue
        buf.append(s[i]); i += 1
    txt = ''.join(buf)
    # giữ chỗ toán hiển thị như khối riêng
    txt = re.sub(r'\x00D(\d+)\x00', lambda m: '\n\n\x07D%s\x07\n\n' % m.group(1), txt)
    r = text_render(txt)
    r = lists_to_md(r)
    # chuẩn hoá đoạn
    paras = re.split(r'\n\s*\n', r)
    out = []
    for p in paras:
        p = p.strip()
        if not p: continue
        if p.startswith('\x07D'):
            k = int(re.match(r'\x07D(\d+)\x07', p).group(1)); out.append('$$\n' + MATH[k].strip() + '\n$$');
            rest = re.sub(r'^\x07D\d+\x07', '', p).strip()
            if rest: out.append(rest)
            continue
        if p.startswith('\x05TABLE'):
            out.append(p.replace('\x05TABLE', '').replace('\x05', '').strip()); continue
        li = p.startswith('\x06LI'); p = p.replace('\x06LI', '')
        p = re.sub(r'[ \t]*\n[ \t]*', ' ', p); p = re.sub(r'[ \t]{2,}', ' ', p).strip()
        if not p or p in ('.', ','):
            if out and p: out[-1] += p
            continue
        # đoạn bắt đầu bằng dấu câu dính vào công thức trước -> nối
        if out and out[-1].startswith('$$') and re.match(r'^[.,;:]', p) and len(p) < 3:
            continue
        out.append(p)
    md = '\n\n'.join(out)
    # trả toán nội dòng
    def rest(m):
        return '$' + MATH[int(m.group(1))].strip() + '$'
    md = re.sub(r'\x00(\d+)\x00', rest, md)
    md = re.sub(r'\$\$(?=[^\n])', '$ $', md)  # hai công thức nội dòng sát nhau
    md = md.replace('$ $\n', '$$\n')
    return md

# ---------------------------------------------------------------- cấu trúc sách
PARTS = []; SESS = []; FIGS = []
preface = ''; prefaceSign = ''
cur = {'sess': None, 'box': None, 'buf': [], 'depth': 0}
uidc = [0]
def nid(p='t'):
    uidc[0] += 1; return f'{p}{uidc[0]}'

def new_session(title, num, kicker, group=''):
    s = {'id': nid('s'), 'part': PARTS[-1]['id'], 'kind': 'lesson', 'num': num, 'kicker': kicker, 'group': group,
         'title': title, 'subtitle': '', 'date': '', 'updated': '', 'models': [], 'status': 'ok', 'lean': 'none',
         'rc': '', 'tags': [], 'github': '', 'goal': '', 'steps': []}
    SESS.append(s); cur['sess'] = s; return s

def flush():
    raw = ''.join(cur['buf']); cur['buf'] = []
    if not raw.strip():
        return
    md = tex2md(raw)
    if not md.strip(): return
    if cur['box'] is not None:
        cur['box']['text'] = (cur['box']['text'] + '\n\n' + md).strip()
    else:
        s = cur['sess']
        if s is None: return
        if s['steps'] and s['steps'][-1]['type'] == 'text':
            s['steps'][-1]['text'] += '\n\n' + md
        else:
            s['steps'].append({'id': nid(), 'type': 'text', 'text': md})

def open_box(kind, label, num, title):
    flush()
    b = {'id': nid(), 'type': 'thm', 'kind': kind, 'label': label, 'num': num, 'title': title, 'text': ''}
    cur['sess']['steps'].append(b); cur['box'] = b; return b

def close_box():
    flush(); b = cur['box']; cur['box'] = None
    if b is not None and b['kind'] == 'proof': b['qed'] = True
    return b

# mẫu cấu trúc
EX_RE = r'(?:\\noindent\s*)?(?:\{\\bf\s*Bài\s+(\d+\.\d+)\.?\s*\}|\\textbf\{\s*Bài\s+(\d+\.\d+)\.?\s*\})'
STRUCT = re.compile(r'\\(chapter|section|subsection)(\*?)\s*\{|\\begin\{(%s|proof|fractalbox)\}|\\end\{(%s|proof|fractalbox)\}|\\FractalMissingFigure\{|%s|\\bibliographystyle\{[^}]*\}|\\bibliography\{[^}]*\}|\\nocite\{[^}]*\}|\\tableofcontents|\\FractalCover|\\addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}|\\pagestyle\{[^}]*\}|\\pagenumbering\{[^}]*\}|\\hypersetup\{[^}]*\}'
                    % ('|'.join(THM), '|'.join(THM), EX_RE))

mode = ['front']; pend_sec = [None]  # mục có phần dẫn trống -> gắn tên mục cho tiểu mục đầu
stack = []  # ngăn xếp môi trường định lý (để xử lý lồng nhau)
pos = 0
pending_section = None

def start_section_text():
    pass

for m in STRUCT.finditer(body):
    seg = body[pos:m.start()]
    pos = m.end()
    tok = m.group(0)
    if mode[0] == 'preface':
        cur['buf'].append(seg)
    else:
        cur['buf'].append(seg)
    if m.group(1):  # chapter / section / subsection
        kind, star = m.group(1), m.group(2)
        title_raw, j = read_group(body, m.end() - 1); pos = j
        title = tex2md(title_raw).strip()
        if cur['box'] is not None: close_box()
        if mode[0] == 'preface':
            raw = ''.join(cur['buf']); cur['buf'] = []
            sig = re.search(r'\\rightline\{(.*?)\}', raw, re.S)
            if sig:
                prefaceSign = text_render(sig.group(1)).replace('**', '').strip(); raw = raw[:sig.start()]
            preface = tex2md(raw); mode[0] = 'body'
        else:
            # nếu phiên vừa mở (mục) không có nội dung -> bỏ, gắn tên cho tiểu mục kế
            flush()
        if kind == 'chapter':
            if star:
                mode[0] = 'preface'; cur['buf'] = []; continue
            C['ch'] += 1; C['sec'] = 0; C['sub'] = 0; C['thm'] = 0; C['eq'] = 0; C['tab'] = 0; LAST[0] = str(C['ch'])
            PARTS.append({'id': f'c{C["ch"]}', 'title': title, 'intro': ''})
            new_session('Mục tiêu và dẫn nhập', '', f'Chương {C["ch"]} · Mở đầu')
            mode[0] = 'body'
        elif kind == 'section':
            if SESS and not SESS[-1]['steps'] and SESS[-1]['kicker'].endswith('Mở đầu'): SESS.pop()
            C['sec'] += 1; C['sub'] = 0; C['thm'] = 0; num = f'{C["ch"]}.{C["sec"]}'; LAST[0] = num
            new_session(title, num, f'Mục {num}')
        elif kind == 'subsection':
            C['sub'] += 1; C['thm'] = 0; num = f'{C["ch"]}.{C["sec"]}.{C["sub"]}'; LAST[0] = num
            grp = ''
            if SESS and not SESS[-1]['steps'] and SESS[-1]['num'].count('.') == 1:
                prev = SESS.pop(); grp = f'{prev["num"]} {prev["title"]}'
            new_session(title, num, f'Mục {num}', grp)
        continue
    if m.group(3):  # begin thm/proof/fractalbox
        env = m.group(3)
        if env == 'fractalbox':
            arg, j = read_group(body, m.end()); pos = j
            if cur['box'] is not None: close_box()
            open_box('goal', text_render(arg).strip(), '', ''); stack.append(env); continue
        opt, j = read_opt(body, m.end()); pos = j
        if env == 'proof':
            label, kind, num = 'Chứng minh', 'proof', ''
        else:
            kind, label = THM[env]; C['thm'] += 1
            num = f'{C["ch"]}.{C["sec"]}.{C["sub"]}.{C["thm"]}'; LAST[0] = num
        title = text_render(opt).strip() if opt else ''
        if cur['box'] is not None and cur['box']['kind'] != 'exr':
            # lồng nhau: viết thành nhãn đậm trong khung hiện tại
            cur['buf'].append(f'\n\n\\textbf{{{label}{" " + num if num else ""}{" (" + title + ")" if title else ""}.}} ')
            stack.append(('inline', env)); continue
        if cur['box'] is not None: close_box()
        open_box(kind, label, num, title); stack.append(env); continue
    if m.group(4):  # end
        env = m.group(4)
        if stack and isinstance(stack[-1], tuple):
            stack.pop()
            if env == 'proof': cur['buf'].append(' $\\square$\n\n')
            continue
        if stack: stack.pop()
        if cur['box'] is not None: close_box()
        continue
    if tok.startswith('\\FractalMissingFigure'):
        arg, j = read_group(body, m.end() - 1); pos = j
        # bỏ \begin{center} ở cuối bộ đệm
        if cur['buf']:
            cur['buf'][-1] = re.sub(r'\\begin\{center\}\s*$', '', cur['buf'][-1])
        rest = body[pos:]
        mm = re.match(r'\s*\\end\{center\}', rest)
        if mm: pos += mm.end(); rest = body[pos:]
        cap = ''
        mm = re.match(r'\s*(?:\\begin\{center\}\s*(?:\\begin\{center\}\s*)?\\FractalMissingFigure\{[^}]*\}\s*\\end\{center\}\s*)?', rest)
        extra = []
        # các hình liền nhau chung một chú thích (ví dụ Dragon1 + Dragon2)
        while True:
            mm2 = re.match(r'\s*\\begin\{center\}\s*\\FractalMissingFigure\{([^}]*)\}\s*\\end\{center\}', body[pos:])
            if not mm2: break
            extra.append(mm2.group(1)); pos += mm2.end()
        mm3 = re.match(r'\s*\\begin\{center\}\s*\\textbf\{\s*(Hình\s+[\d.]+)\s*(.*?)\}\s*\\end\{center\}', body[pos:], re.S)
        if mm3:
            cap = (mm3.group(1), tex2md(mm3.group(2)).strip()); pos += mm3.end()
        box = cur['box']
        if box is not None: close_box()
        flush()
        for f in [arg] + extra:
            st = {'id': nid('f'), 'type': 'figure', 'src': f'images/{f.rsplit(".",1)[0]}.svg', 'orig': f, 'width': 70,
                  'caption': f'**{cap[0]}.** {cap[1]}' if cap and f == ([arg] + extra)[-1] else ''}
            cur['sess']['steps'].append(st); FIGS.append(st)
        if box is not None:
            open_box(box['kind'], box['label'], box['num'], (box['title'] + ' ' if box['title'] else '') + '(tiếp)')
        continue
    if m.group(5) or m.group(6):  # bài tập
        num = m.group(5) or m.group(6)
        if cur['box'] is not None: close_box()
        open_box('exr', 'Bài', num, ''); continue
    if tok.startswith('\\nocite'):
        for k in re.search(r'\{([^}]*)\}', tok).group(1).split(','):
            k = k.strip()
            if k and k not in CITED: CITED.append(k)
        continue
    # các lệnh khác: bỏ
cur['buf'].append(body[pos:])
if cur['box'] is not None: close_box()
flush()

# gỡ ngăn xếp bài tập mở (khung bài tập kết thúc ở cấu trúc kế tiếp) — đã xử lý bằng close_box

# ---------------------------------------------------------------- thay tham chiếu
MISSING = set()
def resolve(s):
    def r(m):
        k = m.group(1)
        if k in LABEL: return LABEL[k]
        MISSING.add(k); return '??'
    return re.sub('\x01R:([^\x01]*)\x01', r, s)
def walk(o):
    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list): return [walk(v) for v in o]
    if isinstance(o, str): return resolve(o)
    return o
SESS = walk(SESS); preface = resolve(preface)
for p in PARTS: p['title'] = resolve(p['title'])

REFS = [{'key': k, 'text': bib_text(k), 'url': ''} for k in CITED if k in BIB]

json.dump({'parts': PARTS, 'sessions': SESS, 'refs': REFS, 'preface': preface, 'prefaceSign': prefaceSign,
           'macros': MACROS, 'figs': sorted(set(f['orig'] for f in FIGS)), 'missing': sorted(MISSING),
           'labels': len(LABEL)}, open(sys.argv[2] if len(sys.argv) > 2 else 'conv.json', 'w'), ensure_ascii=False, indent=1)
print('parts', len(PARTS), 'sessions', len(SESS), 'steps', sum(len(s['steps']) for s in SESS), 'labels', len(LABEL),
      'missing', sorted(MISSING)[:20], 'refs', len(REFS))
