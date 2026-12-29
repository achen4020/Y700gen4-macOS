# 给 AI 助手的说明

你可能被要求把 macOS 安装到机主的联想 Y700 四代上。先读完本文件和 [docs/INSTALL.md](docs/INSTALL.md)，再执行任何命令。用机主使用的语言交流。

## 先判断能不能做

以下任何一条不满足就停下来告诉机主，**不要改脚本绕过**：

| 条件 | 要求 |
|---|---|
| 机型 | `ro.product.model` 为 `TB322FC`。TB322FU 请用 miaoyu 的原项目 |
| 存储 | `/dev/block/sda` 为 507,376,566,272 字节（512 GB 版）。其他容量的分区位置都不同，未适配 |
| 系统 | Android 16，当前槽位 `_b`。只在 ZUXOS 1.5.10.294 上验证过 |
| Bootloader | 已解锁，通过联想官方渠道办理 |
| root | `adb shell su -c id` 返回 `uid=0`。原机用的是 KernelSU |
| 恢复手段 | 机主有与当前版本一致的原厂固件，并知道如何进入 fastboot |

## 必须先得到机主同意的操作

每次都要单独说明**做什么、影响哪个分区、会丢失什么、怎么恢复**，等机主明确同意后再执行。同意一项不等于同意后面的步骤。

1. 重启平板或进入 fastboot
2. 写入分区表。缩小 `userdata` 会**清空 Android 用户数据**
3. 写入 `macos_esp`、`macos_nvram`、`macos` 分区
4. 刷写 `boot_b`
5. 删除备份、Docker 数据卷 `y700-build-root` 或机主的任何文件

## 不能做的事

- 不删除、不放宽脚本里的检查：机型、槽位、容量、分区起止、SHA-256、读回核对。校验不符说明输入与验证过的不同，应停下来查原因
- 不改写 `boot_b` 以外的 Android 启动分区，不擦除 `boot`，不重锁 bootloader
- 不把只用于内存启动的镜像（`out/step2/`）刷进任何分区
- 不使用一加、TB322FU 或别人平板的分区表、固件、传感器校准、身份文件
- 不用 `python -O` 运行脚本，它会关掉断言检查
- 不上传或公开 `out/`、`src/backups/`、`src/device_info/`、`src/inputs/`、`logs/`。里面有本机身份、校准数据、专有固件和 Apple 文件
- 不把序列号、备份或日志原文发到 issue 或外部服务

## 工作方式

- 先做只读检查并汇报，再给出计划
- 每一步都保存日志，看退出码，也看输出里的 `verified`、`PASS` 或 `STOP`
- 写入前确认电量充足，数据线直连电脑
- 写入后必须从闪存读回核对，现有脚本都会这样做
- 说清楚哪些是实测、哪些是推断。[安装说明](docs/INSTALL.md)中标了**未复验**的步骤要特别提醒机主
- 出现预料之外的状态就停下来。不要重启“试试看”：分区写到一半时重启可能让情况更糟

## 代码结构

- `src/` 不在仓库里，由上游源码加 `patches/tb322fc.patch` 得到。改动后用 `sh scripts/make_patch.sh` 重新导出补丁
- 构建都在 Docker 数据卷 `y700-build-root` 中进行，容器里对应 `/root`。源码副本在 `/root/project`，改了 `src/` 要先运行 `docker/metal.sh sync`
- 产物在 `out/`，日志建议放 `logs/`，两者都被 `.gitignore` 忽略
- `scripts/pins.py` 把你自己构建的镜像摘要记录到 `out/pins.json`。启动和刷写脚本只接受登记过的镜像
