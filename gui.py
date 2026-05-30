import customtkinter as ctk
from tkinter import filedialog

from lexer import Lexer
from parser import Parser


class CompilerGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Simple Two-Pass Compiler")
        self.geometry("1400x850")
        self.minsize(1200, 750)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.colors = {
    "bg": "#fdf6ec",
    "panel": "#ffffff",
    "panel2": "#f3e8d2",
    "accent": "#b45309",
    "success": "#15803d",
    "warning": "#ca8a04",
    "danger": "#b91c1c",
    "text": "#292524",
    "muted": "#78716c",
    "editor_bg": "#fffaf0",
    "border": "#e7d5b0"
}

        self.configure(fg_color=self.colors["bg"])

        self.tokens_var = ctk.StringVar(value="0")
        self.symbols_var = ctk.StringVar(value="0")
        self.errors_var = ctk.StringVar(value="0")
        self.status_var = ctk.StringVar(value="Ready.")

        self.create_widgets()
        self.insert_sample_code()

    def create_widgets(self):
        self.main_frame = ctk.CTkFrame(
            self,
            fg_color=self.colors["bg"],
            corner_radius=0
        )
        self.main_frame.pack(fill="both", expand=True, padx=18, pady=18)

        self.create_header()
        self.create_toolbar()
        self.create_summary_cards()
        self.create_content_area()
        self.create_status_bar()

    def create_header(self):
        header = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors["bg"],
            corner_radius=0
        )
        header.pack(fill="x", pady=(0, 14))

        title = ctk.CTkLabel(
            header,
            text="Simple Two-Pass Compiler",
            font=("Segoe UI", 26, "bold"),
            text_color=self.colors["text"]
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Lexer + Parser + Symbol Table + AST + Error Reporting",
            font=("Segoe UI", 13),
            text_color=self.colors["muted"]
        )
        subtitle.pack(anchor="w", pady=(2, 0))

    def create_toolbar(self):
        toolbar = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors["panel"],
            corner_radius=18
        )
        toolbar.pack(fill="x", pady=(0, 14), ipady=8)

        self.create_button(
            toolbar,
            "Run Compiler",
            self.run_compiler,
            self.colors["accent"],
            "white"
        ).pack(side="left", padx=(12, 6), pady=8)

        self.create_button(
            toolbar,
            "Clear Output",
            self.clear_outputs,
            self.colors["panel2"],
            self.colors["text"]
        ).pack(side="left", padx=6, pady=8)

        self.create_button(
            toolbar,
            "Load Source File",
            self.load_file,
            self.colors["panel2"],
            self.colors["text"]
        ).pack(side="left", padx=6, pady=8)

        self.create_button(
            toolbar,
            "Save Source File",
            self.save_file,
            self.colors["panel2"],
            self.colors["text"]
        ).pack(side="left", padx=6, pady=8)

        self.create_button(
            toolbar,
            "Exit",
            self.destroy,
            self.colors["danger"],
            "white"
        ).pack(side="right", padx=(6, 12), pady=8)

    def create_button(self, parent, text, command, fg_color, text_color):
        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            height=40,
            corner_radius=14,
            fg_color=fg_color,
            hover_color="#dbeafe" if fg_color == self.colors["panel2"] else "#1d4ed8",
            text_color=text_color,
            font=("Segoe UI", 12, "bold")
        )

    def create_summary_cards(self):
        cards = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors["bg"],
            corner_radius=0
        )
        cards.pack(fill="x", pady=(0, 14))

        self.create_card(cards, "Token Count", self.tokens_var).pack(
            side="left", fill="x", expand=True, padx=(0, 8)
        )

        self.create_card(cards, "Symbol Count", self.symbols_var).pack(
            side="left", fill="x", expand=True, padx=8
        )

        self.create_card(cards, "Error Count", self.errors_var).pack(
            side="left", fill="x", expand=True, padx=(8, 0)
        )

    def create_card(self, parent, title, variable):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.colors["panel"],
            corner_radius=20,
            border_width=1,
            border_color=self.colors["border"]
        )

        label = ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 12, "bold"),
            text_color=self.colors["muted"]
        )
        label.pack(anchor="w", padx=18, pady=(14, 0))

        value = ctk.CTkLabel(
            card,
            textvariable=variable,
            font=("Segoe UI", 28, "bold"),
            text_color=self.colors["text"]
        )
        value.pack(anchor="w", padx=18, pady=(2, 14))

        return card

    def create_content_area(self):
        content = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors["bg"],
            corner_radius=0
        )
        content.pack(fill="both", expand=True)

        left_panel = ctk.CTkFrame(
            content,
            fg_color=self.colors["panel"],
            corner_radius=22,
            border_width=1,
            border_color=self.colors["border"]
        )
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 8))

        left_title = ctk.CTkLabel(
            left_panel,
            text="Source Code Editor",
            font=("Segoe UI", 15, "bold"),
            text_color=self.colors["accent"]
        )
        left_title.pack(anchor="w", padx=18, pady=(16, 4))

        left_desc = ctk.CTkLabel(
            left_panel,
            text="Write your source code here or load a file.",
            font=("Segoe UI", 11),
            text_color=self.colors["muted"]
        )
        left_desc.pack(anchor="w", padx=18, pady=(0, 10))

        self.source_text = ctk.CTkTextbox(
            left_panel,
            font=("Consolas", 12),
            fg_color=self.colors["editor_bg"],
            text_color=self.colors["text"],
            corner_radius=16,
            border_width=1,
            border_color=self.colors["border"],
            wrap="none"
        )
        self.source_text.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        right_panel = ctk.CTkFrame(
            content,
            fg_color=self.colors["panel"],
            corner_radius=22,
            border_width=1,
            border_color=self.colors["border"]
        )
        right_panel.pack(side="right", fill="both", expand=True, padx=(8, 0))

        right_title = ctk.CTkLabel(
            right_panel,
            text="Compiler Output",
            font=("Segoe UI", 15, "bold"),
            text_color=self.colors["accent"]
        )
        right_title.pack(anchor="w", padx=18, pady=(16, 10))

        self.tabview = ctk.CTkTabview(
    right_panel,
    corner_radius=18,
    fg_color=self.colors["panel2"],

    segmented_button_selected_color=self.colors["accent"],
    segmented_button_selected_hover_color=self.colors["accent"],

    segmented_button_unselected_color=self.colors["panel"],
    segmented_button_unselected_hover_color=self.colors["border"],

    text_color=self.colors["text"],
    text_color_disabled=self.colors["muted"]
)

        self.tabview.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        self.tabview.add("Token Stream")
        self.tabview.add("Symbol Table")
        self.tabview.add("AST / Parse Tree")
        self.tabview.add("Errors")
        self.tabview.add("Line Mapping")

        self.token_text = self.create_output_text(self.tabview.tab("Token Stream"))
        self.symbol_text = self.create_output_text(self.tabview.tab("Symbol Table"))
        self.ast_text = self.create_output_text(self.tabview.tab("AST / Parse Tree"))
        self.error_text = self.create_output_text(self.tabview.tab("Errors"))
        self.mapping_text = self.create_output_text(self.tabview.tab("Line Mapping"))

    def create_output_text(self, parent):
        textbox = ctk.CTkTextbox(
            parent,
            font=("Consolas", 11),
            fg_color=self.colors["editor_bg"],
            text_color=self.colors["text"],
            corner_radius=16,
            border_width=1,
            border_color=self.colors["border"],
            wrap="none"
        )
        textbox.pack(fill="both", expand=True, padx=10, pady=10)
        return textbox

    def create_status_bar(self):
        status = ctk.CTkFrame(
            self.main_frame,
            fg_color=self.colors["panel"],
            corner_radius=16,
            border_width=1,
            border_color=self.colors["border"]
        )
        status.pack(fill="x", pady=(14, 0))

        label = ctk.CTkLabel(
            status,
            textvariable=self.status_var,
            font=("Segoe UI", 12),
            text_color=self.colors["text"]
        )
        label.pack(anchor="w", padx=16, pady=10)

    def insert_sample_code(self):
        sample_code = """int x;
int y;
float result;

x = 10;
y = 3;
result = x + y * 2;

if (result > 15) {
    print("Result is large");
} else {
    print("Result is small");
}

while (x > 0) {
    x = x - 1;
}
"""
        self.source_text.insert("1.0", sample_code)

    def run_compiler(self):
        self.clear_outputs(only_output=True)

        source_code = self.source_text.get("1.0", "end").strip()

        if not source_code:
            self.status_var.set("Please enter source code first.")
            return

        lexer = Lexer()
        tokens, symbol_table, lexical_errors = lexer.tokenize(source_code)

        parser = Parser(tokens, symbol_table)
        ast, parser_errors = parser.parse()

        total_errors = len(lexical_errors) + len(parser_errors)

        self.display_tokens(tokens)
        self.display_symbol_table(symbol_table)
        self.display_ast(ast)
        self.display_errors(lexical_errors, parser_errors)
        self.display_line_mapping(source_code, tokens)

        self.tokens_var.set(str(len(tokens)))
        self.symbols_var.set(str(len(symbol_table)))
        self.errors_var.set(str(total_errors))

        if total_errors == 0:
            self.status_var.set("Compilation completed successfully. No errors found.")
        else:
            self.status_var.set(f"Compilation completed with {total_errors} error(s).")

    def display_tokens(self, tokens):
        self.token_text.insert("end", "TOKEN STREAM\n")
        self.token_text.insert("end", "-" * 65 + "\n")
        self.token_text.insert("end", f"{'Line':<10}{'Token':<25}{'Type'}\n")
        self.token_text.insert("end", "-" * 65 + "\n")

        for token in tokens:
            self.token_text.insert(
                "end",
                f"{token.line:<10}{token.value:<25}{token.type}\n"
            )

    def display_symbol_table(self, symbol_table):
        self.symbol_text.insert("end", "SYMBOL TABLE\n")
        self.symbol_text.insert("end", "-" * 80 + "\n")
        self.symbol_text.insert(
            "end",
            f"{'Name':<20}{'Type':<15}{'Scope':<20}{'Memory Location'}\n"
        )
        self.symbol_text.insert("end", "-" * 80 + "\n")

        if not symbol_table:
            self.symbol_text.insert("end", "No symbols found.\n")
            return

        for _, info in symbol_table.items():
            self.symbol_text.insert(
                "end",
                f"{info['name']:<20}"
                f"{info['type']:<15}"
                f"{info['scope']:<20}"
                f"{info['memory_location']}\n"
            )

    def display_ast(self, ast):
        self.ast_text.insert("end", "ABSTRACT SYNTAX TREE / PARSE TREE\n")
        self.ast_text.insert("end", "-" * 65 + "\n")
        self.ast_text.insert("end", ast.to_string())

    def display_errors(self, lexical_errors, parser_errors):
        self.error_text.insert("end", "LEXICAL / SYMBOL TABLE ERRORS\n")
        self.error_text.insert("end", "-" * 65 + "\n")

        if lexical_errors:
            for error in lexical_errors:
                self.error_text.insert("end", error + "\n")
        else:
            self.error_text.insert("end", "No lexical errors found.\n")

        self.error_text.insert("end", "\nSYNTAX / SEMANTIC ERRORS\n")
        self.error_text.insert("end", "-" * 65 + "\n")

        if parser_errors:
            for error in parser_errors:
                self.error_text.insert("end", error + "\n")
        else:
            self.error_text.insert("end", "No syntax or semantic errors found.\n")

    def display_line_mapping(self, source_code, tokens):
        self.mapping_text.insert("end", "LINE-BY-LINE SOURCE CODE TO TOKENS VIEW\n")
        self.mapping_text.insert("end", "-" * 85 + "\n\n")

        lines = source_code.splitlines()

        for line_number, line in enumerate(lines, start=1):
            self.mapping_text.insert("end", f"Line {line_number}: {line}\n")

            line_tokens = [token for token in tokens if token.line == line_number]

            if line_tokens:
                for token in line_tokens:
                    self.mapping_text.insert(
                        "end",
                        f"    {token.value:<20} -> {token.type}\n"
                    )
            else:
                self.mapping_text.insert("end", "    No tokens\n")

            self.mapping_text.insert("end", "\n")

    def clear_outputs(self, only_output=False):
        self.token_text.delete("1.0", "end")
        self.symbol_text.delete("1.0", "end")
        self.ast_text.delete("1.0", "end")
        self.error_text.delete("1.0", "end")
        self.mapping_text.delete("1.0", "end")

        self.tokens_var.set("0")
        self.symbols_var.set("0")
        self.errors_var.set("0")

        if only_output:
            self.status_var.set("Running compiler...")
        else:
            self.status_var.set("Output cleared.")

    def load_file(self):
        file_path = filedialog.askopenfilename(
            title="Open Source Code File",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Source Files", "*.src"),
                ("All Files", "*.*")
            ]
        )

        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()

                self.source_text.delete("1.0", "end")
                self.source_text.insert("1.0", content)
                self.status_var.set(f"Loaded file: {file_path}")

            except Exception as error:
                self.status_var.set(f"Could not open file: {error}")

    def save_file(self):
        file_path = filedialog.asksaveasfilename(
            title="Save Source Code File",
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Source Files", "*.src"),
                ("All Files", "*.*")
            ]
        )

        if file_path:
            try:
                content = self.source_text.get("1.0", "end")

                with open(file_path, "w", encoding="utf-8") as file:
                    file.write(content)

                self.status_var.set(f"Saved file: {file_path}")

            except Exception as error:
                self.status_var.set(f"Could not save file: {error}")


if __name__ == "__main__":
    app = CompilerGUI()
    app.mainloop()