import argparse
import json
import sys


OPCODES = {
    "load_const": 53,
    "read_mem": 6,
    "write_mem": 41,
    "gt": 29,
}

INSTRUCTION_SPECS = {
    53: {"size": 5, "fields": [("A", 0, 6), ("B", 6, 19), ("C", 25, 11)]},
    6: {"size": 4, "fields": [("A", 0, 6), ("B", 6, 11), ("C", 17, 11)]},
    41: {"size": 4, "fields": [("A", 0, 6), ("B", 6, 11), ("C", 17, 11)]},
    29: {"size": 5, "fields": [("A", 0, 6), ("B", 6, 11), ("C", 17, 11), ("D", 28, 11)]},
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
        help="Режим тестирования: вывести байтовое представление команд",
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


def encode_instruction(instr, line_number):
    opcode = instr["A"]
    if opcode not in INSTRUCTION_SPECS:
        raise ValueError(f"Неизвестный код операции {opcode} в инструкции #{line_number}")

    spec = INSTRUCTION_SPECS[opcode]
    bit_acc = 0

    for field_name, offset, width in spec["fields"]:
        if field_name not in instr:
            raise ValueError(f"Отсутствует поле '{field_name}' в инструкции #{line_number}")
        val = int(instr[field_name])
        max_val = (1 << width) - 1
        if val < 0 or val > max_val:
            raise ValueError(
                f"Значение поля '{field_name}'={val} выходит за пределы {width} бит (0..{max_val}) в инструкции #{line_number}"
            )
        bit_acc |= val << offset

    return bit_acc.to_bytes(spec["size"], byteorder="little")


def encode_program(ir):
    encoded_instructions = []
    for idx, instr in enumerate(ir, start=1):
        encoded_instructions.append(encode_instruction(instr, idx))
    return encoded_instructions


def format_bytes_hex(data):
    return ", ".join(f"0x{b:02X}" for b in data)


def main(argv=None):
    args = parse_args(argv)

    with open(args.source_path, "r", encoding="utf-8") as f:
        program_data = json.load(f)

    ir = assemble_to_ir(program_data)
    encoded_instructions = encode_program(ir)
    binary_data = b"".join(encoded_instructions)

    with open(args.output_path, "wb") as out_f:
        out_f.write(binary_data)

    print(f"Размер двоичного файла: {len(binary_data)} байт")

    if args.test:
        for instr_bytes in encoded_instructions:
            print(format_bytes_hex(instr_bytes))

    return 0


if __name__ == "__main__":
    sys.exit(main())