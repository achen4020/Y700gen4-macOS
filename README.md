# Y700gen4-macOS

在联想拯救者 Y700 四代国行版（**TB322FC**，骁龙 8 Elite / SM8750P）上原生运行 macOS 27.3.1，并与原厂 Android 16 双系统共存。

*Native macOS 27.3.1 on the Lenovo Legion Y700 Gen 4 (TB322FC), dual-booting with stock Android. Source, patches and build scripts only, no images. If you are an AI agent asked to install this, start with [AGENTS.md](AGENTS.md). Use at your own risk, see the [disclaimer](DISCLAIMER.md#disclaimer).*

本项目把 [miaoyu114514-coder/Y700-macOS](https://github.com/miaoyu114514-coder/Y700-macOS)（TB322FU）适配到 TB322FC。它又基于 [yzddmr6/onepluspad-2pro-macos](https://github.com/yzddmr6/onepluspad-2pro-macos)。绝大部分工作来自这两个项目。

![TB322FC 上运行的 macOS 27.3.1 桌面，打开了“关于本机”](docs/images/desktop.jpg)

*TB322FC 实机截图，2026-12-29。序列号已遮盖。macOS 界面、图标和壁纸的版权归 Apple 及各自所有者，不在本仓库许可证范围内。*

> **这是实验性移植，操作不当可能清空数据或让平板无法开机。**
> - 只在**一台** 16 GB / 512 GB 的 TB322FC 上成功过，**没有在空白机器上从头走通**
> - 需要获取 root、改分区表。首次安装**会清空 Android 用户数据**
> - 仓库不含也不提供 macOS 镜像、联想固件或可直接刷入的文件，没有 Release

## 前提：必须先解锁 bootloader

**没有解锁的平板不能安装，也没有绕过的办法。** 解锁要由机主本人在[联想官网](https://www.zui.com/iunlock)申请。决定之前请看清楚后果：

| 联想公布的后果 | 说明 |
|---|---|
| **失去保修** | 不再适用联想保修政策，不再享受免费维修和退换货 |
| **不可恢复** | 联想说明解锁不可逆，设备无法恢复到锁定状态。因此不要指望刷回原厂系统就能恢复保修 |
| **清空数据** | 解锁会删除全部应用、数据和设置 |
| **失去系统更新** | 不能再用系统更新（FOTA）升级到新版 ZUI |
| **硬件风险自负** | 联想提示第三方系统可能导致设备工作异常，甚至因过热损坏硬件，相关损失联想不负责 |

此外，解锁后的安全性会下降，银行、支付、游戏或版权视频类应用也可能拒绝运行或降低画质。这是 Android 设备解锁后的常见情况，本项目没有逐个测试。

**还在保修期内、只有这一台主力平板，或不能接受以上任何一条，请不要继续。** 解锁和 root 的步骤见[安装说明](docs/INSTALL.md#0-解锁和-root)。

## 让 AI 帮你安装

需要一台 Apple Silicon Mac、Docker Desktop、`adb`、`fastboot`，以及能在 Mac 上执行命令的 AI 编程助手。目前的脚本只在 Apple Silicon Mac 上用过。

```sh
git clone https://github.com/achen4020/Y700gen4-macOS.git
cd Y700gen4-macOS
```

在这个目录里启动 AI 助手，把下面这段发给它：

```text
请先完整阅读 DISCLAIMER.md、AGENTS.md 和 docs/INSTALL.md，再读 docs/NOTES.md。
先把免责声明的要点告诉我，等我明确接受后再继续。
然后只做只读检查，告诉我这台平板是否已解锁、是否符合条件、缺哪些文件、哪些步骤会清空数据。
如果还没有解锁，先向我说明失去保修、清空数据等后果，不要替我解锁。
没有我的明确同意，不要重启平板、写分区、刷 boot 或修改脚本里的检查。
```

## 功能现状

| 功能 | 状态 |
|---|---|
| 桌面、Metal 图形加速、触控、屏幕键盘 | 可用 |
| 2 倍缩放、自动旋转、声音 | 可用 |
| H.264 / HEVC 硬件编解码 | 可用。720p 逐帧核对正确 |
| Wi-Fi、USB 外设、SD 卡 | 可用。接外设时要拔掉连电脑的数据线 |
| 充电与电量显示 | 可用。充电上限功能无效，快充头未测 |
| 睡眠与唤醒 | 可用，只能用电源键唤醒。**待机耗电高**，实测每小时约掉 2% |
| 开机选择 macOS / Android | 可用，默认 Android，倒计时 10 秒。可选[触摸启动菜单](docs/INSTALL.md#触摸启动菜单可选)，刚完成首次启动，用户确认触摸正常 |
| 静止画面降到 30 Hz | 实验性，默认关闭。省电效果未测，见[技术笔记](docs/NOTES.md#静止画面降到-30-hz) |
| 状态栏显示 CPU、GPU、机身温度 | 可用 |
| 蓝牙配对、麦克风、摄像头、关机充电、Apple 账户 | 未测或未适配 |

**已知问题**

- **待机耗电高，未解决。** 睡眠时芯片没有进入深度断电，13.7 小时掉了 28% 的电。过夜不用时建议关机或接充电器。原因见[技术笔记](docs/NOTES.md#睡眠和待机耗电)
- **曾经丢失一个 CPU 核心，平板自动重启，尚不能确认已解决。** 在上游 v1.0.0 组合的两次启动中出现过 1 次，未保存的内容会丢。换用 v1.0.1、v1.1.0 组合后还没有再出现，但观察时间很短。详见[排查记录](docs/NOTES.md#偶尔丢失-cpu-核心后自动重启)
- 换用 v1.1.0 内核后，连续运行过 25.5 小时，没有自动重启，睡眠唤醒测过一次。声音、旋转和蓝牙尚未重新测试。更稳妥的选择是 v0.17.0 内核的组合，见[安装说明](docs/INSTALL.md#6-构建启动文件)
- 系统卷和启动文件必须成对使用，不能用系统自带的“软件更新”升级

## 目录

| 位置 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | 给 AI 助手的规则：先读什么、哪些操作必须先问机主 |
| [DISCLAIMER.md](DISCLAIMER.md) | 免责声明（中文、英文） |
| [docs/INSTALL.md](docs/INSTALL.md) | 从检查机型到双系统启动的完整步骤，以及恢复方法 |
| [docs/NOTES.md](docs/NOTES.md) | TB322FC 与 TB322FU 的差异、改动原因、踩坑和实测数据 |
| [docs/UPSTREAM.md](docs/UPSTREAM.md) | 用到的上游版本和取舍 |
| [patches/](patches/) | 对 miaoyu 源码 `29b27ce` 的全部改动 |
| [docker/](docker/) | 构建环境和构建入口 |
| [scripts/](scripts/) | 制作镜像、分区、写入、读回核对、调试 |
| [tests/](tests/) | 视频解码、Wi-Fi、exFAT 等测试 |

## 免责声明

**本项目按现状提供，不作任何保证，使用后果由你自行承担。** 在适用法律允许的范围内，作者和贡献者不对设备损坏、数据丢失、失去保修或其他任何损失负责，包括由 AI 助手操作造成的损失。作者不提供 macOS 和固件，不承诺技术支持或救砖，也与任何付费刷机、成品镜像无关。

安装前请阅读完整的[免责声明](DISCLAIMER.md)。不接受请不要使用。

## 许可与致谢

本仓库原创内容使用 [BSD-2-Clause-Patent](LICENSE)，第三方内容沿用各自的许可证，见 [NOTICE](NOTICE)。构建产物含 Apple、联想、高通的文件，**只能在自己的设备上使用，不得分发**。请自行确认在你所在地区运行 macOS 的许可条件。

感谢 yzddmr6、miaoyu114514-coder、UniXNU、Droid-VM、lenzhang 以及上游 NOTICE 中列出的所有贡献者。本项目与 Apple、联想、高通、一加没有关联。
