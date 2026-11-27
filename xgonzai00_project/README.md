# Expression Transformation Project IFJe

**Author:** Inés González Valdés (xgonzai00, 288932)

Reads a input text from standard input and prints in the standard output
the equivalent mathematical expression with the minimum number of brackets, e.g

`add(5, mul(3, sub(10, pow(6, 4)))) --->  '5 + 3 * (10 - 6^4)`

## How to run in Merlin

I used Python 3. Unpack the archive called xgonzai00_project and in its folder:

    make run < input.txt          # or python3 main.py < input.txt
    make test                     # runs every test in tests/

Exit codes: `0` okay, `1` lexical error, `2` syntax error (on stderr).

## Lexical analysis

tokenize() function ignore whitespace and block comments` /* ... */`, recognises
`(`, `)`,`,` function names like add sub mul div mod pow tern and numbers.
Numbers are recognised by the deterministic finite automaton below

![Finite automaton for numbers](automaton.jpeg)

Transitions in case of image missing:
Transitions: S -(+,-)-> SIGN; S -(digit)-> INT; SIGN -(digit)-> INT;
INT -(digit)-> INT; INT -(.)-> DOT; INT -(e)-> E; DOT -(digit)-> FRAC;
FRAC -(digit)-> FRAC; FRAC -(e)-> E; E -(+,-)-> ESIGN; E -(digit)-> EXP;
ESIGN -(digit)-> EXP; EXP -(digit)-> EXP.   Final states: INT, FRAC, EXP.

Formally M =(Q,Σ,δ,S,F), where Q ={S,SIGN,INT,DOT,FRAC,E,ESIGN,EXP},
Σ = {0-9,+,-,.,e}, F ={INT,FRAC,EXP}. The transition function δ is stored
in the dictionary called TRANSITIONS in main.py. Equivalent regular expression:
`(+|-)?[0-9]+(\.[0-9]+)?(e(+|-)?[0-9]+)?`

## Syntax analysis

LL(1) grammar, recursive descent parser (class Parser, one method per
non-terminal). The argument count of each function is checked as a semantic
action. The parser builds an abstract syntax tree(Num, Call)

![Function's grammar](functionGrammar.jpeg)


```
1: <prog> -> <expr> EOF
2: <expr> -> NUM
3: <expr> -> FUNC(<expr> <rest>)
4: <rest> -> , <expr> <rest>
5: <rest> -> epsilon 

```

## Output generation

`generate()` function go through the tree. Precedence (low to high): `?:` < `+ -` < `* / %`
< `^`.   `^` and `?:` are right-associative, the others left-associative.
A child gets brackets if its precedence is lower than its parents, or equal
and on the wrong side (right child for left-associative operators, left child
for `^`). For `tern`: a ternary condition gets brackets, the middle branch never
does, and a nested ternary in the else branch does not.

![Precedence table](precedenceTable.jpeg)

## Implementation notes and limitations

- Language: Python 3, no external libraries. The main.py is written by hand.
- The sign of a number is part of the number token, so `pow(-2, 2)` is printed as `-2^2`.
- No known bugs

## Tests

`tests/t*.in` / `t*.out`: input and expected output (the four examples of the
assignment plus associativity, comments, whitespace, signs/exponents and
nested ternary cases). `tests/e*.in` / `e*.code`: invalid inputs and the
expected exit code. 'make test' runs all of them.

## References / use of AI

I used Claude as an assistant. It explained the theory (finite automata, LL(1) grammars,
precedence and associativity), proposed the design of the lexer, parser and 
generator but once I understood I type the code myself. 
The parts of main.py written with the AI are marked with comments.
The AI only generated the Makefile, exactly the shell commands 
to execute automatically all the tests in the folder as I did not know the exact
Linux commands, and a first draft of this README given a prompt in order to
organize what to write. 
No other internet-available code was used.
