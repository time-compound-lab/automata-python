"""answers.py ― 付録B（演習の解答）のコード。

automata.py と同じフォルダに置いて：python3 answers.py
先に automata.py を読み込み（本文の実行結果は表示しません）、
解答を順に動かします。
"""
import contextlib
import io

with contextlib.redirect_stdout(io.StringIO()):
    from automata import *  # noqa: F401,F403


# ============================================================
# 付録B　演習の解答
# ============================================================

# ----------------------------------------
# 第1章

def palindrome(w):
    return w == w[::-1]


show(palindrome, {"a", "b"}, 2)
print(*[w for w in strings({"a", "b"}, 4)
        if palindrome(w) and len(w) > 2])


# ----------------------------------------
# 第2章

# ----------------------------------------
# 第3章

mod5 = DFA({(r, c): (2 * r + int(c)) % 5
            for r in range(5) for c in "01"},
           start=0, accept={0})
ws = [w for w in strings({"0", "1"}, 10) if w]
print(all(mod5.accepts(w) == (int(w, 2) % 5 == 0)
          for w in ws))


# ----------------------------------------
# 第4章

N_aba = NFA({(0, "a"): {0, 1}, (0, "b"): {0},
             (1, "b"): {2}, (2, "a"): {3},
             (3, "a"): {3}, (3, "b"): {3}}, 0, {3})
D_aba = to_dfa(N_aba)
print(len(D_aba.states()),
      len(minimize(renumber(D_aba)).states()))


# ----------------------------------------
# 第5章

# ----------------------------------------
# 第6章

# ----------------------------------------
# 第7章

# ----------------------------------------
# 第8章

# ----------------------------------------
# 第9章

OPS = {"+": lambda x, y: x + y,
       "-": lambda x, y: x - y,
       "*": lambda x, y: x * y,
       "/": lambda x, y: x // y,
       "^": lambda x, y: x ** y}


def evaluate2(t):
    """evaluate の、/ と ^ も計算できる版"""
    if isinstance(t, str):
        return int(t)
    X, kids = t
    if len(kids) == 1:
        return evaluate2(kids[0])
    if kids[0] == "(":
        return evaluate2(kids[1])
    a, op, b = kids
    return OPS[op](evaluate2(a), evaluate2(b))


G_div = [("E", "E+T"), ("E", "E-T"), ("E", "T"),
         ("T", "T*F"), ("T", "T/F"), ("T", "F"),
         ("F", "(E)")] + [("F", d) for d in DIGITS]
t, = parse_trees(G_div, "E", "8/4/2")
print(grouped(t), "=", evaluate2(t))


G_right = [("E", "T+E"), ("E", "T-E"), ("E", "T"),
           ("T", "T*F"), ("T", "F"),
           ("F", "(E)")] + [("F", d) for d in DIGITS]
t, = parse_trees(G_right, "E", "8-4-2")
print(grouped(t), "=", evaluate(t))


G_paren2 = [("S", "(S)"), ("S", "()"),
            ("S", "(S)S"), ("S", "()S")]
print(ambiguous(G_paren2, "S", 8))
print(generate(G_paren2, "S", 8)
      == generate(G_paren, "S", 8))


G_pow = [("E", "E+T"), ("E", "E-T"), ("E", "T"),
         ("T", "T*P"), ("T", "P"),
         ("P", "F^P"), ("P", "F"),
         ("F", "(E)")] + [("F", d) for d in DIGITS]
for w in ["2^3^2", "2*3^2"]:
    t, = parse_trees(G_pow, "E", w)
    print(w, grouped(t), "=", evaluate2(t))


# ----------------------------------------
# 第10章

P_ab2 = PDA({
    ("q0", "", ""): {("q1", "$")},
    ("q1", "a", ""): {("q1", "AA")},
    ("q1", "b", "A"): {("q2", "")},
    ("q2", "b", "A"): {("q2", "")},
    ("q1", "", "$"): {("q3", "")},
    ("q2", "", "$"): {("q3", "")},
}, "q0", {"q3"})


def ab2(w):
    n = len(w) // 3
    return w == "a" * n + "b" * (2 * n)


ws = strings({"a", "b"}, 12)
print(all(P_ab2.accepts(w) == ab2(w) for w in ws))


d = {("q0", "", ""): {("q1", "$")},
     ("q1", "c", ""): {("q2", "")},   # c が真ん中
     ("q2", "", "$"): {("q3", "")}}
for c in "ab":
    d[("q1", c, "")] = {("q1", c)}
    d[("q2", c, c)] = {("q2", "")}
P_wcw = PDA(d, "q0", {"q3"})
ws = strings({"a", "b", "c"}, 7)
print(all(P_wcw.accepts(w)
          == (w.count("c") == 1
              and w == w[::-1]) for w in ws))


d = {("q0", "", ""): {("q1", "$")},
     ("q1", "", "$"): {("q2", "")}}
for x, y in [("a", "b"), ("b", "a")]:
    d[("q1", x, "$")] = {("q1", x + "$")}
    d[("q1", x, x)] = {("q1", x + x)}
    d[("q1", x, y)] = {("q1", "")}
P_eq = PDA(d, "q0", {"q2"})
ws = strings({"a", "b"}, 10)
print(all(P_eq.accepts(w)
          == (w.count("a") == w.count("b"))
          for w in ws))


# ----------------------------------------
# 第11章

class Calc2(Calc):
    """割り算と、単項のマイナスを足した電卓"""

    def term(self):             # T → F (('*'|'/') F)*
        v = self.factor()
        while self.peek() in ("*", "/"):
            op = self.peek()
            self.eat(op)
            f = self.factor()
            v = v * f if op == "*" else v // f
        return v

    def factor(self):           # F → '-' F | ...
        if self.peek() == "-":
            self.eat("-")
            return -self.factor()
        return super().factor()


for src in ["8/4/2", "-3", "2*-(1+1)", "1--2"]:
    print(src, "=", Calc2(src).parse())


def cyk_tree(rules, start, w):
    """CYK 法で、構文木を一つ返す（作れなければ None）"""
    n = len(w)
    if n == 0:          # 空文字列は本文の cyk と同じ
        ok = (start, "") in rules
        return (start, ("",)) if ok else None
    T = {}      # T[i, j] = {記号: w[i:j] を作る木}
    for i, c in enumerate(w):
        T[i, i + 1] = {l: (l, (c,))
                       for l, r in rules if r == c}
    for size in range(2, n + 1):
        for i in range(n - size + 1):
            j = i + size
            T[i, j] = {}
            for l, r in rules:
                if len(r) != 2 or l in T[i, j]:
                    continue
                B, C = r
                for k in range(i + 1, j):
                    if B in T[i, k] and C in T[k, j]:
                        kids = T[i, k][B], T[k, j][C]
                        T[i, j][l] = (l, kids)
                        break
    return T.get((0, n), {}).get(start)


def leaves(t):
    if isinstance(t, str):
        return t
    return "".join(leaves(k) for k in t[1])


R, S = to_cnf(G_calc, "E")
t = cyk_tree(R, S, "2*(3+4)")
print(t[0], leaves(t))
print(cyk_tree(R, S, "2*(3+") is None)


# ----------------------------------------
# 第12章

# ----------------------------------------
# 第13章

M_abcd = LBA(table([
    ("q0", "X", "q0", None, "R"),
    ("q0", "a", "q1", "X", "R"),
    ("q0", "Y", "q4", None, "R"),
    ("q0", ">", "acc", None, "L"),
    ("q1", "aY", "q1", None, "R"),
    ("q1", "b", "q2", "Y", "R"),
    ("q2", "bZ", "q2", None, "R"),
    ("q2", "c", "q3", "Z", "R"),
    ("q3", "cW", "q3", None, "R"),
    ("q3", "d", "back", "W", "L"),
    ("back", "abcYZW", "back", None, "L"),
    ("back", "X", "q0", None, "R"),
    ("q4", "Y", "q4", None, "R"),
    ("q4", "Z", "q5", None, "R"),
    ("q5", "Z", "q5", None, "R"),
    ("q5", "W", "q6", None, "R"),
    ("q6", "W", "q6", None, "R"),
    ("q6", ">", "acc", None, "L"),
]), "q0", "acc")


def abcd(w):
    n = len(w) // 4
    return w == "a" * n + "b" * n + "c" * n + "d" * n


ws = strings({"a", "b", "c", "d"}, 8)
print(all(M_abcd.run(w) == abcd(w) for w in ws))


# ----------------------------------------
# 第14章

DEC = TM(table([
    ("q0", "01", "q0", None, "R"),
    ("q0", "_", "q1", None, "L"),
    ("q1", "0", "q1", "1", "L"),     # 借り
    ("q1", "1", "ok", "0", "L"),
]), "q0", "ok")
for w in ["1100", "1", "1000"]:
    print(w, DEC.run(w))


DOUBLE = TM(table([
    ("s", "1", "s", None, "R"),
    ("s", "_", "home", "#", "L"),
    ("home", "1", "home", None, "L"),
    ("home", "_", "find", None, "R"),
    ("find", "X", "find", None, "R"),
    ("find", "1", "carry", "X", "R"),
    ("find", "#", "fix", None, "L"),
    ("carry", "1#", "carry", None, "R"),
    ("carry", "_", "back", "1", "L"),
    ("back", "1#", "back", None, "L"),
    ("back", "X", "find", None, "R"),
    ("fix", "X", "fix", "1", "L"),
    ("fix", "_", "go", None, "R"),
    ("go", "1", "go", None, "R"),
    ("go", "#", "end", "1", "R"),
    ("end", "1", "end", None, "R"),
    ("end", "_", "erase", None, "L"),
    ("erase", "1", "ok", "_", "L"),
]), "s", "ok")
for n in range(5):
    ok, tape, steps = DOUBLE.run("1" * n)
    print(n, tape == "1" * (2 * n), steps)


PAL = TM(table([
    ("q0", "a", "ra", "_", "R"),     # a を覚える
    ("q0", "b", "rb", "_", "R"),     # b を覚える
    ("q0", "_", "ok", None, "R"),
    ("ra", "ab", "ra", None, "R"),
    ("ra", "_", "ca", None, "L"),
    ("rb", "ab", "rb", None, "R"),
    ("rb", "_", "cb", None, "L"),
    ("ca", "a", "back", "_", "L"),   # 右端も a
    ("ca", "_", "ok", None, "L"),
    ("cb", "b", "back", "_", "L"),   # 右端も b
    ("cb", "_", "ok", None, "L"),
    ("back", "ab", "back", None, "L"),
    ("back", "_", "q0", None, "R"),
]), "q0", "ok")
ws = strings({"a", "b"}, 8)
print(all(PAL.run(w)[0] == (w == w[::-1])
          for w in ws))


# ----------------------------------------
# 第15章

C2 = decode(encode(COPY))
print(all(C2.run(w) == COPY.run(w)
          for w in ["", "a", "abba", "babab"]))


FIRST_Q = TM(table([
    ("q0", "q", "ok", None, "R"),
    ("q0", ALPHA.replace("q", ""), "spin", None, "R"),
    ("spin", ALPHA + "_", "spin", None, "R"),
]), "q0", "ok")
machines2 = machines + [("FIRST_Q", FIRST_Q)]
codes2 = [encode(m) for _, m in machines2]
for name, m in machines2:
    row = ["止" if halts(m, c) else "続"
           for c in codes2]
    print(f"{name:9}", " ".join(row))
diag = ["続" if halts(m, encode(m)) else "止"
        for _, m in machines2]
print("D        ", " ".join(diag))


# ----------------------------------------
# 第16章

def prune(rules):
    """終端記号だけの文字列を作れない記号を含む規則を消す"""
    good = productive(rules)
    return [(l, r) for l, r in rules
            if l in good
            and all(c in good or not is_nt(c)
                    for c in r)]


G_extra = G_anbn + [("S", "aX"), ("X", "Xb")]
print(prune(G_extra))
