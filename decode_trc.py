import argparse
import math
import re
from pathlib import Path

import cantools


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decode a PEAK CAN .trc log with a DBC file."
    )
    parser.add_argument(
        "--trc",
        required=True,
        help="Path to the PEAK .trc log file.",
    )
    parser.add_argument(
        "--dbc",
        required=True,
        help="Path to the DBC file used for decoding.",
    )
    parser.add_argument(
        "--no-unknown",
        action="store_true",
        help="Hide frames that are not present in the DBC.",
    )
    parser.add_argument(
        "--message-name",
        action="append",
        default=[],
        help=(
            "Only show decoded frames whose DBC message name matches this value. "
            "Can be passed multiple times or as a list delimited by ',' or '|'."
        ),
    )
    parser.add_argument(
        "--signal-name",
        action="append",
        default=[],
        help=(
            "Only show these decoded signal names. Can be passed multiple times "
            "or as a list delimited by ',' or '|'."
        ),
    )
    return parser.parse_args()


def format_value(value):
    if isinstance(value, float):
        if math.isfinite(value):
            return f"{value:.6g}"
        return str(value)
    return str(value)


def parse_message_names(values: list[str]) -> set[str]:
    names: set[str] = set()
    for value in values:
        for item in re.split(r"[|,]", value):
            name = item.strip()
            if name:
                names.add(name)
    return names


def parse_trc_line(line: str):
    stripped = line.strip()
    if not stripped or stripped.startswith(";"):
        return None

    parts = stripped.split()
    if len(parts) < 7:
        return None

    try:
        message_number = int(parts[0])
        time_offset_ms = float(parts[1])
    except ValueError:
        return None

    frame_type = parts[2]
    arbitration_id = int(parts[3], 16)
    direction = parts[4]
    dlc = int(parts[5])
    data_bytes = bytes(int(byte, 16) for byte in parts[6 : 6 + dlc])

    return {
        "message_number": message_number,
        "time_offset_ms": time_offset_ms,
        "frame_type": frame_type,
        "arbitration_id": arbitration_id,
        "direction": direction,
        "dlc": dlc,
        "data": data_bytes,
    }


def decode_log(
    trc_path: Path,
    dbc_path: Path,
    hide_unknown: bool,
    message_names: set[str],
    signal_names: set[str],
) -> int:
    database = cantools.database.load_file(str(dbc_path))
    message_name_width = max(len(message.name) for message in database.messages) + 1
    decoded_count = 0

    with trc_path.open("r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            frame = parse_trc_line(raw_line)
            if frame is None:
                continue

            prefix = (
                f"#{frame['message_number']:>6} "
                f"{frame['time_offset_ms']:>12.3f} ms "
                f"{frame['direction']:>2} "
                f"0x{frame['arbitration_id']:03X}"
            )

            try:
                message = database.get_message_by_frame_id(frame["arbitration_id"])
            except KeyError:
                if not hide_unknown and not message_names:
                    data_hex = " ".join(f"{byte:02X}" for byte in frame["data"])
                    print(f"{prefix} UNKNOWN [{frame['dlc']}] {data_hex}")
                continue

            if message_names and message.name not in message_names:
                continue

            decoded = message.decode(frame["data"], decode_choices=True)
            if signal_names:
                decoded = {
                    name: value
                    for name, value in decoded.items()
                    if name in signal_names
                }
                if not decoded:
                    continue

            signals = ", ".join(
                f"{name}={format_value(value)}" for name, value in decoded.items()
            )
            print(f"{prefix} {message.name:<{message_name_width}}: {signals}")
            decoded_count += 1

    return decoded_count


def main() -> int:
    args = parse_args()
    trc_path = Path(args.trc)
    dbc_path = Path(args.dbc)

    if not trc_path.is_file():
        raise SystemExit(f"TRC file not found: {trc_path}")
    if not dbc_path.is_file():
        raise SystemExit(f"DBC file not found: {dbc_path}")

    message_names = parse_message_names(args.message_name)
    signal_names = parse_message_names(args.signal_name)
    decoded_count = decode_log(
        trc_path,
        dbc_path,
        hide_unknown=args.no_unknown,
        message_names=message_names,
        signal_names=signal_names,
    )
    print(f"\nDecoded {decoded_count} frame(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
