# Virtual IR Remote

A Home Assistant integration that turns MQTT infrared blasters into remote
entities. Each blaster has one remote, with named commands grouped by device,
such as a fan or TV. Supports NEC48 commands and raw IR signals.

## Requirements

- Home Assistant Core **2026.10.0 or newer**.
- An MQTT device with exactly one enabled infrared emitter entity.
- Known IR commands or timings. Signal capture and learning are not supported.

## Installation

1. In HACS, open **Custom repositories** and add
   [DoomishFox/ha-virtual-ir-remote](https://github.com/DoomishFox/ha-virtual-ir-remote)
   as an **Integration**.
2. Download **Virtual IR Remote** and restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration**, select
   **Virtual IR Remote**, and choose your MQTT IR blaster.

For manual installation, copy `custom_components/virtual_ir_remote` into your
Home Assistant configuration's `custom_components` directory, then restart.

## Configuration

On the integration page, select **Add command** under your remote. Enter a device
name (for example, `Fan`), a command name (`power`), and a command definition in
the YAML editor. Use **Add remote** to connect another blaster.

### NEC48

Supply an address and exactly two command bytes, each an integer from 0 to 255:

```yaml
protocol: nec48
bytes:
  address: 1
  command: [3, 3]
```

### Raw signals

Supply a positive carrier frequency in Hertz and nonzero integer timings in
microseconds. Timings must alternate positive marks and negative spaces,
starting with a mark:

```yaml
protocol: raw
bytes:
  frequency: 38000
  timings: [9000, -4500, 562, -1687, 562]
```

For [Flipper Zero raw signals](https://developer.flipper.net/flipperzero/doxygen/infrared_file_format.html),
copy `frequency` and convert `data` to a list, negating every second duration.
For example, `9000 4500 562` becomes `[9000, -4500, 562]`. Duty cycle is not
supported. Carrier frequency support depends on your emitter.

### Power actions

Optionally assign commands to **Turn on** and **Turn off**. A toggle command can
serve both actions, but it still toggles power—the integration does not track
the appliance's actual state.

## Usage

Send a named command, replacing the entity ID with your remote's:

```yaml
action: remote.send_command
target:
  entity_id: remote.bedroom_ir_sender
data:
  device: Fan
  command: power
```

Use `num_repeats` and `delay_secs` to control repetition and spacing.

For an assigned power action:

```yaml
action: remote.turn_on
target:
  entity_id: remote.bedroom_ir_sender
data:
  activity: Fan
```

Use `remote.turn_off` for the off command. You can omit `activity` when only one
device has power assignments. If the emitter is unavailable, its remote is also
unavailable.

## Development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run:

```sh
uv sync --locked
uv run --locked pytest --cov --cov-report=term-missing
uv run --locked ruff check .
```

Tests use `pytest-homeassistant-custom-component` with mocked MQTT; no broker
or Home Assistant Core checkout is required. After changing dependencies, run
`uv lock` and commit both `pyproject.toml` and `uv.lock`.

The locked test harness uses Core **2026.9.3**, below the HACS minimum. Upgrading
it awaits a harness release targeting **2026.10.0**; the current baseline does
not verify compatibility with that minimum.

Protocol implementations live in `custom_components/virtual_ir_remote/protocols/`.
Each module validates its own fields and provides an encoder implementing
`infrared_protocols.commands.Command`.

## License

Developed with GPT-5.6 Sol and GPT-6 Astra because I was tired of navigating HA's abysmal documentation.

Project released under [Apache-2.0](LICENSE).
