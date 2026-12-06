"""automata.py ― 第1章〜第16章のコードを、本の順に全部並べたもの。

動かし方：python3 automata.py
本に載せた実行結果が、章の順に全部表示されます。
ある章で止めたいときは、その章の最後の節より後ろを消してください。
"""


# ============================================================
# 第1章　言語を集合として見る
# ============================================================

# ----------------------------------------
# 1.1 アルファベットと文字列

# automata.py ― この本のコードは、すべてこのファイルに
# 章の順に書き足していく
import itertools


def strings(sigma, n):
    """長さ n 以下の文字列を、短い順に全部返す"""
    chars = sorted(sigma)
    out = []
    for k in range(n + 1):
        for t in itertools.product(chars, repeat=k):
            out.append("".join(t))
    return out


print(strings({"a", "b"}, 2))


# ----------------------------------------
# 1.2 言語は文字列の集合

def even_a(w):
    """L1：a の個数が偶数"""
    return w.count("a") % 2 == 0


def anbn(w):
    """L2：a を n 個並べた後に b を n 個"""
    n = len(w) // 2
    return w == "a" * n + "b" * n


def show(lang, sigma, n):
    """長さ n 以下で、lang に入る文字列を並べる"""
    ws = [w for w in strings(sigma, n) if lang(w)]
    print([w if w else "ε" for w in ws])


show(even_a, {"a", "b"}, 3)
show(anbn, {"a", "b"}, 6)


# ----------------------------------------
# 1.3 言語どうしの演算

def concat(A, B):
    """連結 AB"""
    return {x + y for x in A for y in B}


def star(A, n):
    """A* のうち、長さ n 以下の部分"""
    out, new = {""}, {""}
    while new:
        new = {w for w in concat(new, A)
               if len(w) <= n}
        new -= out
        out |= new
    return out


A, B = {"a", "ab"}, {"b", ""}
print(sorted(concat(A, B)))
print(sorted(star({"ab", "c"}, 3),
             key=lambda w: (len(w), w)))


# ============================================================
# 第2章　文法で言語を作る
# ============================================================

# ----------------------------------------
# 2.1 書き換えの規則

# ----------------------------------------
# 2.2 文法を Python で動かす

from collections import deque


def is_terminal(form):
    """非終端記号（大文字）を含まないか"""
    return not any(c.isupper() for c in form)


def generate(rules, start, n, slack=2, limit=200000):
    """長さ n 以下で、文法が生成する文字列を集める"""
    seen, found = {start}, set()
    queue = deque([start])
    while queue and limit > 0:
        limit -= 1
        form = queue.popleft()
        if is_terminal(form):
            found.add(form)
            continue
        for lhs, rhs in rules:
            i = form.find(lhs)
            while i >= 0:
                new = form[:i] + rhs
                new += form[i + len(lhs):]
                t = sum(not c.isupper() for c in new)
                if (t <= n and len(new) <= n + slack
                        and new not in seen):
                    seen.add(new)
                    queue.append(new)
                i = form.find(lhs, i + 1)
    return sorted(found, key=lambda w: (len(w), w))


G_anbn = [("S", "aSb"), ("S", "")]
print(generate(G_anbn, "S", 8))


# ----------------------------------------
# 2.3 いろいろな文法

G_even = [("S", "aA"), ("S", "bS"), ("S", ""),
          ("A", "aS"), ("A", "bA")]
print(generate(G_even, "S", 3))


G_expr = [("E", "E+T"), ("E", "T"),
          ("T", "T*F"), ("T", "F"),
          ("F", "(E)"), ("F", "n")]
print(generate(G_expr, "E", 3))


G_abc = [("S", "aSBC"), ("S", "aBC"),
         ("CB", "BC"),
         ("aB", "ab"), ("bB", "bb"),
         ("bC", "bc"), ("cC", "cc")]
print(generate(G_abc, "S", 9))


# ----------------------------------------
# 2.4 規則の形で 4 段に分ける

def is_nt(c):
    return c.isupper()


def chomsky_type(rules, start="S"):
    """規則の形から、文法の型（3, 2, 1, 0）を返す"""
    for l, _ in rules:
        if not any(is_nt(c) for c in l):
            raise ValueError(f"not a rule: {l!r}")
    rights = "".join(r for _, r in rules)

    def type3(l, r):
        if len(l) != 1 or not is_nt(l):
            return False
        if r == "" or (len(r) == 1 and not is_nt(r)):
            return True
        return (len(r) == 2 and not is_nt(r[0])
                and is_nt(r[1]))

    def type2(l, r):
        return len(l) == 1 and is_nt(l)

    def type1(l, r):
        if l == start and r == "":
            return start not in rights
        return len(l) <= len(r)

    for t, ok in [(3, type3), (2, type2), (1, type1)]:
        if all(ok(l, r) for l, r in rules):
            return t
    return 0


for name, G in [("G_even", G_even),
                ("G_anbn", G_anbn),
                ("G_expr", G_expr), ("G_abc", G_abc)]:
    print(name, "タイプ", chomsky_type(G))


# ============================================================
# 第3章　有限オートマトン
# ============================================================

# ----------------------------------------
# 3.1 3 の倍数を判定する機械

# ----------------------------------------
# 3.2 DFA の定義

# ----------------------------------------
# 3.3 DFA を Python で書く

class DFA:
    def __init__(self, delta, start, accept):
        self.delta = delta    # {(状態, 文字): 次の状態}
        self.start = start
        self.accept = set(accept)

    def run(self, w):
        """読み終えた状態（行き先が無ければ None）"""
        q = self.start
        for c in w:
            q = self.delta.get((q, c))
            if q is None:
                return None
        return q

    def accepts(self, w):
        return self.run(w) in self.accept

    def states(self):
        qs = {self.start} | self.accept
        for (q, _), r in self.delta.items():
            qs |= {q, r}
        return qs

    def alphabet(self):
        return {c for (_, c) in self.delta}


mod3 = DFA({(r, c): (2 * r + int(c)) % 3
            for r in range(3) for c in "01"},
           start=0, accept={0})

for w in ["110", "111", "1001", "1111", "10010"]:
    print(w, int(w, 2), mod3.accepts(w))


# ----------------------------------------
# 3.4 状態は「過去の要約」

def trace(dfa, w):
    q, path = dfa.start, [str(dfa.start)]
    for c in w:
        q = dfa.delta.get((q, c))
        path.append(f"-{c}-> {q}")
    return " ".join(path)

print(trace(mod3, "10010"))


even_a_dfa = DFA(
    {("q0", "a"): "q1", ("q0", "b"): "q0",
     ("q1", "a"): "q0", ("q1", "b"): "q1"},
    start="q0", accept={"q0"})

# 第1章の判定器 even_a と、長さ 8 まで全部で比べる
ws = strings({"a", "b"}, 8)
same = all(even_a_dfa.accepts(w) == even_a(w)
           for w in ws)
print(len(ws), "個を比べた:", same)


# ----------------------------------------
# 3.5 二つの機械を並べて動かす

def product(A, B, both=True):
    """A と B を同時に動かす DFA
    （both=False なら和集合）"""
    sigma = A.alphabet() | B.alphabet()
    start = (A.start, B.start)
    delta, todo, seen = {}, [start], {start}
    while todo:
        p, q = todo.pop()
        for c in sigma:
            nxt = (A.delta.get((p, c)),
                   B.delta.get((q, c)))
            delta[((p, q), c)] = nxt
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)

    def ok(p, q):
        x, y = p in A.accept, q in B.accept
        return (x and y) if both else (x or y)

    acc = {s for s in seen if ok(*s)}
    return DFA(delta, start, acc)


even_1 = DFA({("e", "0"): "e", ("e", "1"): "o",
              ("o", "0"): "o", ("o", "1"): "e"},
             start="e", accept={"e"})

both = product(mod3, even_1)
print("状態の数:", len(both.states()))
print(*[w for w in strings({"0", "1"}, 5)
        if both.accepts(w) and w[:1] == "1"])


DEAD = "∅"

def complete(dfa, sigma):
    """行き先の無い組を、捨て状態 ∅ に向ける"""
    delta = dict(dfa.delta)
    for q in dfa.states() | {DEAD}:
        for c in sigma:
            delta.setdefault((q, c), DEAD)
    return DFA(delta, dfa.start, dfa.accept)

def complement(dfa, sigma):
    full = complete(dfa, sigma)
    return DFA(full.delta, full.start,
               full.states() - full.accept)

not3 = complement(mod3, "01")
print(*[w for w in strings("01", 4)
        if not3.accepts(w) and w[:1] == "1"])


# ============================================================
# 第4章　非決定性とその消し方
# ============================================================

# ----------------------------------------
# 4.1 行き先を一つに決めない機械

# ----------------------------------------
# 4.2 全部の道筋を同時に追う

class NFA:
    def __init__(self, delta, start, accept):
        self.delta = delta  # {(状態, 文字): 状態の集合}
        self.start = start    # 文字 "" は ε 遷移を表す
        self.accept = set(accept)

    def close(self, S):
        """S に、ε 遷移だけでたどれる状態を足す"""
        stack, out = list(S), set(S)
        while stack:
            q = stack.pop()
            for r in self.delta.get((q, ""), ()):
                if r not in out:
                    out.add(r)
                    stack.append(r)
        return frozenset(out)

    def step(self, S, c):
        """S の各状態から c で行ける状態の集合"""
        nxt = set()
        for q in S:
            nxt |= self.delta.get((q, c), set())
        return self.close(nxt)

    def accepts(self, w):
        S = self.close({self.start})
        for c in w:
            S = self.step(S, c)
        return bool(S & self.accept)

    def alphabet(self):
        return {c for (_, c) in self.delta if c != ""}


def kth_last_a(k):
    """後ろから k 文字目が a の文字列を受理する NFA"""
    d = {(0, "a"): {0, 1}, (0, "b"): {0}}
    for i in range(1, k):
        d[(i, "a")] = {i + 1}
        d[(i, "b")] = {i + 1}
    return NFA(d, 0, {k})


N3 = kth_last_a(3)
for w in ["abb", "baab", "aaaa", "abab", "ab"]:
    print(w, N3.accepts(w))


S = N3.close({N3.start})
print(sorted(S))
for c in "baab":
    S = N3.step(S, c)
    print(c, sorted(S))


# ----------------------------------------
# 4.3 部分集合構成：NFA を DFA に直す

def to_dfa(nfa):
    """部分集合構成：状態の集合を DFA の 1 状態に"""
    sigma = sorted(nfa.alphabet())
    start = nfa.close({nfa.start})
    delta, todo, seen = {}, [start], {start}
    while todo:
        S = todo.pop()
        for c in sigma:
            T = nfa.step(S, c)
            if not T:          # 空集合は捨て状態
                continue
            delta[(S, c)] = T
            if T not in seen:
                seen.add(T)
                todo.append(T)
    acc = {S for S in seen if S & nfa.accept}
    return DFA(delta, start, acc)


def renumber(dfa):
    """状態に、幅優先でたどった順の番号を付け直す"""
    sigma = sorted(dfa.alphabet())
    num, order = {dfa.start: 0}, [dfa.start]
    for q in order:
        for c in sigma:
            r = dfa.delta.get((q, c))
            if r is not None and r not in num:
                num[r] = len(order)
                order.append(r)
    delta = {(num[q], c): num[r]
             for (q, c), r in dfa.delta.items()
             if q in num}
    return DFA(delta, 0, {num[q] for q in dfa.accept
                          if q in num})


D3 = to_dfa(N3)
for S in sorted(D3.states(), key=sorted):
    mark = "受理" if S in D3.accept else ""
    print(f"{sorted(S)} {mark}".rstrip())


D3n = renumber(D3)
ws = strings({"a", "b"}, 10)
same = all(D3n.accepts(w) == N3.accepts(w)
           for w in ws)
print(len(ws), "個を比べた:", same)
print("DFA の状態の数:", len(D3n.states()))


# ----------------------------------------
# 4.4 その代わり、状態が爆発する

for k in range(1, 9):
    d = to_dfa(kth_last_a(k))
    n = len(d.states())
    print(f"k={k}  NFA {k + 1:2} 状態  DFA {n:3} 状態")


# ----------------------------------------
# 4.5 正規文法から NFA へ

def grammar_to_nfa(rules, start="S"):
    """正規文法（タイプ3）を NFA に読み替える"""
    end = ("end",)   # 文法の記号とぶつからない名前
    d, acc = {}, {end}
    for lhs, rhs in rules:
        if rhs == "":
            acc.add(lhs)
        elif len(rhs) == 1:
            d.setdefault((lhs, rhs), set()).add(end)
        else:
            key = (lhs, rhs[0])
            d.setdefault(key, set()).add(rhs[1])
    return NFA(d, start, acc)


G_ab = [("S", "aS"), ("S", "bS"), ("S", "aA"),
        ("A", "b")]       # ab で終わる文字列
N_ab = grammar_to_nfa(G_ab)
print([w for w in strings("ab", 3)
       if N_ab.accepts(w)])
print(generate(G_ab, "S", 3))


# ============================================================
# 第5章　正規表現とオートマトンは同じもの
# ============================================================

# ----------------------------------------
# 5.1 正規表現の定義

# ----------------------------------------
# 5.2 正規表現を木に直す

class Parser:
    """正規表現の文字列を、木（タプル）に直す"""

    def __init__(self, src):
        self.s, self.i = src, 0

    def peek(self):
        if self.i < len(self.s):
            return self.s[self.i]
        return None

    def eat(self, c):
        if self.peek() != c:
            msg = f"{self.i} 文字目に {c} が要る"
            raise SyntaxError(msg)
        self.i += 1

    def parse(self):
        t = self.alt()
        if self.peek() is not None:
            raise SyntaxError(f"{self.i} 文字目が余分")
        return t


class Parser(Parser):     # 続き：上の枠の下に貼る

    def alt(self):                  # r|s
        t = self.cat()
        while self.peek() == "|":
            self.eat("|")
            t = ("alt", t, self.cat())
        return t

    def cat(self):                  # rs
        parts = []
        while self.peek() not in (None, "|", ")"):
            parts.append(self.rep())
        if not parts:
            return ("eps",)
        t = parts[0]
        for p in parts[1:]:
            t = ("cat", t, p)
        return t


class Parser(Parser):     # 続き：上の枠の下に貼る

    def rep(self):                  # r*  r+  r?
        t = self.atom()
        while self.peek() in ("*", "+", "?"):
            op = self.peek()
            self.eat(op)
            if op == "*":
                t = ("star", t)
            elif op == "+":
                t = ("plus", t)
            else:
                t = ("alt", t, ("eps",))
        return t

    def atom(self):                 # a  (r)
        c = self.peek()
        if c == "(":
            self.eat("(")
            t = self.alt()
            self.eat(")")
            return t
        if c is None or c in "*+?":
            msg = f"{self.i} 文字目に文字が要る"
            raise SyntaxError(msg)
        self.eat(c)
        return ("lit", c)


print(Parser("ab*").parse())
print(Parser("(a|)b").parse())


# ----------------------------------------
# 5.3 正規表現から NFA へ：トンプソン構成

def thompson(tree):
    """正規表現の木から NFA を作る（トンプソン構成）"""
    d = {}
    ids = itertools.count()

    def edge(p, c, q):
        d.setdefault((p, c), set()).add(q)

    def build(t):
        """t を受理する部品を作り、入口と出口を返す"""
        s, f, kind = next(ids), next(ids), t[0]
        if kind == "lit":
            edge(s, t[1], f)
        elif kind == "eps":
            edge(s, "", f)
        elif kind == "cat":
            s1, f1 = build(t[1])
            s2, f2 = build(t[2])
            edge(s, "", s1)
            edge(f1, "", s2)
            edge(f2, "", f)
        elif kind == "alt":
            for sub in t[1:]:
                s1, f1 = build(sub)
                edge(s, "", s1)
                edge(f1, "", f)
        elif kind == "star":
            s1, f1 = build(t[1])
            for p in (s, f1):
                for q in (s1, f):
                    edge(p, "", q)
        elif kind == "plus":  # s->f の無い star
            s1, f1 = build(t[1])
            edge(s, "", s1)
            edge(f1, "", s1)
            edge(f1, "", f)
        return s, f

    s, f = build(tree)
    return NFA(d, s, {f})


def regex_nfa(src):
    return thompson(Parser(src).parse())


import re


def same_as_re(src, sigma="ab", n=8):
    nfa = regex_nfa(src)
    return all(
        bool(re.fullmatch(src, w)) == nfa.accepts(w)
        for w in strings(sigma, n))


for src in ["(a|b)*abb", "a*b*", "(ab|ba)*",
            "(a|)b+", "((a|b)(a|b))*", "(a*b*)*",
            "b*(ab*ab*)*"]:
    print(f"{src:15}", same_as_re(src))


# ----------------------------------------
# 5.4 DFA から正規表現へ：状態除去

def top_alt(r):
    """括弧の外に | があるか"""
    depth = 0
    for c in r:
        depth += {"(": 1, ")": -1}.get(c, 0)
        if c == "|" and depth == 0:
            return True
    return False


def atomic(r):
    """r 全体が 1 文字か、1 組の括弧で囲まれているか"""
    if len(r) == 1:
        return True
    if not (r.startswith("(") and r.endswith(")")):
        return False
    depth = 0
    for i, c in enumerate(r):
        depth += {"(": 1, ")": -1}.get(c, 0)
        if depth == 0 and i < len(r) - 1:
            return False
    return True


def re_alt(r, s):
    return r if r == s else f"{r}|{s}"


def re_cat(*parts):
    out = ""
    for r in parts:
        out += f"({r})" if top_alt(r) else r
    return out


def re_star(r):
    if r == "":
        return ""
    return r + "*" if atomic(r) else f"({r})*"


def to_regex(dfa, order=None):
    """状態除去で、DFA を同じ言語の正規表現に直す"""
    E = {}                      # {(p, q): 正規表現}

    def add(p, q, r):
        if (p, q) in E:
            r = re_alt(E[(p, q)], r)
        E[(p, q)] = r

    for (p, c), q in dfa.delta.items():
        add(p, q, c)
    S, F = ("start",), ("final",)   # 新しい名前
    add(S, dfa.start, "")
    for q in dfa.accept:
        add(q, F, "")
    for k in order or sorted(dfa.states(), key=str):
        loop = re_star(E.pop((k, k), ""))
        ins = [(p, r) for (p, q), r in E.items()
               if q == k]
        outs = [(q, r) for (p, q), r in E.items()
                if p == k]
        for p, _ in ins:
            del E[(p, k)]
        for q, _ in outs:
            del E[(k, q)]
        for p, r1 in ins:
            for q, r3 in outs:
                add(p, q, re_cat(r1, loop, r3))
    return E.get((S, F))    # None なら空の言語


r3 = to_regex(mod3, order=[2, 1, 0])
print(r3)
print(all(bool(re.fullmatch(r3, w)) == mod3.accepts(w)
          for w in strings("01", 12)))


# ============================================================
# 第6章　正規表現エンジンを作る
# ============================================================

# ----------------------------------------
# 6.1 使える記法を増やす

class Parser2(Parser):
    """. と [...] と \\ を読める Parser"""
    def atom(self):
        c = self.peek()
        if c == ".":
            self.eat(".")
            return ("any",)
        if c == "[":
            return self.char_set()
        if c == "\\":
            self.eat("\\")
            c = self.one()
            return ("lit", c)
        return super().atom()

    def char_set(self):
        self.eat("[")
        neg = self.peek() == "^"
        if neg:
            self.eat("^")
        chars = set()
        while self.peek() not in ("]", None):
            lo = self.one()
            if self.peek() == "-":
                self.eat("-")
                hi = self.one()
                for k in range(ord(lo), ord(hi) + 1):
                    chars.add(chr(k))
            else:
                chars.add(lo)
        self.eat("]")
        return ("set", frozenset(chars), neg)

    def one(self):
        c = self.peek()
        if c is None:
            msg = f"{self.i} 文字目に文字が要る"
            raise SyntaxError(msg)
        self.i += 1
        return c


# ----------------------------------------
# 6.2 正規表現を「命令の列」に直す

def compile_re(tree):
    """正規表現の木を、命令の列に直す"""
    prog = []

    def emit(*ins):
        prog.append(list(ins))
        return len(prog) - 1

    def gen(t):
        k = t[0]
        if k == "lit":
            emit("char", t[1])
        elif k in ("any", "set"):
            emit(*t)
        elif k == "cat":
            gen(t[1])
            gen(t[2])
        elif k == "alt":
            sp = emit("split", None, None)
            prog[sp][1] = len(prog)
            gen(t[1])
            j = emit("jmp", None)
            prog[sp][2] = len(prog)
            gen(t[2])
            prog[j][1] = len(prog)
        elif k == "star":
            sp = emit("split", None, None)
            prog[sp][1] = len(prog)
            gen(t[1])
            emit("jmp", sp)
            prog[sp][2] = len(prog)
        elif k == "plus":
            top = len(prog)
            gen(t[1])
            sp = emit("split", top, None)
            prog[sp][2] = len(prog)

    gen(tree)
    emit("match")
    return prog


def listing(prog):
    for i, ins in enumerate(prog):
        print(f"{i:2}  {' '.join(map(str, ins))}")


listing(compile_re(Parser2("a(b|c)*d").parse()))


def char_ok(ins, c):
    op = ins[0]
    if op == "char":
        return c == ins[1]
    if op == "any":
        return True
    if op == "set":
        return (c in ins[1]) != ins[2]
    return False


# ----------------------------------------
# 6.3 一本ずつ試す：バックトラック

def backtrack(prog, w):
    """分かれ道を一本ずつ試す。(一致したか, 手数)"""
    steps = 0

    def run(pc, i):
        nonlocal steps
        while True:
            steps += 1
            ins = prog[pc]
            op = ins[0]
            if op == "match":
                return i == len(w)
            if op == "jmp":
                pc = ins[1]
            elif op == "split":
                if run(ins[1], i):
                    return True
                pc = ins[2]
            elif i < len(w) and char_ok(ins, w[i]):
                pc, i = pc + 1, i + 1
            else:
                return False

    return run(0, 0), steps


# ----------------------------------------
# 6.4 全部の道を同時に追う：トンプソンのシミュレーション

def simulate(prog, w):
    """生きている道を全部同時に進める"""
    steps = 0

    def add(S, pc, seen):
        """pc から jmp と split をたどって S に足す"""
        if pc in seen:
            return
        seen.add(pc)
        ins = prog[pc]
        if ins[0] == "jmp":
            add(S, ins[1], seen)
        elif ins[0] == "split":
            add(S, ins[1], seen)
            add(S, ins[2], seen)
        else:
            S.append(pc)

    S = []
    add(S, 0, set())
    for c in w:
        T, seen = [], set()
        for pc in S:
            steps += 1
            if char_ok(prog[pc], c):
                add(T, pc + 1, seen)
        S = T
    hit = any(prog[pc][0] == "match" for pc in S)
    return hit, steps     # (一致したか, 手数)


# ----------------------------------------
# 6.5 二つのエンジンを比べる

prog = compile_re(Parser2("(a+)+b").parse())
print(" n   バックトラック   同時に追う")
for n in [4, 8, 12, 16]:
    w = "a" * n
    _, b = backtrack(prog, w)
    _, s = simulate(prog, w)
    print(f"{n:2} {b:14,} {s:10,}")


import time

for n in [16, 18, 20, 22]:
    t = time.perf_counter()
    re.fullmatch("(a+)+b", "a" * n)
    ms = (time.perf_counter() - t) * 1000
    print(f"n={n}  {ms:8.1f} ミリ秒")


# ----------------------------------------
# 6.6 完成：小さな正規表現エンジン

class Regex:
    """ReDoS の起きない、小さな正規表現エンジン"""

    def __init__(self, src):
        tree = Parser2(src).parse()
        dots = ("star", ("any",))
        around = ("cat", dots, ("cat", tree, dots))
        self.full = compile_re(tree)
        self.anywhere = compile_re(around)

    def fullmatch(self, w):
        return simulate(self.full, w)[0]

    def search(self, w):
        return simulate(self.anywhere, w)[0]


import random

rng = random.Random(2026)
tests = ["[a-c]+x", "a.c", "(ab|cd)*e?", "[^ab]+",
         "x(a|b)*y", "\\.[a-z]+", "c[ab]?c"]
chars = "abcdex.y"
ok = 0
for src in tests:
    mine = Regex(src)
    for _ in range(2000):
        n = rng.randint(0, 8)
        w = "".join(rng.choice(chars)
                    for _ in range(n))
        ok += (mine.fullmatch(w)
               == bool(re.fullmatch(src, w)))
        ok += (mine.search(w)
               == bool(re.search(src, w)))
print(f"{ok:,} / {len(tests) * 4000:,}")


print(Regex("(a+)+b").fullmatch("a" * 100_000))


# ----------------------------------------
# 6.7 それでも、なぜバックトラックなのか

# ----------------------------------------
# 6.8 現場で ReDoS を防ぐ

import time


def timed(pat, w, f=re.search):
    """re の関数 f で pat を w に当てた時間（ミリ秒）"""
    t = time.perf_counter()
    f(pat, w)
    return (time.perf_counter() - t) * 1000


pat = r"\s+$"
for n in [5000, 10000, 20000]:
    w = "x" + " " * n + "x"
    print(f"n={n:5}  {timed(pat, w):7.1f} ミリ秒")


import sys

if sys.version_info >= (3, 11):     # 3.11 からの記法
    w = "a" * 24
    for pat in ["(a+)+b", "(?>a+)+b", "(a++)+b"]:
        t = timed(pat, w, re.fullmatch)
        print(f"{pat:9} {t:9.3f} ミリ秒")


# ============================================================
# 第7章　いちばん小さい機械
# ============================================================

# ----------------------------------------
# 7.1 無駄な状態

D = renumber(to_dfa(regex_nfa("(a|b)*abb")))
print("状態の数:", len(D.states()))
for (q, c), r in sorted(D.delta.items()):
    print(f"{q} -{c}-> {r}")
print("受理:", sorted(D.accept))


# ----------------------------------------
# 7.2 区別できる状態

def minimize(dfa):
    """ムーアの方法で、状態が最も少ない DFA を作る"""
    sigma = sorted(dfa.alphabet())
    full = complete(dfa, sigma)
    qs = full.states()
    group = {q: int(q in full.accept) for q in qs}
    while True:
        tag = {q: (group[q],)
               + tuple(group[full.delta[(q, c)]]
                       for c in sigma)
               for q in qs}
        kinds = sorted(set(tag.values()))
        names = {t: i for i, t in enumerate(kinds)}
        new = {q: names[tag[q]] for q in qs}
        if len(names) == len(set(group.values())):
            break
        group = new
    delta = {(group[q], c): group[full.delta[(q, c)]]
             for q in qs for c in sigma}
    acc = {group[q] for q in full.accept}
    # 捨て状態のグループは消して、行き先なしに戻す
    dead = {g for g in set(group.values())
            if g not in acc
            and all(delta[(g, c)] == g
                    for c in sigma)}
    delta = {k: v for k, v in delta.items()
             if k[0] not in dead and v not in dead}
    start = group[full.start]
    return renumber(DFA(delta, start, acc))


M = minimize(D)
print("状態の数:", len(M.states()))
for (q, c), r in sorted(M.delta.items()):
    print(f"{q} -{c}-> {r}")
print("受理:", sorted(M.accept))


def sizes(src):
    nfa = regex_nfa(src)
    dfa = to_dfa(nfa)
    mini = minimize(dfa)
    states = {q for (q, _) in nfa.delta}
    for S in nfa.delta.values():
        states |= S
    return (len(states), len(dfa.states()),
            len(mini.states()))


print(f"{'正規表現':12}  NFA  DFA  最小")
for src in ["(a|b)*abb", "(a*b*)*", "(ab|ba)*",
            "(a|b)*a(a|b)(a|b)", "(aa|aaa)*"]:
    n, d, m = sizes(src)
    print(f"{src:17} {n:4} {d:4} {m:5}")


# ----------------------------------------
# 7.3 マイヒル＝ネロードの定理

# ----------------------------------------
# 7.4 二つの正規表現が同じかを判定する

def difference(A, B):
    """A と B で答えが分かれる最短の文字列"""
    sigma = sorted(A.alphabet() | B.alphabet())
    start = (A.start, B.start)
    seen = {start: ""}
    queue = deque([start])
    while queue:
        p, q = queue.popleft()
        if (p in A.accept) != (q in B.accept):
            return seen[(p, q)]
        for c in sigma:
            nxt = (A.delta.get((p, c)),
                   B.delta.get((q, c)))
            if nxt not in seen:
                seen[nxt] = seen[(p, q)] + c
                queue.append(nxt)
    return None                 # 答えが分かれない


def compare(r, s):
    A = to_dfa(regex_nfa(r))
    B = to_dfa(regex_nfa(s))
    w = difference(A, B)
    if w is None:
        print(f"{r} = {s}")
    else:
        print(f"{r} ≠ {s}  例：{w or 'ε'}")


compare("(a|b)*", "(a*b*)*")
compare("(ab)*a", "a(ba)*")
compare("(a|b)*abb", "(a|b)*bb")
compare("a*b*", "(a|b)*")
compare("(aa|aaa)*", "(|aa+)")


# ============================================================
# 第8章　正規でない言語
# ============================================================

# ----------------------------------------
# 8.1 長い入力は、必ずループを通る

def pump(dfa, w):
    """同じ状態に戻った所で、w を x, y, z に分ける"""
    q, seen = dfa.start, {dfa.start: 0}
    for i, c in enumerate(w, 1):
        q = dfa.delta.get((q, c))
        if q in seen:
            j = seen[q]
            return w[:j], w[j:i], w[i:]
        seen[q] = i
    return None             # 同じ状態に戻らなかった


x, y, z = pump(mod3, "10010")
print(f"x={x!r} y={y!r} z={z!r}")
for i in range(4):
    v = x + y * i + z
    print(i, v, int(v, 2), mod3.accepts(v))


# ----------------------------------------
# 8.2 ポンピング補題

# ----------------------------------------
# 8.3 $a^n b^n$ は正規でない

def every_split_fails(w, p, lang):
    """|xy|≤p, |y|≥1 のどの分け方でも、
    ある i で x y^i z が lang から外れるか"""
    count = 0
    for j in range(p + 1):
        for k in range(j + 1, p + 1):
            x, y, z = w[:j], w[j:k], w[k:]
            count += 1
            vs = [x + y * i + z for i in range(4)]
            if all(lang(v) for v in vs):
                return False, count
    return True, count


for p in range(1, 9):
    w = "a" * p + "b" * p
    ok, n = every_split_fails(w, p, anbn)
    print(f"p={p}  分け方 {n:2} 通り  全部だめ: {ok}")


# ----------------------------------------
# 8.4 反例を見つける機械

def refute(dfa, lang, make):
    """dfa が lang を受理しない証拠の文字列を返す"""
    w = make(len(dfa.states()))
    if dfa.accepts(w) != lang(w):
        return w
    x, y, z = pump(dfa, w)
    for i in (0, 2):
        v = x + y * i + z
        if dfa.accepts(v) != lang(v):
            return v
    return None             # この lang には効かなかった


def make_anbn(k):
    return "a" * k + "b" * k


for src in ["(|ab|aabb|aaabbb)", "a*b*", "(ab)*",
            "(|a(|a(|ab)b)b)"]:
    D = minimize(to_dfa(regex_nfa(src)))
    w = refute(D, anbn, make_anbn)
    print(f"{src:17} {w:14} {D.accepts(w)!s:5}"
          f" {anbn(w)}")


# ----------------------------------------
# 8.5 括弧の対応と HTML

# ----------------------------------------
# 8.6 正規でない言語を書ける「正規表現」

back = re.compile(r"(a*)b\1")
print([w for w in strings("ab", 7)
       if back.fullmatch(w)])


tag = re.compile(r"<(\w+)>(.*?)</\1>")
for s in ["<b>太字</b>", "<b>太字</i>",
          "<b><i>斜体</i></b>"]:
    m = tag.fullmatch(s)
    print(s, "→", m.group(2) if m else None)


# ============================================================
# 第9章　文脈自由文法と構文木
# ============================================================

# ----------------------------------------
# 9.1 入れ子を作る文法

# 使うもの：第2章の generate
G_paren = [("S", "SS"), ("S", "(S)"), ("S", "()")]
print(*generate(G_paren, "S", 6))


# ----------------------------------------
# 9.2 構文木

# 使うもの：第2章の is_nt
from functools import cache

def parse_trees(rules, start, w):
    """w の構文木をすべて返す（ε 規則のない文法）"""

    @cache
    def sym(X, i, j):   # X から w[i:j] を作る木
        if not is_nt(X):
            return [X] if w[i:j] == X else []
        out = []
        for lhs, rhs in rules:
            if lhs == X:
                for kids in seq(rhs, i, j):
                    out.append((X, kids))
        return out

    @cache
    def seq(rhs, i, j): # 並び rhs から w[i:j]
        if rhs == "":
            return [()] if i == j else []
        out = []
        for k in range(i + 1, j - len(rhs) + 2):
            for t in sym(rhs[0], i, k):
                for rest in seq(rhs[1:], k, j):
                    out.append((t,) + rest)
        return out

    return sym(start, 0, len(w))


def show_tree(t, depth=0):
    """構文木を、字下げで描く"""
    if isinstance(t, str):
        print("  " * depth + t)
        return
    X, kids = t
    print("  " * depth + X)
    for k in kids:
        show_tree(k, depth + 1)

for t in parse_trees(G_paren, "S", "(())"):
    show_tree(t)


# ----------------------------------------
# 9.3 導出と構文木

def leftmost(t):
    """構文木から、最左導出の列を作る"""
    form, steps = [t], []
    while True:
        steps.append("".join(
            x if isinstance(x, str) else x[0]
            for x in form))
        for k, x in enumerate(form):
            if not isinstance(x, str):
                form[k:k + 1] = list(x[1])
                break
        else:
            return steps

# 使うもの：第2章の G_expr
t, = parse_trees(G_expr, "E", "n+n*n")
print(" ⇒ ".join(leftmost(t)[:5]))
print("⇒", " ⇒ ".join(leftmost(t)[5:]))


# ----------------------------------------
# 9.4 曖昧な文法

DIGITS = "0123456789"
G_amb = [("E", "E+E"), ("E", "E-E"), ("E", "E*E"),
         ("E", "(E)")] + [("E", d) for d in DIGITS]
print(len(parse_trees(G_amb, "E", "2+3*4")))


def evaluate(t):
    """構文木の表す式の値を計算する"""
    if isinstance(t, str):
        return int(t)
    X, kids = t
    if len(kids) == 1:
        return evaluate(kids[0])
    if kids[0] == "(":
        return evaluate(kids[1])
    a, op, b = kids
    x, y = evaluate(a), evaluate(b)
    return {"+": x + y, "-": x - y, "*": x * y}[op]

def grouped(t):
    """演算ごとに [ ] でくくった文字列にする"""
    if isinstance(t, str):
        return t
    X, kids = t
    s = "".join(grouped(k) for k in kids)
    sub = [k for k in kids if not isinstance(k, str)]
    if len(kids) > 1 and sub and kids[0] != "(":
        return f"[{s}]"
    return s

for w in ["2+3*4", "8-4-2"]:
    for t in parse_trees(G_amb, "E", w):
        print(w, grouped(t), "=", evaluate(t))


for n in range(1, 8):
    w = "+".join("1" * n)
    print(n, len(parse_trees(G_amb, "E", w)))


def ambiguous(rules, start, n):
    """長さ n 以下で、構文木が 2 本以上ある文字列"""
    return [w for w in generate(rules, start, n)
            if len(parse_trees(rules, start, w)) > 1]

print(ambiguous(G_paren, "S", 6))


# ----------------------------------------
# 9.5 優先順位と結合を文法に書く

def calc(digits):
    """電卓の文法。digits は使う数字"""
    return [("E", "E+T"), ("E", "E-T"), ("E", "T"),
            ("T", "T*F"), ("T", "F"),
            ("F", "(E)")] + [("F", d) for d in digits]

G_calc = calc(DIGITS)
exprs = ["2+3*4", "8-4-2", "(8-4)-2",
         "8-(4-2)", "2*(3+4)"]
for w in exprs:
    ts = parse_trees(G_calc, "E", w)
    v = evaluate(ts[0])
    print(f"{w:8} 木 {len(ts)} 本  値 {v}")


for name, G in [("G_amb", G_amb), ("G_calc", G_calc)]:
    small = [r for r in G
             if r[1] not in DIGITS or r[1] == "1"]
    ws = generate(small, "E", 7)
    amb = ambiguous(small, "E", 7)
    n, m = len(ws), len(amb)
    print(f"{name:6} 式 {n} 個  曖昧 {m} 個")


# ----------------------------------------
# 9.6 ぶら下がり else

G_if = [("S", "iS"), ("S", "iSeS"), ("S", "a")]
for t in parse_trees(G_if, "S", "iiaea"):
    print(grouped(t))


# ============================================================
# 第10章　プッシュダウンオートマトン
# ============================================================

# ----------------------------------------
# 10.1 スタックで括弧を数える

PAIR = {")": "(", "]": "[", "}": "{"}


def balanced(w):
    """括弧の対応が取れているか（スタックで調べる）"""
    stack = []
    for c in w:
        if c in "([{":
            stack.append(c)
        elif not stack or stack.pop() != PAIR[c]:
            return False
    return not stack


for w in ["([]{()})", "([)]", "(()", "{[]}()"]:
    print(f"{w:9} {balanced(w)}")


# ----------------------------------------
# 10.2 PDA の定義

# ----------------------------------------
# 10.3 PDA を Python で書く

from collections import deque


class PDA:
    """プッシュダウンオートマトン"""

    def __init__(self, delta, start, accept):
        # {(状態, 文字, 取る記号): {(次の状態, 積む列)}}
        self.delta = delta
        self.start = start
        self.accept = set(accept)

    def moves(self, q, c, st):
        """状態 q・スタック st で、c を読む動き"""
        for X in {"", st[:1]}:
            for r, push in self.delta.get(
                    (q, c, X), ()):
                yield r, push + st[len(X):]


# 上書き：上の PDA を受け継いで run を足す
class PDA(PDA):
    def run(self, w):
        """受理に至る様相の列を返す。なければ None"""
        first = (self.start, 0, "")
        back = {first: None}
        queue = deque([first])
        while queue:
            conf = queue.popleft()
            q, i, st = conf
            if i == len(w) and q in self.accept:
                path = []
                while conf:
                    path.append(conf)
                    conf = back[conf]
                return path[::-1]
            nexts = [(r, i, s) for r, s
                     in self.moves(q, "", st)]
            if i < len(w):
                nexts += [(r, i + 1, s) for r, s
                          in self.moves(q, w[i], st)]
            for nxt in nexts:
                r, j, s = nxt
                if len(s) > len(w) - j + 2:
                    continue        # 見込みのない道
                if nxt not in back:
                    back[nxt] = conf
                    queue.append(nxt)
        return None

    def accepts(self, w):
        return self.run(w) is not None


def show_run(pda, w):
    """受理までの様相を 1 行ずつ表示する"""
    path = pda.run(w)
    if path is None:
        print("受理しない")
        return
    for q, i, st in path:
        read, rest = w[:i] or "ε", st or "ε"
        print(f"{q}  読んだ {read:7} スタック {rest}")


P_anbn = PDA({
    ("q0", "", ""): {("q1", "$")},
    ("q1", "a", ""): {("q1", "A")},
    ("q1", "b", "A"): {("q2", "")},
    ("q2", "b", "A"): {("q2", "")},
    ("q1", "", "$"): {("q3", "")},
    ("q2", "", "$"): {("q3", "")},
}, "q0", {"q3"})
show_run(P_anbn, "aaabbb")


# 使うもの：第1章の strings と anbn
ws = strings({"a", "b"}, 10)
same = all(P_anbn.accepts(w) == anbn(w) for w in ws)
print(len(ws), "個を比べた:", same)


# ----------------------------------------
# 10.4 括弧の PDA

OPEN, CLOSE = "([{", ")]}"
d = {("q0", "", ""): {("q1", "$")},
     ("q1", "", "$"): {("q2", "")}}
for o, c in zip(OPEN, CLOSE):
    d[("q1", o, "")] = {("q1", o)}
    d[("q1", c, o)] = {("q1", "")}
P_br = PDA(d, "q0", {"q2"})

for w in ["([]{()})", "([)]", "(()", "{[]}()"]:
    print(f"{w:9} {P_br.accepts(w)}")


# ----------------------------------------
# 10.5 真ん中を当てる：非決定性

d = {("q0", "", ""): {("q1", "$")},
     ("q1", "", ""): {("q2", "")},  # 真ん中と賭ける
     ("q2", "", "$"): {("q3", "")}}
for c in "ab":
    d[("q1", c, "")] = {("q1", c)}  # 前半：積む
    d[("q2", c, c)] = {("q2", "")}  # 後半：照合
P_pal = PDA(d, "q0", {"q3"})


def even_pal(w):
    return len(w) % 2 == 0 and w == w[::-1]


same = all(P_pal.accepts(w) == even_pal(w)
           for w in ws)
print(len(ws), "個を比べた:", same)
show_run(P_pal, "abba")


# ----------------------------------------
# 10.6 文法から PDA を作る

# 使うもの：第2章の is_nt
def grammar_to_pda(rules, start):
    """文法と同じ言語を受理する PDA を作る"""
    d = {("p", "", ""): {("q", start + "$")},
         ("q", "", "$"): {("f", "")}}
    for lhs, rhs in rules:
        key = ("q", "", lhs)
        d.setdefault(key, set()).add(("q", rhs))
    for _, rhs in rules:
        for c in rhs:
            if not is_nt(c):
                d[("q", c, c)] = {("q", "")}
    return PDA(d, "p", {"f"})


# 使うもの：第9章の G_calc
P_calc = grammar_to_pda(G_calc, "E")
show_run(P_calc, "1+2")


for G, S, sigma, n in [(G_paren, "S", "()", 10),
                       (calc("1"), "E", "1+-*()", 6)]:
    P = grammar_to_pda(G, S)
    made = set(generate(G, S, n))
    ws = strings(set(sigma), n)
    same = all(P.accepts(w) == (w in made)
               for w in ws)
    print(f"{len(ws)} 個を比べた（文法で作れるのは "
          f"{len(made)} 個）: {same}")


# ----------------------------------------
# 10.7 PDA から文法へ、そして決定性

# 使うもの：10.4 節の OPEN・CLOSE・P_br、第1章の strings
d = {("q1", "", "$"): {("q0", "")}}
for o, c in zip(OPEN, CLOSE):
    d[("q0", o, "")] = {("q1", o + "$")}
    for x in OPEN:      # 上の x を取って積み直す
        d[("q1", o, x)] = {("q1", o + x)}
    d[("q1", c, o)] = {("q1", "")}
P_br_det = PDA(d, "q0", {"q0"})

ws = strings(set("()[]"), 8)
print(all(P_br_det.accepts(w) == P_br.accepts(w)
          for w in ws))


# ============================================================
# 第11章　構文解析器を作る
# ============================================================

# ----------------------------------------
# 11.1 文法を関数に写す：再帰下降

class Calc:
    """電卓の式を、再帰下降で読んで計算する"""

    def __init__(self, src):
        self.s, self.i = src.replace(" ", ""), 0

    def peek(self):
        if self.i < len(self.s):
            return self.s[self.i]
        return None

    def eat(self, c):
        if self.peek() != c:
            msg = f"{self.i} 文字目に {c} が要る"
            raise SyntaxError(msg)
        self.i += 1

    def parse(self):
        v = self.expr()
        if self.peek() is not None:
            raise SyntaxError(f"{self.i} 文字目が余分")
        return v


class Calc(Calc):     # 続き：上の枠の下に貼る

    def expr(self):             # E → T (('+'|'-') T)*
        v = self.term()
        while self.peek() in ("+", "-"):
            op = self.peek()
            self.eat(op)
            t = self.term()
            v = v + t if op == "+" else v - t
        return v

    def term(self):             # T → F ('*' F)*
        v = self.factor()
        while self.peek() == "*":
            self.eat("*")
            v *= self.factor()
        return v

    def factor(self):           # F → '(' E ')' | 数
        if self.peek() == "(":
            self.eat("(")
            v = self.expr()
            self.eat(")")
            return v
        j = self.i
        while (self.i < len(self.s)
               and self.s[self.i].isdigit()):
            self.i += 1
        if j == self.i:
            msg = f"{self.i} 文字目に数が要る"
            raise SyntaxError(msg)
        return int(self.s[j:self.i])


for src in ["2+3*4", "8-4-2", "2*(3+4)", "12*(30-4)",
            "2+*3"]:
    try:
        print(src, "=", Calc(src).parse())
    except SyntaxError as e:
        print(src, "→", e)


# ----------------------------------------
# 11.2 JSON を読む

import re

NUM = re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?"
                 r"([eE][+-]?[0-9]+)?")
ESC = {'"': '"', "\\": "\\", "/": "/", "b": "\b",
       "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
HEX4 = re.compile(r"[0-9a-fA-F]{4}")


def pair_up(t):
    """2 つの \\u で書いた 1 文字（サロゲートペア）を
    まとめる。𠮷 は \\ud842\\udfb7 と書かれる"""
    return t.encode("utf-16", "surrogatepass").decode(
        "utf-16", "surrogatepass")


class JSONReader:
    """JSON を再帰下降で読んで、Python の値にする"""

    def __init__(self, src):
        self.s, self.i = src, 0

    def peek(self):
        """空白を飛ばして、次の 1 文字を見る"""
        while (self.i < len(self.s)
               and self.s[self.i] in " \t\n\r"):
            self.i += 1
        if self.i < len(self.s):
            return self.s[self.i]
        return None

    def error(self, msg):
        """何行目の何文字目か（1 から数える）を添える"""
        line = self.s.count("\n", 0, self.i) + 1
        col = self.i - self.s.rfind("\n", 0, self.i)
        where = f"{line} 行 {col} 文字目"
        return SyntaxError(f"{where}：{msg}")

    def eat(self, c):
        if self.peek() != c:
            raise self.error(f"{c} が要る")
        self.i += 1

    def parse(self):
        v = self.value()
        if self.peek() is not None:
            raise self.error("余分な文字")
        return v


# 上書き：上の JSONReader を受け継いで本体を足す
class JSONReader(JSONReader):
    def value(self):
        c = self.peek()
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c == '"':
            return self.string()
        words = [("true", True), ("false", False),
                 ("null", None)]
        for word, v in words:
            if self.s.startswith(word, self.i):
                self.i += len(word)
                return v
        return self.number()

    def obj(self):              # { "キー": 値, ... }
        self.eat("{")
        out = {}
        if self.peek() == "}":
            self.eat("}")
            return out
        while True:
            k = self.string()
            self.eat(":")
            out[k] = self.value()
            if self.peek() == "}":
                self.eat("}")
                return out
            self.eat(",")


# 上書き：JSONReader を受け継いで arr を足す
class JSONReader(JSONReader):
    def arr(self):              # [ 値, ... ]
        self.eat("[")
        out = []
        if self.peek() == "]":
            self.eat("]")
            return out
        while True:
            out.append(self.value())
            if self.peek() == "]":
                self.eat("]")
                return out
            self.eat(",")


# 上書き：上の JSONReader を受け継いで文字列と数を足す
class JSONReader(JSONReader):
    def string(self):           # "…"（\u3042 も読む）
        self.eat('"')
        out = []
        while self.i < len(self.s):
            c = self.s[self.i]
            self.i += 1
            if c == '"':
                return pair_up("".join(out))
            if c < " ":
                self.i -= 1
                raise self.error("生の改行・制御文字")
            if c != "\\":
                out.append(c)
                continue
            e = self.s[self.i:self.i + 1]
            self.i += 1
            if e == "u":
                out.append(self.hex4())
            elif e in ESC:
                out.append(ESC[e])
            else:
                self.i -= 1
                raise self.error("\\ の後が変")
        raise self.error("文字列が閉じていない")


# 上書き：JSONReader を受け継いで hex4 と number を足す
class JSONReader(JSONReader):
    def hex4(self):             # \u の後の 16 進 4 桁
        h = self.s[self.i:self.i + 4]
        if not HEX4.fullmatch(h):
            raise self.error("\\u の後は 16 進 4 桁")
        self.i += 4
        return chr(int(h, 16))

    def number(self):           # -12.5e3 など
        m = NUM.match(self.s, self.i)
        if not m:
            raise self.error("値が要る")
        self.i = m.end()
        t = m.group()
        if any(c in t for c in ".eE"):
            return float(t)
        return int(t)


src = '''{"name": "オートマトン",
 "pages": [1, 2.5, -3e2], "ok": true,
 "memo": null, "esc": "a\\n\\u3042"}'''
for k, v in JSONReader(src).parse().items():
    print(f"{k:5} {v!r}")


import json
import random


def random_value(rng, depth=0):
    """ランダムな JSON の値（Python の値）を作る"""
    kinds = ["int", "float", "str", "bool", "null"]
    if depth < 3:
        kinds += ["list", "dict"]
    k = rng.choice(kinds)
    if k == "int":
        return rng.randint(-1000, 1000)
    if k == "float":
        return rng.uniform(-1e6, 1e6)
    if k == "str":
        n = rng.randint(0, 5)
        return "".join(rng.choice('ab"\\\n あ𠮷')
                       for _ in range(n))
    if k == "bool":
        return rng.random() < 0.5
    if k == "null":
        return None
    n = rng.randint(0, 3)
    if k == "list":
        return [random_value(rng, depth + 1)
                for _ in range(n)]
    return {f"k{j}": random_value(rng, depth + 1)
            for j in range(n)}


# 使うもの：上の random_value
rng = random.Random(1)
ok = 0
for _ in range(1000):
    v = random_value(rng)
    asc = rng.random() < 0.5
    text = json.dumps(v, ensure_ascii=asc,
                      indent=rng.choice([None, 2]))
    ok += JSONReader(text).parse() == json.loads(text)
print(ok, "/ 1000")

bads = ['[1, 2', '{"a" 1}', '[1,]', '"abc',
        '"\\u12"', '[1,\n 2,,]', '"a\nb"']
for bad in bads:
    try:
        JSONReader(bad).parse()
        print(repr(bad), "読めてしまった")
    except SyntaxError as e:
        print(f"{bad!r:13} → {e}")


# ----------------------------------------
# 11.3 どんな文法でも読みたい：チョムスキー標準形

# 使うもの：第2章の is_nt
import itertools
import string


def nullable(R):
    """空文字列を作れる非終端記号の集合"""
    null = set()
    while True:
        new = {l for l, r in R
               if all(c in null for c in r)}
        if new <= null:
            return null
        null |= new


def remove_eps(R, null):
    """手順 1：消去可能な記号を、残す版と消す版に"""
    R2 = set()
    for l, r in R:
        opts = [(c, "") if c in null else (c,)
                for c in r]
        for p in itertools.product(*opts):
            if "".join(p):
                R2.add((l, "".join(p)))
    return R2


# 使うもの：第2章の is_nt
def is_unit(r):
    return len(r) == 1 and is_nt(r)


def remove_units(R):
    """手順 2：A → B を、B のほかの規則で置き換える"""
    def reach(A):
        seen, todo = {A}, [A]
        while todo:
            X = todo.pop()
            for l, r in R:
                if l == X and is_unit(r) \
                        and r not in seen:
                    seen.add(r)
                    todo.append(r)
        return seen

    return {(A, r) for A in {l for l, _ in R}
            for B in reach(A)
            for l, r in R
            if l == B and not is_unit(r)}


# 使うもの：第2章の is_nt
def name_terminals(R, fresh):
    """手順 3：長い右辺の終端記号 a を X_a に"""
    name, R4 = {}, set()
    for l, r in sorted(R):
        if len(r) >= 2:
            for c in r:
                if not is_nt(c) and c not in name:
                    name[c] = next(fresh)
                    R4.add((name[c], c))
            r = "".join(name.get(c, c) for c in r)
        R4.add((l, r))
    return R4


def split_pairs(R, fresh):
    """手順 4：A → BCD を A → BY, Y → CD に分ける"""
    pair, R5 = {}, set()
    for l, r in sorted(R):
        while len(r) > 2:
            if r[1:] not in pair:
                pair[r[1:]] = next(fresh)
            R5.add((l, r[0] + pair[r[1:]]))
            l, r = pair[r[1:]], r[1:]
        R5.add((l, r))
    return R5


# 使うもの：上の 4 つの手順の関数
def to_cnf(rules, start):
    """チョムスキー標準形に直す。(規則, 開始記号) を返す"""
    used = {c for l, r in rules for c in l + r}
    used.add(start)
    fresh = (c for c in string.ascii_uppercase
             + "ΓΔΘΛΞΠΣΦΨΩ" if c not in used)
    S0 = next(fresh)
    R = {(S0, start)} | set(rules)
    null = nullable(R)
    R = remove_units(remove_eps(R, null))
    R = split_pairs(name_terminals(R, fresh), fresh)
    if S0 in null:
        R.add((S0, ""))
    return sorted(R), S0


# 使うもの：第2章の G_anbn
R, S = to_cnf(G_anbn, "S")
print("開始記号:", S)
for l, r in R:
    print(f"  {l} → {r or 'ε'}")


P_cnf = grammar_to_pda(R, S)
print([w for w in strings("ab", 4)
       if P_cnf.accepts(w)])


# ----------------------------------------
# 11.4 表を埋める：CYK 法

def cyk(rules, start, w):
    """チョムスキー標準形の文法で、w を作れるか"""
    n = len(w)
    if n == 0:
        return (start, "") in rules
    T = {}      # T[i, j] = w[i:j] を作れる記号の集合
    for i, c in enumerate(w):
        T[i, i + 1] = {l for l, r in rules if r == c}
    for size in range(2, n + 1):
        for i in range(n - size + 1):
            j = i + size
            T[i, j] = set()
            for l, r in rules:
                if len(r) != 2:
                    continue
                B, C = r
                for k in range(i + 1, j):
                    if B in T[i, k] and C in T[k, j]:
                        T[i, j].add(l)
    return start in T[0, n]


tests = [(G_anbn, "S", "ab", 10),
         (G_paren, "S", "()", 10),
         (calc("1"), "E", "1+-*()", 6)]
for G, S0, sigma, n in tests:
    R, S = to_cnf(G, S0)
    made = set(generate(G, S0, n))
    ws = strings(set(sigma), n)
    same = all(cyk(R, S, w) == (w in made)
               for w in ws)
    k = len(R)
    print(f"規則 {k:2} 本  {len(ws)} 個を比べた: {same}")


# ============================================================
# 第12章　文脈自由でない言語
# ============================================================

# ----------------------------------------
# 12.1 構文木の中の繰り返し

def spans(t, i=0):
    """部分木ごとに (記号, 始まり, 終わり) を集める"""
    if isinstance(t, str):
        return [], i + 1
    out, j = [], i
    for k in t[1]:
        sub, j = spans(k, j)
        out += sub
    return out + [(t[0], i, j)], j


def split5(t, w):
    """同じ記号が上下に重なる所で、w を 5 つに分ける"""
    nodes, _ = spans(t)
    best = None
    for X, i, j in nodes:
        for Y, k, l in nodes:
            inside = (i <= k and l <= j
                      and (i, j) != (k, l))
            if X != Y or not inside:
                continue
            key = (k == i or l == j, j - i)
            if best is None or key < best[0]:
                best = (key, i, j, k, l)
    _, i, j, k, l = best
    return w[:i], w[i:k], w[k:l], w[l:j], w[j:]


# 使うもの：第9章の parse_trees と G_calc
G_anbn1 = [("S", "aSb"), ("S", "ab")]
for G, S, w in [(G_anbn1, "S", "aaabbb"),
                (G_calc, "E", "2*(3+4)")]:
    t = parse_trees(G, S, w)[0]
    u, v, x, y, z = split5(t, w)
    print(f"u={u!r} v={v!r} x={x!r} y={y!r} z={z!r}")
    for i in range(4):
        s = u + v * i + x + y * i + z
        ok = len(parse_trees(G, S, s)) > 0
        print(" ", i, s, ok)


# ----------------------------------------
# 12.2 文脈自由言語のポンピング補題

# ----------------------------------------
# 12.3 $a^n b^n c^n$ は文脈自由でない

def anbncn(w):
    n = len(w) // 3
    return w == "a" * n + "b" * n + "c" * n


def every_split_fails5(w, p, lang):
    """|vxy|≤p, |vy|≥1 のどの分け方でも、
    ある i で u v^i x y^i z が lang から外れるか"""
    count = 0
    for a in range(len(w) + 1):
        top = min(a + p, len(w))
        for b in range(a, top + 1):
            for c in range(b, top + 1):
                for d in range(c, top + 1):
                    if a == b and c == d:
                        continue        # v も y も空
                    u, v, x = w[:a], w[a:b], w[b:c]
                    y, z = w[c:d], w[d:]
                    count += 1
                    vs = [u + v * i + x + y * i + z
                          for i in range(4)]
                    if all(lang(s) for s in vs):
                        return False, count
    return True, count


for p in range(1, 7):
    w = "a" * p + "b" * p + "c" * p
    ok, n = every_split_fails5(w, p, anbncn)
    print(f"p={p}  分け方 {n:4} 通り  全部だめ: {ok}")


# ----------------------------------------
# 12.4 「宣言してから使う」

def copy_lang(w):
    x, sep, y = w.partition("#")
    return sep == "#" and x == y


for p in range(1, 6):
    h = "a" * p + "b" * p
    w = h + "#" + h
    ok, n = every_split_fails5(w, p, copy_lang)
    print(f"p={p}  分け方 {n:3} 通り  全部だめ: {ok}")


# ----------------------------------------
# 12.5 共通部分は閉じていない

G1 = [("S", "Sc"), ("S", "A"),
      ("A", "aAb"), ("A", "")]      # a^n b^n c^m
G2 = [("S", "aS"), ("S", "B"),
      ("B", "bBc"), ("B", "")]      # a^m b^n c^n
L1 = set(generate(G1, "S", 9))
L2 = set(generate(G2, "S", 9))
both = sorted(L1 & L2, key=len)
print(len(L1), len(L2), [w or "ε" for w in both])


# ============================================================
# 第13章　文脈依存文法と線形有界オートマトン
# ============================================================

# ----------------------------------------
# 13.1 文脈依存文法をもう一度

# 使うもの：第2章の G_abc
for l, r in G_abc:
    print(f"{l:2} → {r}")


def cs_member(rules, start, w):
    """非縮小文法で w を作れるか（必ず答えが出る）"""
    if w == "":
        return (start, "") in rules
    seen, todo = {start}, [start]
    while todo:
        form = todo.pop()
        if form == w:
            return True
        for lhs, rhs in rules:
            i = form.find(lhs)
            while i >= 0:
                j = i + len(lhs)
                new = form[:i] + rhs + form[j:]
                short = len(new) <= len(w)
                if short and new not in seen:
                    seen.add(new)
                    todo.append(new)
                i = form.find(lhs, i + 1)
    return False


# 使うもの：第12章の anbncn
ws = strings({"a", "b", "c"}, 7)
same = all(cs_member(G_abc, "S", w)
           == (anbncn(w) and w != "") for w in ws)
print(len(ws), "個を比べた:", same)


# ----------------------------------------
# 13.2 非縮小文法を文脈依存文法に書き直す

def is_cs_rule(l, r):
    """l → r が αAβ → αγβ（γ は空でない）の形か"""
    for i, A in enumerate(l):
        a, b = l[:i], l[i + 1:]
        if (is_nt(A) and r.startswith(a)
                and r.endswith(b)
                and len(r) > len(a) + len(b)):
            return True
    return False


print([(l, r) for l, r in G_abc
       if not is_cs_rule(l, r)])


# 使うもの：第11章の import string
def to_csg(rules):
    """非縮小文法を、文脈依存文法の形に直す"""
    used = {c for l, r in rules for c in l + r}
    fresh = (c for c in string.ascii_uppercase
             + "ΓΔΘΛΞΠΣΦΨΩ" if c not in used)
    # 形の合わない規則の左辺にある終端記号 a は、
    # すべての規則で X_a に置き換え、X_a → a を足す
    bad = sorted({c for l, r in rules
                  if r and not is_cs_rule(l, r)
                  for c in l if not is_nt(c)})
    name = {c: next(fresh) for c in bad}
    out = [(name[c], c) for c in bad]
    for l, r in rules:
        l = "".join(name.get(c, c) for c in l)
        r = "".join(name.get(c, c) for c in r)
        if r == "" or is_cs_rule(l, r):
            out.append((l, r))
            continue
        Z = [next(fresh) for _ in l]
        m = len(l)
        for k in range(m):          # l[k] を Z_k に
            a, b = "".join(Z[:k]), l[k + 1:]
            out.append((a + l[k] + b, a + Z[k] + b))
        for k in range(m):          # Z_k を r[k] に
            a, b = r[:k], "".join(Z[k + 1:])
            new = r[k:] if k == m - 1 else r[k]
            out.append((a + Z[k] + b, a + new + b))
    return out


G_abc_cs = to_csg(G_abc)
for l, r in G_abc_cs:
    if (l, r) not in G_abc:
        print(f"{l:2} → {r}")
print(all(is_cs_rule(l, r) for l, r in G_abc_cs))
same = all(cs_member(G_abc_cs, "S", w)
           == cs_member(G_abc, "S", w) for w in ws)
print("同じ言語:", same)


# ----------------------------------------
# 13.3 線形有界オートマトン

class LBA:
    """決定性の線形有界オートマトン"""

    def __init__(self, delta, start, accept):
        # {(状態, 記号): (次の状態, 書く記号, 動き)}
        self.delta = delta
        self.start = start
        self.accept = accept

    def run(self, w, show=False):
        """受理なら True、拒否なら False を返す"""
        tape = ["<"] + list(w) + [">"]
        q, h, seen = self.start, 1, set()
        while q != self.accept:
            conf = (q, h, "".join(tape))
            if conf in seen:
                return False        # 同じ様相に戻った
            seen.add(conf)
            if show and q == self.start:
                print("".join(tape))
            key = (q, tape[h])
            if key not in self.delta:
                return False        # 動きが決まっていない
            q, tape[h], move = self.delta[key]
            if tape[0] != "<" or tape[-1] != ">":
                return False    # 印を書き換えた
            h += 1 if move == "R" else -1
            if not 0 <= h < len(tape):
                return False    # < か > を越えた
        return True


d = {}


def rule(q, syms, r, write, move):
    """syms のどの記号を読んでも、同じ動きをする"""
    for s in syms:
        d[(q, s)] = (r, write or s, move)


rule("q0", "X", "q0", None, "R")    # 印の a を飛ばす
rule("q0", "a", "q1", "X", "R")     # a に印
rule("q0", "Y", "q4", None, "R")    # a が残っていない
rule("q0", ">", "acc", None, "L")   # 空の入力
rule("q1", "aY", "q1", None, "R")
rule("q1", "b", "q2", "Y", "R")     # b に印
rule("q2", "bZ", "q2", None, "R")
rule("q2", "c", "q3", "Z", "L")     # c に印
rule("q3", "abYZ", "q3", None, "L")
rule("q3", "X", "q0", None, "R")    # 左へ戻った
rule("q4", "Y", "q4", None, "R")
rule("q4", "Z", "q5", None, "R")
rule("q5", "Z", "q5", None, "R")
rule("q5", ">", "acc", None, "L")   # 全部そろった
M_abc = LBA(d, "q0", "acc")

print(M_abc.run("aabbcc", show=True))


ws = strings({"a", "b", "c"}, 9)
same = all(M_abc.run(w) == anbncn(w) for w in ws)
print(len(ws), "個を比べた:", same)


# ============================================================
# 第14章　チューリングマシン
# ============================================================

# ----------------------------------------
# 14.1 テープの上限を外す

# ----------------------------------------
# 14.2 チューリングマシンを Python で書く

class TM:
    """決定性のチューリングマシン（テープは左右に無限）"""

    def __init__(self, delta, start, accept,
                 blank="_"):
        # {(状態, 記号): (次の状態, 書く記号, "L"/"R")}
        self.delta = delta
        self.start = start
        self.accept = accept
        self.blank = blank

    def picture(self, tape, h=None):
        """テープの中身。h のマスを [ ] で囲む"""
        keys = [k for k, s in tape.items()
                if s != self.blank]
        if h is not None:
            keys.append(h)
        if not keys:
            return ""
        out = ""
        for k in range(min(keys), max(keys) + 1):
            s = tape.get(k, self.blank)
            out += f"[{s}]" if k == h else s
        return out


# 上書き：上の TM を受け継いで run を足す
class TM(TM):
    def run(self, w, head=0, limit=100000,
            show=False):
        """(答え, テープ, 歩数) を返す。答えは
        True（受理）・False（拒否）・None（打ち切り）"""
        tape = dict(enumerate(w))
        q, h = self.start, head
        for steps in range(limit + 1):
            if show:
                pic = self.picture(tape, h)
                print(f"{q:4} {pic}")
            if q == self.accept:
                return True, self.picture(tape), steps
            key = (q, tape.get(h, self.blank))
            if key not in self.delta:
                return (False, self.picture(tape),
                        steps)
            q, tape[h], move = self.delta[key]
            h += 1 if move == "R" else -1
        return None, self.picture(tape), limit


def table(rows):
    """(状態, 記号たち, 次の状態, 書く記号, 動き) の
    行の並びから、動きの表を作る"""
    d = {}
    for q, syms, r, write, move in rows:
        for s in syms:
            d[(q, s)] = (r, write or s, move)
    return d


# ----------------------------------------
# 14.3 2 進数に 1 を足す

INC = TM(table([
    ("q0", "01", "q0", None, "R"),   # 右端へ
    ("q0", "_", "q1", None, "L"),
    ("q1", "1", "q1", "0", "L"),     # 繰り上がり
    ("q1", "0_", "ok", "1", "L"),    # 1 を書いて終わり
]), "q0", "ok")

print(INC.run("1011", show=True))
for w in ["0", "111", "10011"]:
    print(w, INC.run(w))


# ----------------------------------------
# 14.4 足し算とコピー

ADD = TM(table([
    ("q0", "1", "q0", None, "R"),
    ("q0", "+", "q1", "1", "R"),     # + を 1 に
    ("q1", "1", "q1", None, "R"),
    ("q1", "_", "q2", None, "L"),
    ("q2", "1", "ok", "_", "L"),     # 右端の 1 を消す
]), "q0", "ok")

for w in ["111+11", "1+1", "+", "1111+"]:
    print(f"{w:7}", ADD.run(w))


COPY = TM(table([
    ("s", "ab", "s", None, "R"),
    ("s", "_", "home", "#", "L"),     # 右端に #
    ("home", "ab", "home", None, "L"),
    ("home", "_", "find", None, "R"),
    ("find", "AB", "find", None, "R"),
    ("find", "a", "ca", "A", "R"),    # a に印
    ("find", "b", "cb", "B", "R"),    # b に印
    ("find", "#", "fix", None, "L"),  # 全部写した
    ("ca", "ab#", "ca", None, "R"),
    ("ca", "_", "back", "a", "L"),    # a を書き写す
    ("cb", "ab#", "cb", None, "R"),
    ("cb", "_", "back", "b", "L"),    # b を書き写す
    ("back", "ab#", "back", None, "L"),
    ("back", "AB", "find", None, "R"),
    ("fix", "A", "fix", "a", "L"),    # 印を戻す
    ("fix", "B", "fix", "b", "L"),
    ("fix", "_", "ok", None, "R"),
]), "s", "ok")

for w in ["", "a", "abb", "abab"]:
    print(f"{w or 'ε':5}", COPY.run(w))
for n in [4, 8, 16, 32]:
    print(f"a × {n:2}  歩数 {COPY.run('a' * n)[2]}")


# ----------------------------------------
# 14.5 $a^n b^n c^n$ をもう一度

# 使うもの：第13章の M_abc と第12章の anbncn
T_abc = TM(M_abc.delta, "q0", "acc")
print(T_abc.run("<aabbcc>", head=1))
ws = strings({"a", "b", "c"}, 7)
same = all(T_abc.run("<" + w + ">", head=1)[0]
           == anbncn(w) for w in ws)
print(len(ws), "個を比べた:", same)


# ----------------------------------------
# 14.6 止まらない機械

LOOP = TM(table([
    ("q0", "_", "q0", None, "R"),
]), "q0", "ok")
print(LOOP.run("", limit=1000))


# ============================================================
# 第15章　解けない問題
# ============================================================

# ----------------------------------------
# 15.1 機械を文字列にする

def encode(tm):
    """チューリングマシンを 1 本の文字列にする"""
    rows = [f"{q},{ord(s)},{r},{ord(w)},{m}"
            for (q, s), (r, w, m)
            in sorted(tm.delta.items())]
    head = f"{tm.start},{tm.accept},{ord(tm.blank)}"
    return head + "|" + ";".join(rows)


def decode(code):
    """encode の逆。文字列からチューリングマシンを作る"""
    head, body = code.split("|")
    start, accept, blank = head.split(",")
    delta = {}
    for row in body.split(";") if body else []:
        q, s, r, w, m = row.split(",")
        delta[(q, chr(int(s)))] = (r, chr(int(w)), m)
    return TM(delta, start, accept, chr(int(blank)))


# 使うもの：第14章の INC
code = encode(INC)
print(len(code), "文字")
print(code.replace(";", ";\n"))


# ----------------------------------------
# 15.2 万能チューリングマシン

def utm(code, w, limit=100000):
    """符号 code の機械を、入力 w で動かす"""
    return decode(code).run(w, limit=limit)


print(utm(encode(INC), "1011"))
print(utm(encode(COPY), "abb"))


# ----------------------------------------
# 15.3 停止問題は判定できない

ALPHA = string.ascii_letters + string.digits + ",;|"
ANY = ALPHA + "_"
LOOP_ALL = TM(table([
    ("q0", ANY, "q0", None, "R"),
]), "q0", "ok")
HALT_ALL = TM({}, "ok", "ok")
EVEN = TM(table([
    ("e", ALPHA, "o", None, "R"),       # 偶数個読んだ
    ("o", ALPHA, "e", None, "R"),       # 奇数個読んだ
    ("e", "_", "ok", None, "R"),
    ("o", "_", "spin", None, "R"),
    ("spin", "_", "spin", None, "R"),   # 止まらない
]), "e", "ok")
NO_L = ALPHA.replace("L", "")
HAS_L = TM(table([
    ("q0", NO_L, "q0", None, "R"),
    ("q0", "L", "ok", None, "R"),
    ("q0", "_", "spin", None, "R"),
    ("spin", "_", "spin", None, "R"),
]), "q0", "ok")

machines = [("INC", INC), ("LOOP_ALL", LOOP_ALL),
            ("HALT_ALL", HALT_ALL), ("EVEN", EVEN),
            ("HAS_L", HAS_L)]
codes = [encode(m) for _, m in machines]


def halts(tm, w):
    return tm.run(w, limit=20000)[0] is not None


for name, m in machines:
    row = ["止" if halts(m, c) else "続"
           for c in codes]
    print(f"{name:9}", " ".join(row))
diag = ["続" if halts(m, encode(m)) else "止"
        for _, m in machines]
print("D        ", " ".join(diag))


# ----------------------------------------
# 15.4 認識できるが、判定できない

# ----------------------------------------
# 15.5 何歩待てばよいのか

def busy(spec):
    """'A0:1RB A1:1LB …' の形の表から機械を作る"""
    rows = []
    for item in spec.split():
        (q, s), (w, m, r) = item.split(":")
        rows.append((q, s, r, w, m))
    return TM(table(rows), "A", "H", blank="0")


BB2 = busy("A0:1RB A1:1LB B0:1LA B1:1RH")
BB4 = busy("A0:1RB A1:1LB B0:1LA B1:0LC "
           "C0:1RH C1:1LD D0:1RD D1:0RA")
for name, m in [("BB2", BB2), ("BB4", BB4)]:
    ok, tape, steps = m.run("")
    ones = tape.count("1")
    print(f"{name}: {steps} 歩で停止、1 が {ones} 個")


# ============================================================
# 第16章　チョムスキー階層の全体像
# ============================================================

# ----------------------------------------
# 16.1 四つの段を並べる

# ----------------------------------------
# 16.2 どの操作で閉じているか

# ----------------------------------------
# 16.3 どの問いに答えられるか

def productive(rules):
    """終端記号だけの文字列を作れる非終端記号の集合"""
    good = set()
    while True:
        new = {l for l, r in rules
               if all(c in good or not is_nt(c)
                      for c in r)}
        if new <= good:
            return good
        good |= new


def cfg_empty(rules, start):
    """文法が、文字列を一つも作れないか"""
    return start not in productive(rules)


G_none = [("S", "aS"), ("S", "SB"), ("B", "b")]
for name, G, S in [("G_anbn", G_anbn, "S"),
                   ("G_calc", G_calc, "E"),
                   ("G_none", G_none, "S")]:
    good = sorted(productive(G))
    print(f"{name:6}", cfg_empty(G, S), good)
