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

## 从仿真到真机

推荐按下面的顺序执行，任何一步失败都不要跳过安全检查：

```mermaid
flowchart LR
  A[下载策略与 k1_plant.json] --> B[MuJoCo 回放]
  B --> C[Booster dry-run]
  C --> D[站立保持与急停]
  D --> E[短动作/低增益]
  E --> F[完整动作]
  P[PICO XRoboToolkit] --> Q[MotionSource 适配器]
  Q --> B
  Q --> C
```

1. **准备文件**：下载 SuperMimic-K1 Release 中的策略权重，并准备匹配的
   `k1_plant.json` 和 K1 `.npz` 动作。策略必须是 22 关节、720 历史观测、
   540 维目标输入的版本。
2. **先跑仿真**：确认动作文件能完整播放，再检查关节顺序、起始姿态和
   参考帧频率。仿真回放不会连接机器人。
3. **再跑 dry-run**：`--dry-run` 只读取 `/low_state`、构造观测并记录目标，
   不切换机器人模式，也不发布电机命令。
4. **低风险真机测试**：由操作员扶持机器人，先站立保持，再运行很短的、
   从站立姿态开始的动作。保留位置、速度、力矩、倾角和 watchdog 保护。
5. **完整动作**：只有短动作通过且急停验证完成后，才移除 `--dry-run`。

### 常见检查

| 现象 | 优先检查 |
| --- | --- |
| `missing policy/plant` | `--onnx`、`--plant` 路径及策略输入维度 |
| 关节方向相反 | `joint_order_isaaclab` 与 `joint_order_mujoco` 映射 |
| 起步即倒 | 动作首帧是否接近站立、参考 yaw 是否正确、保护阈值 |
| PICO 无数据 | PC Service 地址、Full body、Send、时间戳新鲜度 |

实机发送前必须完成站立、低增益、短动作和急停测试；仓库不会默认关闭
倾倒、速度、位置或力矩保护。

## PICO / XRoboToolkit

部署端只依赖以下抽象字段：时间戳、22 关节目标（或完整人体关节流）、
根部姿态和可选根部速度。推荐将 Sonic 的接收程序作为独立进程，
把其输出转换为 `MotionSource.next()` 所需的 K1 参考帧，再交给策略循环。
这样无需校准文件写入本仓库，也不会把 Pico 私有协议或地址提交到 Git。

示例接口见 `supermimic_deploy_k1/motion_source.py`。
完整字段和操作说明见 [`docs/pico-xrobotoolkit.md`](docs/pico-xrobotoolkit.md)。

## 开源边界

本仓库只整理部署代码、配置模板和接口文档；策略权重、机器人 SDK、
PICO 私有组件、原始动作数据和重定向管线均单独分发或不分发。
训练模型见 [SuperMimic-K1](https://github.com/stickysnack/SuperMimic-K1)。
