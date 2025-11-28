class Column:
    def __init__(self, *, primary_key=False, nullable=True, default=None, references=None):
        self.primary_key = primary_key
        self.nullable = nullable
        self.default = default
        self.references = references
