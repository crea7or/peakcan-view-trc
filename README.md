# PEAK CAN TRC Decoder

`decode_trc.py` decodes a PEAK CAN `.trc` log with a supplied DBC file and prints decoded CAN messages to the console.

The script is intended for logs exported from PEAK PCAN-View text `.trc` files. It uses the DBC to:

- match CAN frame IDs to message names
- decode signal bit fields
- apply DBC scaling such as factor and offset
- decode choice values and enumerations when available

## Requirements

- Python 3
- `cantools`

Install dependency if needed:

```shell
pip install cantools
```

## Usage

Basic usage:

```shell
python .\decode_trc.py --trc .\logs.03.04.26.trc --dbc .\CANFD_V6.1.0_20251206.dbc
```

Arguments:

- `--trc`
  Path to the PEAK `.trc` log file.

- `--dbc`
  Path to the DBC file used for decoding.

- `--no-unknown`
  Hides frames that are not found in the DBC.

- `--message-name`
  Filters decoded output by DBC message name.

- `--signal-name`
  Filters decoded output by signal name and prints only matching signals.

## Message Name Filtering

You can filter by one or more DBC message names.

Single message:

```shell
python .\decode_trc.py --trc .\logs.03.04.26.trc --dbc .\CANFD_V6.1.0_20251206.dbc --message-name ADCU_ACC_02
```

Multiple messages with repeated option:

```shell
python .\decode_trc.py --trc .\logs.03.04.26.trc --dbc .\CANFD_V6.1.0_20251206.dbc --message-name ADCU_ACC_02 --message-name VCU_MCU_03
```

Multiple messages separated with `,`:

```shell
python .\decode_trc.py --trc .\logs.03.04.26.trc --dbc .\CANFD_V6.1.0_20251206.dbc --message-name "ADCU_ACC_02,VCU_MCU_03"
```

When `--message-name` is used, only matching decoded messages are printed.

## Signal Name Filtering

You can also filter individual signals and print only those signals from decoded messages.

Single signal:

```shell
python .\decode_trc.py --trc .\ent_logs.03.04.26.trc --dbc .\ATOM_CANFD_Matrix_ET_V6.1.0_20251206_IVI_SFI.dbc --signal-name VCU_ActualGear
```

Signal filter together with message filter:

```shell
python .\decode_trc.py --trc .\ent_logs.03.04.26.trc --dbc .\ATOM_CANFD_Matrix_ET_V6.1.0_20251206_IVI_SFI.dbc --message-name VCU_MCU_03 --signal-name VCU_ActualGear
```

Multiple signals with repeated option:

```shell
python .\decode_trc.py --trc .\ent_logs.03.04.26.trc --dbc .\ATOM_CANFD_Matrix_ET_V6.1.0_20251206_IVI_SFI.dbc --signal-name VCU_ActualGear --signal-name MessageCounter_095
```

Multiple signals separated with `|`:

```shell
python .\decode_trc.py --trc .\ent_logs.03.04.26.trc --dbc .\ATOM_CANFD_Matrix_ET_V6.1.0_20251206_IVI_SFI.dbc --signal-name "VCU_ActualGear|MessageCounter_095"
```

Multiple signals separated with `,`:

```shell
python .\decode_trc.py --trc .\ent_logs.03.04.26.trc --dbc .\ATOM_CANFD_Matrix_ET_V6.1.0_20251206_IVI_SFI.dbc --signal-name "VCU_ActualGear,MessageCounter_095"
```

When `--signal-name` is used:

- only matching signals are printed
- messages with no matching signals are skipped
- it can be combined with `--message-name`

## Output Format

Example output:

```text
#     1        3.007 ms Rx 0x0E0 ADCU_ACC_02: Checksum_0E0=180, MessageCounter_0E0=0, ADCU_ACC_Mode=Off
```

Output fields:

- log message number from the `.trc` file
- time offset in milliseconds
- direction (`Rx` or `Tx`)
- CAN arbitration ID
- DBC message name
- decoded signal values

If a frame is not present in the DBC and `--no-unknown` is not used, it is shown as `UNKNOWN` with raw data bytes.

## Notes

- The script applies normal DBC decoding rules including scaling, factor, and offset.
- Enumerated values from the DBC are shown as text when available.
- The script reads standard PEAK PCAN-View text `.trc` logs.
