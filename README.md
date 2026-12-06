# MSE6 NK250 Toolkit（中文）

博世 **MSE 6.0** 摩托车 ECU（已验证软件系列 `F01R00DKA1 / X10404AD48`，18 款 NK250）的中文读写/调校工具包：

- **中文使用教程**：Mse6Reader 0.8.6 + Scanmatik SM2 (J2534) 读写全过程、台架接线图
- **便携启动器源码**：`Start-Mse6Reader`（校验主程序哈希、迁移路径）、`TunerProPortable`（TunerPro 绿色便携启动）
- **NK250 调校中文版 XDF**（TunerPro 定义文件）及其生成脚本
- **校验和修复脚本**：对比原厂基线、定位改动所在的表、重算两组校验和
- **3 个实车测试过的程序**（扭矩 / 放炮）

> ⚠️ **免责声明**：刷写 ECU 可能导致发动机损坏、ECU 变砖、失去保修，改动点火/断油逻辑可能违反当地排放与道路法规。本仓库内容仅供学习研究，**风险自负**，作者不承担任何责任。刷写前务必先读出并保存**你自己 ECU 的完整原厂备份**。

## 目录结构

```
├─ 先看这里_安装与使用.txt
├─ 启动读写软件.cmd / 检查运行环境.cmd / 检查软件完整性.cmd / 打开使用教程.cmd
├─ 01_运行环境安装包/      ← 自行下载 .NET Framework 4.8（见该目录 README）
├─ 02_SM2驱动安装包/       ← 自行下载 Scanmatik 2.21.22 驱动
├─ 03_读写软件/程序文件/    ← Mse6Reader-0.8.6.exe 读写主程序 + Start-Mse6Reader.exe 启动器
├─ 04_新ECU备份/           ← 存放你自己 ECU 的读取备份（已 gitignore）
├─ 05_说明与校验/          ← SHA256SUMS、安装包来源与签名
├─ 06_软件使用教程/         ← HTML / TXT 教程、快速操作卡
├─ 18款NK250已测试程序/     ← 测试过的 BIN + 检查并修校验.py
├─ NK250_调校中文版_XDF/    ← XDF + build_xdf.py
├─ docs/                  ← 台架接线图
└─ src/                   ← 启动器 C# 源码 + build.cmd
```

## 快速开始（Windows 10/11）

1. 下载本仓库（Code → Download ZIP）并解压到可写目录。
2. 从 [Releases](../../releases) 下载 .NET Framework 4.8 和 Scanmatik 驱动安装包，分别放进 `01_运行环境安装包`、`02_SM2驱动安装包`（也可按 [`THIRD_PARTY.md`](THIRD_PARTY.md) 去官网下载）。
3. 读写主程序 `Mse6Reader-0.8.6.exe` 和启动器 `Start-Mse6Reader.exe` 已在 `03_读写软件/程序文件` 中；想自己编译启动器可运行 `src\build.cmd`。
4. 运行 `检查运行环境.cmd` → `检查软件完整性.cmd` → `启动读写软件.cmd`。
5. 详细步骤见 `06_软件使用教程/软件使用教程.html`。

## 调校流程

1. 用 Mse6Reader 读出自己 ECU 的完整备份（1572864 字节），**另存一份不动**。
2. 用 TunerPro + `NK250_调校中文版_XDF/NK250_调校中文版.xdf` 修改。
3. TunerPro **不会**修复本 ECU 的校验和，保存后必须运行：
   ```
   python 18款NK250已测试程序\检查并修校验.py 我改的.bin --base 原厂备份.bin
   ```
   脚本会列出改动落在哪张表里，并另存 `我改的_已校验.bin`。出现“未知区域”警告时不要刷。
4. 用 Mse6Reader 写入 `_已校验.bin`。

## 已测试程序

| 标记 | 文件 | 说明 |
|---|---|---|
| ⭐ 推荐 | `NK250_收油疯狂放炮_扭矩_OK.bin` | 大油门收油高强度连续放炮 + 扭矩，实测大声放炮 |
| ✅ | `NK250_只增加扭矩_OK.bin` | 仅加扭矩，不放炮 |
| ✅ | `NK250_高转速回油连续放炮_扭矩_OK.bin` | 9000rpm 以上收油放炮 + 扭矩 |

每个文件的详细改动、SHA256 和注意事项见 [`18款NK250已测试程序/README.md`](18款NK250已测试程序/README.md)。

仅适用于 `F01R00DKA1 / X10404AD48` 且固件基准一致的 ECU。型号相同 ≠ 固件一致，先用 `检查并修校验.py --base` 与你自己的备份对比：改动应只落在已知表内。

## 许可证

本仓库中的原创代码、脚本、文档与 XDF 以 [MIT](LICENSE) 许可发布。第三方软件（.NET、Scanmatik、TunerPro）不受此许可约束，见 [`THIRD_PARTY.md`](THIRD_PARTY.md)。
