class ASTNode:
    def __init__(self, name, children=None):
        self.name = name
        self.children = children if children is not None else []

    def add_child(self, child):
        self.children.append(child)

    def to_string(self, level=0):
        indent = "  " * level
        result = indent + self.name + "\n"

        for child in self.children:
            if isinstance(child, ASTNode):
                result += child.to_string(level + 1)
            else:
                result += "  " * (level + 1) + str(child) + "\n"

        return result