import csv


def load_csv(file_path: str) -> list[dict[str, str | None]]:
    """
    Carrega os registros de um arquivo CSV.

    Preserva os valores originais para que o módulo
    de qualidade possa analisá-los posteriormente.
    """

    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("O arquivo CSV está vazio.")

        measurements = []

        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"Linha {line_number}: quantidade de colunas excede o cabeçalho.")
            measurements.append(row)

    return measurements
