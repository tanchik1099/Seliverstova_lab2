# Лабораторная работа № 2

Вариант 69: Tapestry и Ping-pong, 1400 узлов, 16950 запросов на конфигурацию, 7% отказов. Три сценария, 101700 запросов.

## Воспроизведение

```sh
python3 -m pip install -r requirements.txt
python3 simulator.py
python3 analysis.py
python3 improve.py
```

config.json содержит параметры. simulator.py создаёт results.csv; analysis.py создаёт summary.csv; improve.py строит 17 графиков с русскими подписями и recovery.csv. Модель упрощённая, задержки модельные. Исходные данные и графики генерируются локально указанными командами.
