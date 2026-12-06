# IoT Sensor Node Battery Life: LDO vs Buck

LTspice + Python study of how the choice of voltage regulator and the wake-up interval affect the battery life of a duty-cycled IoT node.

## Method

1. The LTspice model (`iot_node.asc`) represents the battery-side power path. The MCU is a three-state current load: sleep 5 µA, measure 3 mA for 50 ms, transmit 25 mA for 200 ms. One compressed cycle is simulated, and `.step` switches between an LDO and a buck regulator model.
2. `.meas` extracts the average battery current in each state (`iot_node.log`).
3. `analyze.py` scales those currents to any wake-up interval and converts them to battery life (1000 mAh cell, 80% usable).

## LTspice model

![Schematic](schematic.png.png)

## Simulated battery current

![Waveforms](waveforms.png.png)

## Assumptions

| Parameter | Value |
| :--- | :--- |
| Battery | 3.7 V Li-ion, 1000 mAh, 80% usable |
| Output rail | 3.3 V |
| LDO quiescent current | 3 µA |
| Buck quiescent current | 2.5 µA, efficiency 90% (flat) |
| Series resistance Rs | 0.1 Ω |

The regulator models are behavioral placeholders. Replace them with real parts or datasheet efficiency curves before drawing firm conclusions.

## Results

![Battery life](battery_life_ltspice.png.png)

| Wake-up interval | LDO | Buck |
| :--- | ---: | ---: |
| 10 s | 64 days | 64 days |
| 1 min | 355 days | 360 days |
| 10 min | 2010 days | 2088 days |
| 1 hour | 3535 days | 3757 days |

At 3.7 V in, the buck extends battery life by about 4% at a 10 min interval and 6% at 1 hour. The gain is small because an LDO from 3.7 V to 3.3 V is already about 89% efficient. A higher input voltage (such as 4×AA at 6 V) would favor the buck much more.

## Limitations

- Battery self-discharge, temperature and the cell's voltage curve are ignored, so multi-year figures are upper bounds.
- The 90% flat buck efficiency is an assumption. Real efficiency drops at light load, which matters at long sleep intervals.
- LDO dropout is not modeled, so a battery voltage near 3.3 V is not valid.

## Reproduce

```bash
pip install -r requirements.txt
python analyze.py                 # built-in models
python analyze.py iot_node.log    # results from your LTspice run
```
