import argparse
import json
import sys


OPCODES = {
    "load_const": 53,
    "read_mem": 6,
    "write_mem": 41,
    "gt": 29,
}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Ассемблер для УВМ"
    )
    parser.add_argument(
        "source_path",
        help="Путь к исходному файлу с текстом программы (JSON)",
    )
    parser.add_argument(
        "output_path",
        help="Путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования: вывести внутреннее представление команд",
    )
    return parser.parse_args(argv)


def translate_instruction(raw_instr, line_number):
    if not isinstance(raw_instr, dict):
        raise ValueError(f"Инструкция #{line_number} должна быть объектом JSON")

    op_name = raw_instr.get("op")
    if op_name not in OPCODES:
        raise ValueError(f"Неизвестная операция '{op_name}' в инструкции #{line_number}")

    opcode = OPCODES[op_name]

    if op_name == "load_const":
        if "value" not in raw_instr or "addr" not in raw_instr:
            raise ValueError(f"Для '{op_name}' нужны поля 'value' и 'addr' (инструкция #{line_number})")
        return {
            "A": opcode,
            "B": int(raw_instr["value"]),
            "C": int(raw_instr["addr"]),
        }

    if op_name in ("read_mem", "write_mem"):
        if "b" not in raw_instr or "c" not in raw_instr:
            raise ValueError(f"Для '{op_name}' нужны поля 'b' и 'c' (инструкция #{line_number})")
        return {
            "A": opcode,
            "B": int(raw_instr["b"]),
            "C": int(raw_instr["c"]),
        }

    if op_name == "gt":
        if "b" not in raw_instr or "c" not in raw_instr or "d" not in raw_instr:
            raise ValueError(f"Для '{op_name}' нужны поля 'b', 'c' и 'd' (инструкция #{line_number})")
        return {
            "A": opcode,
            "B": int(raw_instr["b"]),
            "C": int(raw_instr["c"]),
            "D": int(raw_instr["d"]),
        }

    raise ValueError(f"Необработанная операция '{op_name}'")


def assemble_to_ir(program_data):
    if not isinstance(program_data, list):
        raise ValueError("Корневой элемент программы в JSON должен быть списком инструкций")

    ir = []
    for idx, instr in enumerate(program_data, start=1):
        ir.append(translate_instruction(instr, idx))
    return ir


def format_instruction_fields(instr):
    parts = [f"A={instr['A']}", f"B={instr['B']}", f"C={instr['C']}"]
    if "D" in instr:
        parts.append(f"D={instr['D']}")
    return ", ".join(parts)


def main(argv=None):
    args = parse_args(argv)

    with open(args.source_path, "r", encoding="utf-8") as f:
        program_data = json.load(f)

    ir = assemble_to_ir(program_data)

    with open(args.output_path, "wb") as out_f:
        pass

    if args.test:
        for instr in ir:
            print(format_instruction_fields(instr))

    return 0


if __name__ == "__main__":
    sys.exit(main())