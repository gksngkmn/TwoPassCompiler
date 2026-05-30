from ast_nodes import ASTNode


class Parser:
    def __init__(self, tokens, symbol_table):
        self.tokens = tokens
        self.symbol_table = symbol_table
        self.current = 0
        self.errors = []

    def parse(self):
        root = ASTNode("Program")

        while not self.is_at_end():
            statement = self.parse_statement()
            if statement:
                root.add_child(statement)
            else:
                self.advance()

        return root, self.errors

    def parse_statement(self):
        if self.match_value("int") or self.match_value("float"):
            return self.parse_declaration()

        if self.check_type("IDENTIFIER"):
            return self.parse_assignment()

        if self.match_value("if"):
            return self.parse_if_statement()

        if self.match_value("while"):
            return self.parse_while_statement()

        if self.match_value("print"):
            return self.parse_print_statement()

        token = self.peek()
        if token:
            self.error(token.line, f"Unexpected token '{token.value}'")
        return None

    def parse_declaration(self):
        var_type = self.previous().value
        node = ASTNode("Declaration")
        node.add_child(f"Type: {var_type}")

        if not self.check_type("IDENTIFIER"):
            self.error(self.peek_line(), "Expected identifier after type")
            return node

        identifier = self.advance()
        node.add_child(f"Identifier: {identifier.value}")

        if not self.match_value(";"):
            self.error(identifier.line, "Expected ';' after declaration")

        return node

    def parse_assignment(self):
        identifier = self.advance()
        node = ASTNode("Assignment")
        node.add_child(f"Variable: {identifier.value}")

        if identifier.value not in self.symbol_table:
            self.error(
                identifier.line,
                f"Semantic Error: Variable '{identifier.value}' used before declaration"
            )

        if not self.match_value("="):
            self.error(identifier.line, "Expected '=' in assignment statement")
            return node

        expr_node, expr_type = self.parse_expression()
        node.add_child(expr_node)

        if identifier.value in self.symbol_table:
            var_type = self.symbol_table[identifier.value]["type"]

            if var_type == "int" and expr_type == "float":
                self.error(
                    identifier.line,
                    f"Semantic Error: Cannot assign float value to int variable '{identifier.value}'"
                )

        if not self.match_value(";"):
            self.error(identifier.line, "Expected ';' after assignment")

        return node

    def parse_if_statement(self):
        node = ASTNode("IfStatement")

        if not self.match_value("("):
            self.error(self.peek_line(), "Expected '(' after if")

        condition_node = self.parse_condition()
        node.add_child(condition_node)

        if not self.match_value(")"):
            self.error(self.peek_line(), "Expected ')' after if condition")

        if not self.match_value("{"):
            self.error(self.peek_line(), "Expected '{' before if body")
            return node

        body_node = ASTNode("IfBody")

        while not self.check_value("}") and not self.is_at_end():
            statement = self.parse_statement()
            if statement:
                body_node.add_child(statement)
            else:
                self.advance()

        node.add_child(body_node)

        if not self.match_value("}"):
            self.error(self.peek_line(), "Expected '}' after if body")

        if self.match_value("else"):
            else_node = ASTNode("ElseBody")

            if not self.match_value("{"):
                self.error(self.peek_line(), "Expected '{' before else body")
                return node

            while not self.check_value("}") and not self.is_at_end():
                statement = self.parse_statement()
                if statement:
                    else_node.add_child(statement)
                else:
                    self.advance()

            if not self.match_value("}"):
                self.error(self.peek_line(), "Expected '}' after else body")

            node.add_child(else_node)

        return node

    def parse_while_statement(self):
        node = ASTNode("WhileStatement")

        if not self.match_value("("):
            self.error(self.peek_line(), "Expected '(' after while")

        condition_node = self.parse_condition()
        node.add_child(condition_node)

        if not self.match_value(")"):
            self.error(self.peek_line(), "Expected ')' after while condition")

        if not self.match_value("{"):
            self.error(self.peek_line(), "Expected '{' before while body")
            return node

        body_node = ASTNode("WhileBody")

        while not self.check_value("}") and not self.is_at_end():
            statement = self.parse_statement()
            if statement:
                body_node.add_child(statement)
            else:
                self.advance()

        node.add_child(body_node)

        if not self.match_value("}"):
            self.error(self.peek_line(), "Expected '}' after while body")

        return node

    def parse_print_statement(self):
        node = ASTNode("PrintStatement")

        if not self.match_value("("):
            self.error(self.peek_line(), "Expected '(' after print")
            return node

        if self.check_type("STRING_LITERAL"):
            string_token = self.advance()
            node.add_child(f"String: {string_token.value}")
        else:
            expr_node, _ = self.parse_expression()
            node.add_child(expr_node)

        if not self.match_value(")"):
            self.error(self.peek_line(), "Expected ')' after print argument")

        if not self.match_value(";"):
            self.error(self.peek_line(), "Expected ';' after print statement")

        return node

    def parse_condition(self):
        node = ASTNode("Condition")

        left_node, _ = self.parse_expression()
        node.add_child(left_node)

        if self.check_value("==") or self.check_value("!=") or self.check_value("<") or \
           self.check_value(">") or self.check_value("<=") or self.check_value(">="):
            op = self.advance()
            node.add_child(f"ComparisonOperator: {op.value}")
        else:
            self.error(self.peek_line(), "Expected comparison operator in condition")

        right_node, _ = self.parse_expression()
        node.add_child(right_node)

        return node

    def parse_expression(self):
        node, expr_type = self.parse_term()

        while self.check_value("+") or self.check_value("-") or self.check_value("||"):
            op = self.advance()
            right_node, right_type = self.parse_term()

            new_node = ASTNode("Expression")
            new_node.add_child(node)
            new_node.add_child(f"Operator: {op.value}")
            new_node.add_child(right_node)

            node = new_node
            expr_type = self.combine_types(expr_type, right_type)

        return node, expr_type

    def parse_term(self):
        node, expr_type = self.parse_factor()

        while self.check_value("*") or self.check_value("/") or self.check_value("&&"):
            op = self.advance()
            right_node, right_type = self.parse_factor()

            new_node = ASTNode("Term")
            new_node.add_child(node)
            new_node.add_child(f"Operator: {op.value}")
            new_node.add_child(right_node)

            node = new_node
            expr_type = self.combine_types(expr_type, right_type)

        return node, expr_type

    def parse_factor(self):
        token = self.peek()

        if token is None:
            self.error(0, "Unexpected end of input")
            return ASTNode("Unknown"), "unknown"

        if self.match_type("INTEGER_LITERAL"):
            return ASTNode(f"IntegerLiteral: {self.previous().value}"), "int"

        if self.match_type("FLOAT_LITERAL"):
            return ASTNode(f"FloatLiteral: {self.previous().value}"), "float"

        if self.match_type("IDENTIFIER"):
            identifier = self.previous()

            if identifier.value not in self.symbol_table:
                self.error(
                    identifier.line,
                    f"Semantic Error: Variable '{identifier.value}' used before declaration"
                )
                return ASTNode(f"Identifier: {identifier.value}"), "unknown"

            return ASTNode(f"Identifier: {identifier.value}"), self.symbol_table[identifier.value]["type"]

        if self.match_value("("):
            node, expr_type = self.parse_expression()

            if not self.match_value(")"):
                self.error(self.peek_line(), "Expected ')' after expression")

            return node, expr_type

        self.error(token.line, f"Unexpected token in expression: '{token.value}'")
        self.advance()
        return ASTNode("UnknownExpression"), "unknown"

    def combine_types(self, left_type, right_type):
        if left_type == "float" or right_type == "float":
            return "float"
        if left_type == "unknown" or right_type == "unknown":
            return "unknown"
        return "int"

    def match_value(self, value):
        if self.check_value(value):
            self.advance()
            return True
        return False

    def match_type(self, token_type):
        if self.check_type(token_type):
            self.advance()
            return True
        return False

    def check_value(self, value):
        if self.is_at_end():
            return False
        return self.peek().value == value

    def check_type(self, token_type):
        if self.is_at_end():
            return False
        return self.peek().type == token_type

    def advance(self):
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def is_at_end(self):
        return self.current >= len(self.tokens)

    def peek(self):
        if self.is_at_end():
            return None
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def peek_line(self):
        token = self.peek()
        if token:
            return token.line
        if self.tokens:
            return self.tokens[-1].line
        return 0

    def error(self, line, message):
        self.errors.append(f"Line {line}: {message}")