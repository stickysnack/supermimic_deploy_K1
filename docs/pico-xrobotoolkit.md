# PICO / XRoboToolkit 接入说明

本项目不复制 PICO 私有 SDK，而是定义一个稳定的桥接边界。接收端可以继续
使用 Sonic 中的 XRoboToolkit 程序，部署端只需要把每个新鲜消息转换为：

```python
MotionFrame(
    timestamp=t,
    joint_position=q_k1,       # [22], K1 IsaacLab 顺序
    joint_velocity=qd_k1,      # [22]
    root_quat_wxyz=quat,       # [4], wxyz
)
```

操作侧保持与 Sonic 相同的流程：PC Service 指向部署端地址，打开 **Full body**
和 **Send**，确认接收端时间戳持续更新。桥接器不得阻塞 50 Hz 策略循环；没有
新帧时应返回 `None`，由上层记录丢帧并执行安全策略。

本仓库目前提供接口定义和字段约定，未包含厂商协议解析器。这样可以避免提交
私有依赖、设备地址和校准数据；需要真机运行时，应在本地添加一个实现
`MotionSource.next()` 的适配器。
