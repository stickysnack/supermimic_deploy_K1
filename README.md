# SuperMimic Deploy K1

Booster K1 上的 SuperMimic 推理与部署模板，采用与 Sonic-K1 相近的 50 Hz
控制循环，并预留 PICO XRoboToolkit 全身遥操作输入适配层。

## 支持范围

- MuJoCo 离线回放：无需机器人或 ROS2。
- Booster K1 ROS2 低层接口：默认只建议先使用 `--dry-run`。
- 策略输入：K1 的 720 维历史观测 + 540 维动作目标，输出 22 个关节动作。
- PICO/XRoboToolkit：支持“PC Service 地址 + Full body + Send”这类全身数据流，
  但具体厂商 SDK 不随仓库分发；通过 `MotionSource` 接口接入已授权的接收程序。

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 仿真回放
python scripts/play_k1.py \
  --checkpoint /path/to/checkpoint \
  --motion /path/to/k1_motion.npz \
  --record runs/demo.mp4

# K1 只读检查（不发送电机命令）
python scripts/deploy_k1.py --backend booster --dry-run \
  --policy /path/to/policy.onnx \
  --plant /path/to/k1_plant.json \
  --motion /path/to/k1_motion.npz \
  --log runs/dry-run.npz
```

实机发送前必须完成站立、低增益、短动作和急停测试；仓库不会默认关闭
倾倒、速度、位置或力矩保护。

## PICO / XRoboToolkit

部署端只依赖以下抽象字段：时间戳、22 关节目标（或完整人体关节流）、
根部姿态和可选根部速度。推荐将 Sonic 的接收程序作为独立进程，
把其输出转换为 `MotionSource.next()` 所需的 K1 参考帧，再交给策略循环。
这样无需校准文件写入本仓库，也不会把 Pico 私有协议或地址提交到 Git。

示例接口见 `supermimic_deploy_k1/motion_source.py`。

## 开源边界

本仓库只整理部署代码、配置模板和接口文档；策略权重、机器人 SDK、
PICO 私有组件、原始动作数据和重定向管线均单独分发或不分发。
训练模型见 [SuperMimic-K1](https://github.com/stickysnack/SuperMimic-K1)。
