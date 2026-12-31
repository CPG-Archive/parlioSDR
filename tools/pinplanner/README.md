# parlioSDR pin planner

![pinplaner](/www/pinplaner.png)

Qt tool to wire a DAC to a board. It reads the boards and DACs of this repository, lets you change the wiring
graphically or in a table, checks it, and generates the files needed to build the firmware.

```console
pip install PySide6
python3 tools/pinplanner/pinplanner.py
```

Python 3.9 or newer. To use the **Build** button, start the tool from an ESP-IDF terminal. ***That terminal has its own
Python environment, so run the two commands above inside it (`python -m pip install PySide6`)***. Without the button
the tool works with any Python; copy the build command from the status bar.

![pinplaner_build_manual](/www/pinplaner_build_manual.png)

Users with older CPUs, where newest PySide6 and its dependencies are not supported by the CPU architecture, you can install an older version to use the pin planner; the easiest way to do this is with a package manager like uv:

```console
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"
uv --version
uv python install 3.11
uv venv --python 3.11 .venv311
source .venv311/bin/activate
uv pip install PySide6==6.5.3
python tools/pinplanner/pinplanner.py
```
Even in this non-ESP-IDF environment, you must use the build instructions from the status field to compile your project into firmware.

## Use
1. Choose board and DAC, give the project a name (`a-z`, `0-9`, `_`).
2. Drag from a DAC pin to a GPIO (or the other way round), or choose the GPIO in the table. A GPIO that is already
   in use is swapped. Right click on a DAC pin disconnects it. Ctrl + mouse wheel zooms.
3. **Save + generate** writes `projects/<name>/`. Errors block this, warnings do not.
4. **Build**, or run the command shown in the status bar. The build goes to `build_<name>/`; flash it with
   `idf.py -B build_<name> -p YOUR_PORT flash monitor`.

Choosing another board loads that board's default wiring.

## What is generated
| File | Content |
|---|---|
| `projects/<name>/project.json` | board, DAC and wiring (the source; keep it in git) |
| `projects/<name>/board.h` | the board's `board.h` with your pins |
| `projects/<name>/sdkconfig.defaults` | selects this `board.h` and the DAC |

The files in `boards/` are not changed. A full `sdkconfig` is not written: ESP-IDF creates it from
`sdkconfig.defaults` plus the project file. It is removed by the tool when the selection changes.

## Checks
Missing or doubly used GPIOs and Ethernet pins are errors. GPIOs that the board uses for something else
(SD card supply, ESP32-C6 reset), the UART0 console, the I/O voltage of GPIO39..48 and GPIOs that are not on a header
give warnings or notes. The checks only know what is listed in `boards/<id>/layout.json` and `board.h`.

Free GPIOs are coloured in the drawing before you connect them:

| Colour | Meaning |
|---|---|
| white | nothing known |
| light blue | has another function (I2C, crystal, amplifier, USB, console, strapping pin, ESP32-C6) - check before use |
| light orange | better keep free (SD card supply, ESP32-C6 reset; `reserved` in `layout.json`) |
| violet | used by Ethernet |

Hover over a pin to read why. White is no guarantee: the entries in `layout.json` come from a targeted search of the
schematics, not from a check of every net.

## New board, new DAC
* **New board** creates `boards/<id>/`. Enter the pin headers as one row per line (`GPIO7 GND`, a plain number
  means GPIO), an empty line starts the next header. Ethernet pins are copied from the chosen existing board; edit
  `board.h` if they differ. SD0.. and DAC_CLK are first placed on the free GPIOs in header order.
* **New DAC** creates `dac/<id>/` (parallel DAC, right-aligned).

Both can be used through a project; no change to `Kconfig` or `CMakeLists.txt` is needed.

## layout.json
The header drawings were transcribed from the header symbols of the schematics (PDF in `boards/<id>/`). They show the pin
numbers, not the physical outline of the board. The ESP32-P4-ETH header follows the Waveshare pinout drawing
(top view, USB-C at the top). Check them against your board before soldering.

## Command line
```console
python3 tools/pinplanner/pinplanner.py --check NAME
python3 tools/pinplanner/pinplanner.py --generate NAME
python3 -m unittest discover -s tools/pinplanner/tests
```
