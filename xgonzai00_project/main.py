# Expression Transformation Project

# Author: Inés González Valdés xgonzai00 288932

# Pipeline: lexer (DFA) ->parse (LL(1)) ->AST ->output generator
# Exit codes: 0=OK, 1=lexical error, 2=syntax error

import sys



# ERRORS 



#two exception classes: lexical and syntax errors


class LexError(Exception):
    """Raised by the lexer when the input contains an invalid lexeme"""
    pass



class SyntaxErr(Exception):
    """Raised by the parser when the token sequence is not valid. """
    pass
    
    
  
    

# TOKENS


T_NUM = "NUM"
T_FUNC = "FUNC"
T_LPAR = "LPAR"
T_RPAR = "RPAR"
T_COMMA = "COMMA"
T_EOF = "EOF"


class Token:
    """Class token  composed by: its kind (one of the T_* constants) and the original text."""

    def __init__(self, kind, text=""):
        self.kind = kind
        self.text = text

    def __repr__(self):
        return "[%s,%s]" % (self.kind, self.text)








# LEXER

#funcion name: (arity arguments,operator symbol)
FUNCTIONS = {
    "add": (2, "+"), "sub": (2, "-"), "mul": (2, "*"), "div": (2, "/"),
    "mod": (2, "%"), "pow": (2, "^"), "tern": (3, "?:"),
}

FINAL_STATES = ("INT", "FRAC", "EXP")



def char_class(c):
    """Group characters into the classes the automaton recognize """
    if "0"<=c <="9":
        return "d"          #digit
    if c =="+" or c =="-":
        return "s"          #sign
    if c==".":
        return"."           #dot decimals
    if c =="e":             
        return "e"          #exponent
    return None             #not part of any number


# Transition function delta: (state, char class)-> next state
# A missing pair means no transition so the automaton stops.
# AI-ASSISTED: written by AI given the automaton hand-made
TRANSITIONS = {
    ("S", "s"):"SIGN",("S", "d"):"INT",
    ("SIGN", "d"):"INT",
    ("INT", "d"):"INT",("INT", "."):"DOT",("INT", "e"):"E",
    ("DOT", "d"):"FRAC",
    ("FRAC", "d"):"FRAC",("FRAC", "e"):"E",
    ("E", "s"):"ESIGN",("E", "d"):"EXP",
    ("ESIGN", "d"):"EXP",
    ("EXP", "d"):"EXP",
}



def scan_number(source, i):
    """Run the number automaton from position i.
 Returns (text of the number, position right after it)"""
    state = "S"
    j =i
    last_final =-1                    
    while j<len(source):
        nxt=TRANSITIONS.get((state, char_class(source[j])))
        if nxt is None:                # no transition stop
            break
        state=nxt
        j += 1
        if state in FINAL_STATES:
            last_final =j
    if last_final == -1:               # never reached a final state
        raise LexError("malformed number at position %d" % i)
    return source[i:last_final], last_final #text of the number and position to continue
    
    
def is_letter(c):
    return ("a" <= c <= "z") or ("A" <= c <= "Z")
 
    
def tokenize(source):
    # Turn the source text into a list of tokens ending with an EOF token.
    tokens =[]
    i =0    # index of the current character
    while i<len(source):
        c =source[i]
        if c in " \t\r\n":  # whitespace, tabulator, line jump skip it
            i +=1
        elif c == "/":                           # block comment /* ... */
            if i+1<len(source) and source[i + 1]=="*":
                j = i + 2
                while j + 1 < len(source) and not (source[j] == "*" and source[j + 1] == "/"):
                    j += 1
                if j + 1 >= len(source):         # reached the end without "*/"
                    raise LexError("unclosed comment starting at position %d" % i)
                i = j + 2                        # jump past the closing "*/"
            else:
                raise LexError("unexpected '/' at position %d" % i)
        elif c =="(":
            tokens.append(Token(T_LPAR, c))
            i +=1
        elif c ==")":
            tokens.append(Token(T_RPAR, c))
            i +=1
        elif c ==",":
            tokens.append(Token(T_COMMA, c))
            i +=1
        elif ("0" <= c <= "9") or c =="+" or c =="-":   #number
            text, i = scan_number(source, i)
            tokens.append(Token(T_NUM, text))
        elif is_letter(c):               
            j = i            # j walks forward while we read letters
            while j < len(source) and is_letter(source[j]):
                j += 1
            word = source[i:j]           # the whole name e.g.add
            if word not in FUNCTIONS:
                raise LexError("unknown function '%s' at position %d" % (word, i))
            tokens.append(Token(T_FUNC, word))
            i = j                
        else: # anything else is not valid 
            raise LexError("unexpected character %r at position %d"% (c, i))
    tokens.append(Token(T_EOF))
    return tokens
    
    
    
    
    
    
    
# SYNTAX

class Num:
    """ A number leaf. Keeps the original text"""
    def __init__(self, text):
        self.text = text

class Call:
    """ A function call: op is the output operator, args the child nodes."""
    def __init__(self, op, args):
        self.op = op
        self.args = args
        
class Parser:
    """ LL(1) recursive descent parser, one method per non-terminal."""
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0      # index of the current token

    def current(self):
        # return the current token
        return self.tokens[self.pos]

    def expect(self, kind):
        # Consume the current token if it has the given kind, else syntax error.
        tok = self.current()
        if tok.kind != kind:
            raise SyntaxErr("expected %s but found %s" % (kind, tok.kind))
        self.pos += 1
        return tok

    def parse_program(self):               # rule 1: <prog> -> <expr> EOF
        tree = self.parse_expr()
        self.expect(T_EOF)
        return tree

    def parse_expr(self):                  # rules 2 and 3
        tok = self.current()
        if tok.kind == T_NUM:              # rule 2:<expr> -> NUM
            self.pos += 1
            return Num(tok.text)
        if tok.kind == T_FUNC:             # rule 3:<expr> ->FUNC( <expr> <rest)
            self.pos += 1                  # consume the function name
            self.expect(T_LPAR)
            args = [self.parse_expr()]     # first argument mandatory
            self.parse_rest(args)          # remaining arguments 0 or more
            self.expect(T_RPAR)
            arity, op = FUNCTIONS[tok.text]
            if len(args) != arity:         # semantic check of the argument count
                raise SyntaxErr("%s expects %d arguments, got %d"
                                % (tok.text, arity, len(args)))
            return Call(op, args)
        raise SyntaxErr("unexpected token %s" % tok.kind)

    def parse_rest(self, args):            # rules 4 and 5
        if self.current().kind == T_COMMA: # rule 4: <rest> -> , <expr> <rest>
            self.pos += 1
            args.append(self.parse_expr())
            self.parse_rest(args)
        # rule 5: <rest> -> epsilon, so there is nothing to do
        
        
        
        
        

# GENERATOR

# Precedence levels
PREC ={"?:": 1, "+": 2, "-": 2, "*": 3, "/": 3, "%": 3, "^": 4}
ATOM =5   # numbers,never need brackets

def prec(node):
    # Precedence of a node: numbers are atoms, calls use their operator's level.
    if isinstance(node, Num):
        return ATOM
    return PREC[node.op]

def paren(text):
    return "(" +text+")"

def generate(node):
    if isinstance(node, Num):
        return node.text
    if node.op == "?:":                    # ternary: cond ? a : b
        cond, a, b = node.args
        ctext = generate(cond)
        if prec(cond) <= PREC["?:"]:       # right-associative: a ternary condition needs brackets
            ctext = paren(ctext)
        # the middle branch is delimited by ? and :, so it never needs brackets;
        # the else branch is right-associative, so a nested ternary needs none either
        return ctext + "?" + generate(a) + ":" + generate(b)
    p = PREC[node.op]                      # precedence of this operator
    left, right = node.args
    ltext = generate(left)                 # generate the children first
    rtext = generate(right)
    if node.op == "^":                     # right-associative: equal prec -> brackets on the LEFT
        if prec(left) <= p:
            ltext = paren(ltext)
        if prec(right) < p:
            rtext = paren(rtext)
        return ltext + "^" + rtext
    # the rest are left-associative: equal prec -> brackets on the RIGHT
    if prec(left) < p:
        ltext = paren(ltext)
    if prec(right) <= p:
        rtext = paren(rtext)
    return ltext + " " + node.op + " " + rtext





# MAIN

#read stdin, run the three phases, print result or report error

def main():
    source = sys.stdin.read()     # whole input as one string
    try:
        tokens = tokenize(source)
        tree = Parser(tokens).parse_program()
    except LexError as e:
        sys.stderr.write("Lexical error: %s\n" % e)
        return 1
    except SyntaxErr as e:
        sys.stderr.write("Syntax error: %s\n" % e)
        return 2
    print(generate(tree))
    return 0

if __name__ == "__main__":
    sys.exit(main())