import re


class Token:
    def __init__(self, line, value, token_type):
        self.line = line
        self.value = value
        self.type = token_type

    def __repr__(self):
        return f"Line {self.line}: {self.value} -> {self.type}"


class Lexer:
    def __init__(self):
        self.keywords = {"int", "float", "if", "else", "while", "print"}
        self.operators = {
            "+", "-", "*", "/", "=",
            "==", "!=", "<", ">", "<=", ">=",
            "&&", "||"
        }
        self.delimiters = {";", "(", ")", "{", "}", ","}
        self.tokens = []
        self.errors = []
        self.symbol_table = {}
        self.memory_location = 1000

    def add_symbol(self, name, var_type, line):
        if name in self.symbol_table:
            self.errors.append(
                f"Semantic Error at line {line}: Duplicate declaration of variable '{name}'"
            )
        else:
            self.symbol_table[name] = {
                "name": name,
                "type": var_type,
                "scope": "global",
                "memory_location": self.memory_location
            }
            self.memory_location += 4

    def tokenize(self, source_code):
        self.tokens = []
        self.errors = []
        self.symbol_table = {}
        self.memory_location = 1000

        lines = source_code.splitlines()

        for line_number, line in enumerate(lines, start=1):
            self.tokenize_line(line, line_number)

        self.build_symbol_table()
        return self.tokens, self.symbol_table, self.errors

    def tokenize_line(self, line, line_number):
        i = 0

        while i < len(line):
            char = line[i]

            if char.isspace():
                i += 1
                continue

            if char == "/" and i + 1 < len(line) and line[i + 1] == "/":
                break

            if char == '"':
                start = i
                i += 1
                while i < len(line) and line[i] != '"':
                    i += 1

                if i < len(line) and line[i] == '"':
                    string_value = line[start:i + 1]
                    self.tokens.append(Token(line_number, string_value, "STRING_LITERAL"))
                    i += 1
                else:
                    self.errors.append(
                        f"Lexical Error at line {line_number}: Unterminated string literal"
                    )
                continue

            if char.isalpha() or char == "_":
                start = i
                while i < len(line) and (line[i].isalnum() or line[i] == "_"):
                    i += 1

                word = line[start:i]

                if word in self.keywords:
                    self.tokens.append(Token(line_number, word, "KEYWORD"))
                else:
                    self.tokens.append(Token(line_number, word, "IDENTIFIER"))
                continue

            if char.isdigit():
                start = i
                has_dot = False

                while i < len(line) and (line[i].isdigit() or line[i] == "."):
                    if line[i] == ".":
                        if has_dot:
                            self.errors.append(
                                f"Lexical Error at line {line_number}: Malformed number"
                            )
                            break
                        has_dot = True
                    i += 1

                number = line[start:i]

                if number.count(".") > 1:
                    self.errors.append(
                        f"Lexical Error at line {line_number}: Malformed number '{number}'"
                    )
                elif has_dot:
                    self.tokens.append(Token(line_number, number, "FLOAT_LITERAL"))
                else:
                    self.tokens.append(Token(line_number, number, "INTEGER_LITERAL"))
                continue

            if i + 1 < len(line):
                two_char = line[i:i + 2]
                if two_char in self.operators:
                    self.tokens.append(Token(line_number, two_char, "OPERATOR"))
                    i += 2
                    continue

            if char in self.operators:
                self.tokens.append(Token(line_number, char, "OPERATOR"))
                i += 1
                continue

            if char in self.delimiters:
                self.tokens.append(Token(line_number, char, "DELIMITER"))
                i += 1
                continue

            self.errors.append(
                f"Lexical Error at line {line_number}: Invalid character '{char}'"
            )
            i += 1

    def build_symbol_table(self):
        i = 0

        while i < len(self.tokens):
            token = self.tokens[i]

            if token.value in ("int", "float"):
                var_type = token.value

                if i + 1 < len(self.tokens):
                    next_token = self.tokens[i + 1]

                    if next_token.type == "IDENTIFIER":
                        self.add_symbol(next_token.value, var_type, next_token.line)

                i += 1

            i += 1