
import json
from pathlib import Path

folder = Path(__file__).resolve().parent

with (folder / "parity_dart_results.json").open(
    encoding="utf-8"
) as f:
    dart_results = json.load(f)

with (folder / "parity_python_results.json").open(
    encoding="utf-8"
) as f:
    python_results = json.load(f)

if len(dart_results) != len(python_results):
    raise ValueError("Количество результатов не совпадает")

tolerance = 1e-9
mismatches = []
checked = 0


def compare_values(path, dart_value, python_value):
    global checked

    if isinstance(dart_value, dict) and isinstance(python_value, dict):
        if set(dart_value) != set(python_value):
            mismatches.append(
                f"{path}: разные наборы полей"
            )
            return

        for key in dart_value:
            compare_values(
                f"{path}.{key}",
                dart_value[key],
                python_value[key],
            )
        return

    if isinstance(dart_value, (int, float)) and isinstance(
        python_value, (int, float)
    ):
        checked += 1
        difference = abs(dart_value - python_value)

        if difference > tolerance:
            mismatches.append(
                f"{path}: Dart={dart_value}, "
                f"Python={python_value}, "
                f"разница={difference}"
            )
        return

    checked += 1

    if dart_value != python_value:
        mismatches.append(
            f"{path}: Dart={dart_value}, "
            f"Python={python_value}"
        )


for index, (dart_item, python_item) in enumerate(
    zip(dart_results, python_results)
):
    label = (
        f"{dart_item.get('instrument', index)} "
        f"{dart_item.get('timeframe', '')}"
    )

    compare_values(label, dart_item, python_item)


print("NEXORA: проверка совместимости Dart и Python")
print(f"Проверено значений: {checked}")

if mismatches:
    print(f"Найдено расхождений: {len(mismatches)}")
    for mismatch in mismatches:
        print("РАСХОЖДЕНИЕ:", mismatch)
else:
    print("РАСХОЖДЕНИЙ НЕТ.")
    print("Все показатели совпадают.")
