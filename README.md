# Virtual IR Remote

A basic Home Assistant integration to create virtual remote entities for MQTT infrared blasters. Each blaster has one remote, with named commands grouped by device, such as a fan or TV.

## Requirements

- Home Assistant Core **2026.10.0 or newer**.
- An MQTT device with exactly one enabled infrared emitter entity.
- Known IR commands or timings. Signal capture and learning are not supported.

## Installation

1. In Home Assistant settings, open **Marketplace** and add
   [DoomishFox/ha-virtual-ir-remote](https://github.com/DoomishFox/ha-virtual-ir-remote) **from link**.
3. Go to **Settings → Devices & services**, select **Virtual IR Remote**, and configure your MQTT IR blaster.

## Configuration

On the integration page, use **Add remote** to connect a blaster.

Under your remote, select **Add command** and enter a device name (for example, `Fan`), a command name (`power`), and a command definition in the YAML editor.

### YAML editor

Currently commands are defined using YAML because I could not think of a better UX. The command object contains a `protocol` field and `bytes` object. **The `bytes` object may vary depending on the protocol.**

```yaml
protocol: raw
bytes:
  frequency: 38000
  timings: [9000, -4500, 562, -1687, 562]
```

### Supported protocols

1. Raw timings (`raw`): array of timing values in microseconds conforming to the [home assistant infrared-protocols package](https://github.com/home-assistant-libs/infrared-protocols). Timings must alternate positive marks and negative spaces,
starting with a mark.
   #### Bytes object schema
   ```yaml
   frequency: 38000
   timings: [9000, -4500, 562, -1687, 562]
   num_repeats: 0   # OPTIONAL, number of additional repeats of the raw timings
   delay_secs: 0.5  # OPTIONAL, seconds between repeats
   ```
2. NEC48 (`nec48`): variant of the NEC protocol, but using 48-bits.
   #### Bytes object schema
   ```yaml
   address: 1
   command: [3, 3]
   num_repeats: 0   # OPTIONAL, number of additional repeats ensuring standard NEC frame gap times.
   ```

Protocol implementations live in `custom_components/virtual_ir_remote/protocols/`. Each module validates its own fields and provides an encoder implementing `infrared_protocols.commands.Command`. NEC48 implementation inherits as much as it can from `infrared_protocols.commands.nec`. 

### Power actions

Commands can be assigned to **Turn on** and **Turn off**. Sending a toggle action to the remote entity can serve both actions. The integration does not track the appliance's actual state.

### Flipper Zero IR file RAW format

For [Flipper Zero raw signals](https://developer.flipper.net/flipperzero/doxygen/infrared_file_format.html), copy `frequency` and convert `data` to a list, negating every second duration. For example, `9000 4500 562` becomes `[9000, -4500, 562]`. Duty cycle is not supported. Carrier frequency support depends on your emitter.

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

Use `remote.turn_off` for the off command. You can omit `activity` when only one device has power assignments. If the emitter is unavailable, its remote is also unavailable.

## Development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run:

```sh
uv sync --locked
uv run --locked pytest --cov --cov-report=term-missing
uv run --locked ruff check .
```

Tests use `pytest-homeassistant-custom-component` with mocked MQTT; no broker or Home Assistant Core checkout is required. After changing dependencies, run `uv lock` and commit both `pyproject.toml` and `uv.lock`.

The locked test harness uses Core **2026.9.3**, below the HACS minimum. Upgrading it awaits a harness release targeting **2026.10.0**; the current baseline does not verify compatibility with that minimum.

## License

Developed with some help from GPT-5.6 Sol and GPT-6 Astra because I was tired of navigating HA's abysmal documentation.

Project released under [Apache-2.0](LICENSE).
