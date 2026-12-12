#!/usr/bin/env python3
"""Convert the site's hand/Webflow CSS into Tailwind CSS v4 utility classes, without changing the rendering.

    python tools/tailwind.py [site_dir]        (build.py runs it after the CSS purge and before optimize.py)

How it works
  1. style.css + content.css are parsed. Every rule whose selector is a single class (optionally with :hover, ::before...)
     is turned into Tailwind utilities on the elements that carry that class, e.g.
         .card{padding:24px;display:flex}  ->  class="card p-[24px] flex"
     Media queries become variants (mq-max991:), pseudo-classes/elements too (hov:, bef:).
  2. Where several classes on one element set the same property, the cascade winner is computed here, so the
     utilities never fight each other.
  3. The original class names stay on the elements (Webflow interactions, GSAP and the JS hooks use them).
  4. Anything that cannot be a safe utility (descendant/compound selectors, @font-face, @keyframes, Webflow runtime
     classes, classes the JS adds) stays as plain CSS in style.css / content.css (the "residual").
  5. The Tailwind v4 CLI compiles only the utilities that are used -> assets/css/tailwind.css (no preflight: the look
     must not change).
Needs: pip install tinycss2 ; npm i tailwindcss @tailwindcss/cli  (in TW_DIR, default /tmp/tw; installed automatically).
"""
import os, re, subprocess, sys, glob, collections
import tinycss2

SITE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and __name__ == '__main__' else None
TW_DIR = os.environ.get('TW_DIR', '/tmp/tw')
CSS_FILES = ['style.css', 'content.css']

PSEUDO_NAME = {':hover': 'hov', ':focus': 'foc', ':active': 'act', ':focus-visible': 'fvis', ':focus-within': 'fwithin',
               ':first-child': 'first', ':last-child': 'last', ':disabled': 'dis', ':checked': 'chk', ':first-of-type': 'firstt',
               ':last-of-type': 'lastt', '::before': 'bef', '::after': 'aft', '::placeholder': 'ph'}
SEL_RE = re.compile(r'^\.(-?[_a-zA-Z][\w-]*)((?:::?[a-z-]+)*)$')

SHORT = {  # shorthand -> longhands it resets
    'margin': ['margin-top', 'margin-right', 'margin-bottom', 'margin-left'],
    'padding': ['padding-top', 'padding-right', 'padding-bottom', 'padding-left'],
    'inset': ['top', 'right', 'bottom', 'left'],
    'gap': ['row-gap', 'column-gap'], 'grid-gap': ['row-gap', 'column-gap'],
    'overflow': ['overflow-x', 'overflow-y'],
    'border-radius': ['border-top-left-radius', 'border-top-right-radius', 'border-bottom-right-radius', 'border-bottom-left-radius'],
    'flex': ['flex-grow', 'flex-shrink', 'flex-basis'],
    'border': ['border-width', 'border-style', 'border-color', 'border-top', 'border-right', 'border-bottom', 'border-left',
               'border-top-width', 'border-top-style', 'border-top-color', 'border-right-width', 'border-right-style',
               'border-right-color', 'border-bottom-width', 'border-bottom-style', 'border-bottom-color', 'border-left-width',
               'border-left-style', 'border-left-color'],
    'border-top': ['border-top-width', 'border-top-style', 'border-top-color'],
    'border-right': ['border-right-width', 'border-right-style', 'border-right-color'],
    'border-bottom': ['border-bottom-width', 'border-bottom-style', 'border-bottom-color'],
    'border-left': ['border-left-width', 'border-left-style', 'border-left-color'],
    'border-width': ['border-top-width', 'border-right-width', 'border-bottom-width', 'border-left-width'],
    'border-style': ['border-top-style', 'border-right-style', 'border-bottom-style', 'border-left-style'],
    'border-color': ['border-top-color', 'border-right-color', 'border-bottom-color', 'border-left-color'],
    'background': ['background-color', 'background-image', 'background-position', 'background-size', 'background-repeat',
                   'background-attachment', 'background-origin', 'background-clip'],
    'font': ['font-style', 'font-variant', 'font-weight', 'font-stretch', 'font-size', 'line-height', 'font-family'],
    'transition': ['transition-property', 'transition-duration', 'transition-timing-function', 'transition-delay'],
    'animation': ['animation-name', 'animation-duration', 'animation-timing-function', 'animation-delay',
                  'animation-iteration-count', 'animation-direction', 'animation-fill-mode', 'animation-play-state'],
    'grid-template': ['grid-template-columns', 'grid-template-rows', 'grid-template-areas'],
    'place-items': ['align-items', 'justify-items'], 'place-content': ['align-content', 'justify-content'],
    'place-self': ['align-self', 'justify-self'], 'flex-flow': ['flex-direction', 'flex-wrap'],
    'text-decoration': ['text-decoration-line', 'text-decoration-style', 'text-decoration-color', 'text-decoration-thickness'],
    'list-style': ['list-style-type', 'list-style-position', 'list-style-image'],
    'outline': ['outline-width', 'outline-style', 'outline-color'], 'columns': ['column-width', 'column-count'],
    'mask': ['mask-image', 'mask-position', 'mask-size', 'mask-repeat'],
    '-webkit-mask': ['-webkit-mask-image', '-webkit-mask-position', '-webkit-mask-size', '-webkit-mask-repeat'],
}
FAMILY = collections.defaultdict(set)  # longhand -> shorthands
for s, ls in SHORT.items():
    for l in ls:
        FAMILY[l].add(s)

# property -> Tailwind prefix taking an arbitrary value
PREFIX = {'margin': 'm', 'margin-top': 'mt', 'margin-right': 'mr', 'margin-bottom': 'mb', 'margin-left': 'ml',
          'padding': 'p', 'padding-top': 'pt', 'padding-right': 'pr', 'padding-bottom': 'pb', 'padding-left': 'pl',
          'width': 'w', 'height': 'h', 'min-width': 'min-w', 'max-width': 'max-w', 'min-height': 'min-h', 'max-height': 'max-h',
          'gap': 'gap', 'row-gap': 'gap-y', 'column-gap': 'gap-x', 'top': 'top', 'right': 'right', 'bottom': 'bottom',
          'left': 'left', 'inset': 'inset', 'z-index': 'z', 'opacity': 'opacity', 'order': 'order', 'line-height': 'leading',
          'letter-spacing': 'tracking', 'border-radius': 'rounded', 'grid-template-columns': 'grid-cols',
          'grid-template-rows': 'grid-rows', 'flex-grow': 'grow', 'flex-shrink': 'shrink', 'flex-basis': 'basis',
          'aspect-ratio': 'aspect', 'transition-duration': 'duration', 'transition-delay': 'delay'}
HINT = {'color': ('text', 'color'), 'background-color': ('bg', 'color'), 'font-size': ('text', 'length')}
KEYWORD = {
    'display': {'block': 'block', 'flex': 'flex', 'grid': 'grid', 'none': 'hidden', 'inline-block': 'inline-block',
                'inline': 'inline', 'inline-flex': 'inline-flex', 'inline-grid': 'inline-grid', 'contents': 'contents',
                'flow-root': 'flow-root', 'table': 'table'},
    'position': {'static': 'static', 'fixed': 'fixed', 'absolute': 'absolute', 'relative': 'relative', 'sticky': 'sticky'},
    'overflow': {'hidden': 'overflow-hidden', 'visible': 'overflow-visible', 'auto': 'overflow-auto', 'scroll': 'overflow-scroll', 'clip': 'overflow-clip'},
    'overflow-x': {'hidden': 'overflow-x-hidden', 'visible': 'overflow-x-visible', 'auto': 'overflow-x-auto', 'scroll': 'overflow-x-scroll', 'clip': 'overflow-x-clip'},
    'overflow-y': {'hidden': 'overflow-y-hidden', 'visible': 'overflow-y-visible', 'auto': 'overflow-y-auto', 'scroll': 'overflow-y-scroll', 'clip': 'overflow-y-clip'},
    'flex-direction': {'row': 'flex-row', 'column': 'flex-col', 'row-reverse': 'flex-row-reverse', 'column-reverse': 'flex-col-reverse'},
    'flex-wrap': {'wrap': 'flex-wrap', 'nowrap': 'flex-nowrap', 'wrap-reverse': 'flex-wrap-reverse'},
    'align-items': {'center': 'items-center', 'flex-start': 'items-start', 'flex-end': 'items-end', 'stretch': 'items-stretch', 'baseline': 'items-baseline'},
    'justify-content': {'center': 'justify-center', 'flex-start': 'justify-start', 'flex-end': 'justify-end', 'space-between': 'justify-between',
                        'space-around': 'justify-around', 'space-evenly': 'justify-evenly'},
    'text-align': {'left': 'text-left', 'center': 'text-center', 'right': 'text-right', 'justify': 'text-justify'},
    'text-transform': {'uppercase': 'uppercase', 'lowercase': 'lowercase', 'capitalize': 'capitalize', 'none': 'normal-case'},
    'pointer-events': {'none': 'pointer-events-none', 'auto': 'pointer-events-auto'},
    'cursor': {'pointer': 'cursor-pointer', 'default': 'cursor-default', 'not-allowed': 'cursor-not-allowed'},
    'object-fit': {'cover': 'object-cover', 'contain': 'object-contain', 'fill': 'object-fill', 'none': 'object-none'},
    'visibility': {'hidden': 'invisible', 'visible': 'visible'},
    'box-sizing': {'border-box': 'box-border', 'content-box': 'box-content'},
    'white-space': {'nowrap': 'whitespace-nowrap', 'normal': 'whitespace-normal', 'pre': 'whitespace-pre', 'pre-wrap': 'whitespace-pre-wrap'},
    'text-decoration': {'underline': 'underline', 'none': 'no-underline', 'line-through': 'line-through'},
    'font-style': {'italic': 'italic', 'normal': 'not-italic'},
}


def mq_name(prelude):
    """'screen and (max-width:991px)' -> ('mq-max991', '(max-width:991px)') ; None if not a plain single width query"""
    p = re.sub(r'\s+', '', prelude.lower()).replace('screenand', '')
    m = re.fullmatch(r'\((max|min)-width:(\d+)px\)', p)
    if m:
        return 'mq-%s%s' % (m.group(1), m.group(2)), '(%s-width:%spx)' % (m.group(1), m.group(2))
    if p == '(prefers-reduced-motion:reduce)':
        return 'mq-reduce', p
    return None


def split_selectors(tokens):
    parts, cur = [], []
    for t in tokens:
        if t.type == 'literal' and t.value == ',':
            parts.append(tinycss2.serialize(cur).strip()); cur = []
        else:
            cur.append(t)
    parts.append(tinycss2.serialize(cur).strip())
    return [p for p in parts if p]


def specificity(sel):
    sel = re.sub(r':where\([^)]*\)', '', sel)
    sel = re.sub(r':(not|is|has)\(', '(', sel)
    sel = re.sub(r'"[^"]*"|\'[^\']*\'', '', sel)
    a = len(re.findall(r'#[\w-]+', sel))
    c = len(re.findall(r'::[\w-]+', sel))
    sel2 = re.sub(r'::[\w-]+', ' ', sel)
    b = len(re.findall(r'\.[\w-]+|\[[^\]]*\]|:[\w-]+', sel2))
    sel3 = re.sub(r'\[[^\]]*\]|\.[\w-]+|#[\w-]+|:[\w-]+(\([^)]*\))?', ' ', sel2)
    c += len(re.findall(r'(?<![\w-])[a-zA-Z][\w-]*', sel3))
    return a, b, c


def layer_of(sel):
    a, b, c = specificity(sel)
    if a == 0 and b == 0:
        return 'base'
    if a == 0 and b == 1 and c == 0:
        return 'components'
    return 'plain'


def specificity_is_low(sel):
    """True for selectors with no class/id/attribute/pseudo-class (element rules): these belong in @layer base"""
    return not re.search(r'[.#\[]|:(?!:)', sel) or bool(re.fullmatch(r'(html|body|\*|:root|\*,\s*::before,\s*::after|[a-z0-9, >+~-]+)', sel))


def esc_val(v):
    v = v.strip().replace('"', "'")
    v = re.sub(r'\s*!\s*important\s*$', '', v)
    v = v.replace('_', '\\_')
    v = re.sub(r'\s+', '_', v)
    return v


def unsafe(prop, val):
    return bool(re.search(r'[\\;{}<>`\n]|data:', val))


def utility(prop, val, imp):
    v = val.strip()
    bang = '!' if imp else ''
    kw = KEYWORD.get(prop, {}).get(v)
    if kw:
        return kw + bang
    if prop in HINT:
        pre, hint = HINT[prop]
        return '%s-[%s:%s]%s' % (pre, hint, esc_val(v), bang)
    if prop in PREFIX:
        return '%s-[%s]%s' % (PREFIX[prop], esc_val(v), bang)
    return '[%s:%s]%s' % (prop, esc_val(v), bang)


class Entry:
    __slots__ = ('ctx', 'prop', 'val', 'imp', 'order')

    def __init__(self, ctx, prop, val, imp, order):
        self.ctx, self.prop, self.val, self.imp, self.order = ctx, prop, val, imp, order


def parse_sheets(css_dir, js_classes):
    """returns (conv: class -> [Entry], residual: {file: (base_css, plain_css)}, variants: ordered dict name->css condition)"""
    conv = collections.defaultdict(list)
    resid = {}
    order = 0
    medias = {}
    blocked = set()  # classes that have any rule we could not convert safely -> keep ALL their rules residual (checked in pass 2)
    parsed = []
    for f in CSS_FILES:
        src = open(os.path.join(css_dir, f), encoding='utf-8').read()
        parsed.append((f, tinycss2.parse_stylesheet(src, skip_comments=True, skip_whitespace=True)))

    ALIAS = {'grid-column-gap': 'column-gap', 'grid-row-gap': 'row-gap', 'grid-gap': 'gap'}

    def rule_info(rule, mq):
        """-> (good [(cls, pseudos)], rest selectors, safe decls, unsafe decls)"""
        sels = split_selectors(rule.prelude)
        decls = tinycss2.parse_declaration_list(rule.content, skip_comments=True, skip_whitespace=True)
        safe, bad = [], []
        for d in decls:
            if d.type != 'declaration':
                return [], sels, [], []
            n = d.name if d.name.startswith('--') else d.lower_name
            v = tinycss2.serialize(d.value).strip()
            if unsafe(n, v):
                bad.append(d)
            else:
                safe.append((ALIAS.get(n, n), v, d.important))
        good, rest = [], []
        for s in sels:
            m = SEL_RE.match(s)
            if m:
                cls, ps = m.group(1), re.findall(r'::?[a-z-]+', m.group(2))
                ps = ['::' + p[1:] if p in (':before', ':after') else p for p in ps]
                if all(p in PSEUDO_NAME for p in ps) and not cls.startswith('w-') and cls not in js_classes and decls:
                    good.append((cls, ps)); continue
            rest.append(s)
        return good, rest, safe, bad

    def emit(sels, content, buckets):
        groups = collections.OrderedDict()
        for sel in sels:
            groups.setdefault(layer_of(sel), []).append(sel)
        for layer, ss in groups.items():
            buckets[layer].append('%s{%s}' % (', '.join(ss), content))

    def bad_text(bad):
        return ';'.join('%s:%s%s' % (d.name, tinycss2.serialize(d.value).strip(), '!important' if d.important else '') for d in bad)

    for f, nodes in parsed:
        L = []; buckets = {'base': L, 'components': L, 'plain': L}
        for node in nodes:
            if node.type == 'qualified-rule':
                good, rest, safe, bad = rule_info(node, None)
                if good:
                    order += 1
                    for cls, ps in good:
                        for n, v, imp in safe:
                            conv[cls].append(Entry((None, tuple(ps)), n, v, imp, order))
                    if bad:
                        emit(['.%s%s' % (c, ''.join(p)) for c, p in good], bad_text(bad), buckets)
                if rest:
                    emit(rest, tinycss2.serialize(node.content), buckets)
            elif node.type == 'at-rule' and node.lower_at_keyword == 'media':
                mq = mq_name(tinycss2.serialize(node.prelude).strip())
                inner = tinycss2.parse_rule_list(node.content, skip_comments=True, skip_whitespace=True)
                L2 = []; nb = {'base': L2, 'components': L2, 'plain': L2}
                for r in inner:
                    if r.type != 'qualified-rule':
                        nb['plain'].append(r.serialize()); continue
                    good, rest, safe, bad = rule_info(r, mq) if mq else ([], split_selectors(r.prelude), [], [])
                    if good:
                        medias[mq[0]] = mq[1]
                        order += 1
                        for cls, ps in good:
                            for n, v, imp in safe:
                                conv[cls].append(Entry((mq[0], tuple(ps)), n, v, imp, order))
                        if bad:
                            emit(['.%s%s' % (c, ''.join(p)) for c, p in good], bad_text(bad), nb)
                    if rest:
                        emit(rest, tinycss2.serialize(r.content), nb)
                head = '@media %s{' % tinycss2.serialize(node.prelude).strip()
                if L2: L.append(head + ''.join(L2) + '}')
            else:
                buckets['plain'].append(node.serialize())
        resid[f] = buckets
    return conv, resid, medias


def mq_contains(big, small):
    """True when media condition `big` matches whenever `small` matches (None = always)"""
    if big is None or big == small:
        return True
    if small is None:
        return False
    mb, ms = re.fullmatch(r'mq-(max|min)(\d+)', big), re.fullmatch(r'mq-(max|min)(\d+)', small)
    if not (mb and ms) or mb.group(1) != ms.group(1):
        return False
    nb, ns = int(mb.group(2)), int(ms.group(2))
    return nb >= ns if mb.group(1) == 'max' else nb <= ns


def mq_range(mq):
    """(lo, hi) width range a media variant covers"""
    if mq is None:
        return (0, 10 ** 6)
    m = re.fullmatch(r'mq-(max|min)(\d+)', mq)
    if not m:
        return None
    n = int(m.group(2))
    return (0, n) if m.group(1) == 'max' else (n, 10 ** 6)


def mq_rank(mq):
    """output order of the media variants: base, min ascending, max descending"""
    if mq is None:
        return (0, 0)
    m = re.fullmatch(r'mq-(max|min)(\d+)', mq)
    if not m:
        return (3, 0)
    n = int(m.group(2))
    return (1, n) if m.group(1) == 'min' else (2, -n)


def drop_redundant(keep):
    """a media-variant declaration that repeats the value already in force there (e.g. the same custom property at every
    breakpoint) adds nothing: drop it"""
    out = []
    for e in keep:
        if e.ctx[0] is None or e.imp:
            out.append(e); continue
        r = mq_range(e.ctx[0])
        same = [y for y in keep if y is not e and y.prop == e.prop and y.ctx[1] == e.ctx[1]]
        if r is None or not same:
            out.append(e); continue
        cont, bad = [], False
        for y in same:
            ry = mq_range(y.ctx[0])
            if ry is None:
                bad = True; break
            if ry[0] <= r[0] and ry[1] >= r[1]:
                cont.append(y)
            elif ry[0] > r[1] or ry[1] < r[0]:
                continue                      # disjoint
            else:
                bad = True; break             # partial overlap: leave it
        if bad or not cont:
            out.append(e); continue
        winner = max(cont, key=lambda y: mq_rank(y.ctx[0]))
        if winner.val == e.val and not winner.imp:
            continue
        out.append(e)
    return out


def resolve(entries):
    """cascade-resolve one element's entries -> (list of (Entry, low) , conflicts)"""
    cur = {}
    for e in sorted(entries, key=lambda e: e.order):
        key = (e.ctx, e.prop)
        old = cur.get(key)
        if old and old.imp and not e.imp:
            continue
        if e.prop in SHORT:
            for l in SHORT[e.prop]:
                o = cur.get((e.ctx, l))
                if o and not (o.imp and not e.imp):
                    del cur[(e.ctx, l)]
        cur[key] = e
    # a later rule whose media condition covers an earlier one's makes the earlier one dead
    allv = list(cur.values())
    keep = []
    for x in allv:
        dead = any(y is not x and (y.prop == x.prop or y.prop in FAMILY.get(x.prop, ())) and y.ctx[1] == x.ctx[1]
                   and y.order > x.order and y.imp >= x.imp and mq_contains(y.ctx[0], x.ctx[0]) for y in allv)
        if not dead:
            keep.append(x)
    keep = drop_redundant(keep)
    ctxprops = {(e.ctx, e.prop) for e in keep}
    out, conflicts = [], []
    for e in keep:
        low = False
        for l in SHORT.get(e.prop, ()):
            if (e.ctx, l) in ctxprops:           # shorthand earlier in the cascade, longhand later: shorthand must sort first
                low = True; conflicts.append((e.prop, l))
        out.append((e, low))
    return out, conflicts


def variant_prefix(ctx):
    mq, ps = ctx
    pre = ''
    if mq:
        pre += mq + ':'
    if ps:
        pre += '-'.join(PSEUDO_NAME[p] for p in ps) + ':'
    return pre


def main(site=None):
    site = site or SITE
    css_dir = os.path.join(site, 'assets', 'css')
    # classes the JS may add at run time -> must keep their CSS.
    # our own scripts (content.js, boot.js): only classes that are really added/created there;
    # third-party / Webflow runtime: any occurrence of the class name counts
    own, vendor = '', ''
    for p in glob.glob(os.path.join(site, 'assets', '**', '*.js'), recursive=True):
        t = open(p, encoding='utf-8', errors='ignore').read() + '\n'
        if os.path.basename(p) in ('content.js', 'boot.js'):
            own += t
        else:
            vendor += t
    own_cls = set()
    for m in re.finditer(r'classList\.(?:add|remove|toggle|replace)\(([^)]*)\)', own):
        own_cls.update(re.findall(r'["\']([^"\']+)["\']', m.group(1)))
    for m in re.finditer(r'(?:className\s*\+?=|setAttribute\(\s*["\']class["\']\s*,)\s*["\']([^"\']+)', own):
        own_cls.update(m.group(1).split())
    for m in re.finditer(r'class=\\?["\']([^"\'<>]+)', own):
        own_cls.update(m.group(1).split())
    own_cls = {c for t in own_cls for c in t.split()}
    html_files = [p for p in glob.glob(os.path.join(site, '**', '*.html'), recursive=True) if '/downloads/' not in p]
    all_classes = set()
    for p in html_files:
        for m in re.finditer(r'\sclass="([^"]*)"', open(p, encoding='utf-8').read()):
            all_classes.update(m.group(1).split())
    js_classes = {c for c in all_classes if re.search(r'(?<![\w-])' + re.escape(c) + r'(?![\w-])', vendor)} | own_cls
    conv, resid, medias = parse_sheets(css_dir, js_classes)

    orig_classes = set(all_classes)
    # element class attributes -> utilities
    cache, conflicts, n_utils, used_variants = {}, collections.Counter(), 0, set()

    def utils_for(classes):
        key = tuple(classes)
        if key in cache:
            return cache[key]
        ents = []
        for c in classes:
            ents.extend(conv.get(c, ()))
        res, conf = resolve(ents)
        for c in conf:
            conflicts[c] += 1
        out = []
        for e, low in sorted(res, key=lambda t: (t[0].ctx[0] or '', t[0].ctx[1], t[0].prop)):
            u = utility(e.prop, e.val, e.imp)
            pre = variant_prefix(e.ctx) + ('lo:' if low else '')
            if e.ctx[1]:
                used_variants.add(e.ctx[1])
            out.append(pre + u)
        cache[key] = ' '.join(out)
        return cache[key]

    for p in html_files:
        t = open(p, encoding='utf-8').read()

        def rep(m):
            cl = m.group(1).split()
            u = utils_for(cl)
            return ' class="%s"' % (m.group(1) + (' ' + u if u else ''))
        t2 = re.sub(r'\sclass="([^"]*)"', rep, t)
        open(p, 'w', encoding='utf-8').write(t2)

    # residual CSS
    for f, bk in resid.items():
        body = ''
        body += '\n'.join(bk['plain'])
        open(os.path.join(css_dir, f), 'w', encoding='utf-8').write(body)

    # tailwind input
    order = sorted(medias, key=lambda n: (0 if 'min' in n else 1 if 'max' in n else 2, int(re.sub(r'\D', '', n) or 0) * (1 if 'min' in n else -1)))
    lines = ['@import "tailwindcss/utilities.css" source(none);']
    for pseudos in sorted(used_variants):
        name = '-'.join(PSEUDO_NAME[p] for p in pseudos)
        lines.append('@custom-variant %s (&%s);' % (name, ''.join(pseudos)))
    for n in order:
        lines.append('@custom-variant %s (@media %s);' % (n, medias[n]))
    lines.append('@custom-variant lo (:where(&));')
    lines.append('@source "%s/**/*.html";' % site)
    inp = os.path.join(TW_DIR, 'input.css')
    open(inp, 'w').write('\n'.join(lines) + '\n')
    if not os.path.exists(os.path.join(TW_DIR, 'node_modules', '.bin', 'tailwindcss')):
        os.makedirs(TW_DIR, exist_ok=True)
        subprocess.run(['npm', 'i', '--silent', 'tailwindcss', '@tailwindcss/cli'], cwd=TW_DIR, check=True)
    out = os.path.join(css_dir, 'tailwind.css')
    subprocess.run([os.path.join(TW_DIR, 'node_modules', '.bin', 'tailwindcss'), '-i', inp, '-o', out, '--minify'], cwd=TW_DIR, check=True,
                   stderr=subprocess.DEVNULL)
    # an original class name that is also a Tailwind utility (flex, block, container...) would get CSS it never had
    css_out = open(out, encoding='utf-8').read()
    clash = sorted(c for c in orig_classes if re.search(r'(^|[},])\.' + re.escape(c) + r'(?=[,{])', css_out))
    if clash:
        print('tailwind: WARNING original classes that are now Tailwind utilities:', clash)
    # link it on every page AFTER style.css/content.css: equal-specificity ties go to the utilities, like the original order
    for p in html_files:
        t = open(p, encoding='utf-8').read()
        t = re.sub(r'(<link href="((?:\.\./)*)assets/css/content\.css" rel="stylesheet" type="text/css"/>)',
                   lambda m: m.group(1) + '<link href="%sassets/css/tailwind.css" rel="stylesheet" type="text/css"/>' % m.group(2), t, count=1)
        open(p, 'w', encoding='utf-8').write(t)
    print('tailwind: %d converted classes, %d JS-protected, utilities css %d B, conflicts %s' %
          (len(conv), len(js_classes), os.path.getsize(out), dict(conflicts)))


if __name__ == '__main__':
    main()
