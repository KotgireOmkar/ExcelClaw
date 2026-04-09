import pandas as pd
import os

from llm import generate_pandas_code

class ExcelHandler:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = self._read_excel(file_path)

    def _read_excel(self, file_path):
        """Try multiple engines to read the Excel file robustly."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        file_size = os.path.getsize(file_path)
        if file_size == 0:
            raise ValueError("The uploaded file is empty (0 bytes).")

        # calamine handles Strict OOXML (.xlsx) perfectly and is the most robust
        # openpyxl is the standard fallback for .xlsx
        # xlrd handles old-style .xls files
        engines = ['calamine', 'openpyxl', 'xlrd']
        last_error = None

        for engine in engines:
            try:
                df = pd.read_excel(file_path, engine=engine)
                print(f"[ExcelHandler] Successfully read file with engine: {engine}")
                return df
            except Exception as e:
                print(f"[ExcelHandler] Engine '{engine}' failed: {e}")
                last_error = e
                continue

        raise ValueError(
            f"Could not read this Excel file with any available engine. "
            f"Please try re-saving it as .xlsx from Excel/Google Sheets and uploading again. "
            f"Last error: {last_error}"
        )

    def get_context(self):
        columns = list(self.df.columns)
        head = self.df.head(3).to_csv(index=False)
        return columns, head

    def apply_prompt(self, user_prompt):
        columns, data_sample = self.get_context()

        code = generate_pandas_code(columns, data_sample, user_prompt)
        print(f"[ExcelHandler] Executing generated code:\n{code}\n")

        local_scope = {"df": self.df.copy(), "pd": pd}
        try:
            exec(code, {"pd": pd, "__builtins__": __builtins__}, local_scope)
            self.df = local_scope['df']
        except Exception as e:
            raise RuntimeError(
                f"Error applying your request.\n"
                f"Generated code:\n{code}\n"
                f"Error: {e}"
            )

    def export(self, export_path):
        self.df.to_excel(export_path, index=False, engine='openpyxl')
        return export_path
