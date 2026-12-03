import csv
import io
import math


def parse_expression_csv(text):
    """Accept gene,value rows; reject ambiguous or invalid measurements."""
    if len(text) > 2_000_000:
        raise ValueError("CSV exceeds size limit")
    reader = csv.reader(io.StringIO(text))
    if next(reader, None) != ["gene", "value"]:
        raise ValueError("Expected header gene,value")
    genes = {}
    for row in reader:
        if len(row) != 2:
            raise ValueError("Expected two columns")
        gene = row[0].strip()
        if not gene or gene in genes:
            raise ValueError("Empty or duplicate gene identifier")
        value = float(row[1])
        if not math.isfinite(value) or value < 0:
            raise ValueError("Expected finite nonnegative expression")
        genes[gene] = value
        if len(genes) > 60000:
            raise ValueError("Too many genes")
    if not genes:
        raise ValueError("No expression rows")
    return genes
