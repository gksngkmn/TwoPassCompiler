from lexer import Lexer
from parser import Parser


def print_tokens(tokens):
    print("\nTOKEN STREAM")
    print("-" * 50)
    print(f"{'Line':<10}{'Token':<20}{'Type'}")
    print("-" * 50)

    for token in tokens:
        print(f"{token.line:<10}{token.value:<20}{token.type}")


def print_symbol_table(symbol_table):
    print("\nSYMBOL TABLE")
    print("-" * 70)
    print(f"{'Name':<15}{'Type':<10}{'Scope':<15}{'Memory Location'}")
    print("-" * 70)

    for name, info in symbol_table.items():
        print(
            f"{info['name']:<15}"
            f"{info['type']:<10}"
            f"{info['scope']:<15}"
            f"{info['memory_location']}"
        )


def print_errors(title, errors):
    print(f"\n{title}")
    print("-" * 50)

    if not errors:
        print("No errors found.")
    else:
        for error in errors:
            print(error)


def print_ast(ast):
    print("\nABSTRACT SYNTAX TREE")
    print("-" * 50)
    print(ast.to_string())


def main():
    with open("sample_code.txt", "r", encoding="utf-8") as file:
        source_code = file.read()

    lexer = Lexer()
    tokens, symbol_table, lexical_errors = lexer.tokenize(source_code)

    print_tokens(tokens)
    print_symbol_table(symbol_table)
    print_errors("LEXICAL / SYMBOL TABLE ERRORS", lexical_errors)

    parser = Parser(tokens, symbol_table)
    ast, parser_errors = parser.parse()

    print_ast(ast)
    print_errors("SYNTAX / SEMANTIC ERRORS", parser_errors)


if __name__ == "__main__":
    main()