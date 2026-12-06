# 第三方软件

`Mse6Reader-0.8.6.exe` 是本项目作者自研的读写工具，已包含在仓库中。

以下为第三方软件。.NET 与 Scanmatik 安装包放在 Releases 附件中（.NET 超过 GitHub 单文件 100MB 限制），也可从官方渠道获取；TunerPro 需自行到官网下载。请用 `05_说明与校验/SHA256SUMS.txt` 核对。

| 软件 | 放置位置 | 获取方式 | SHA256 |
|---|---|---|---|
| .NET Framework 4.8 离线安装包 | `01_运行环境安装包/` | <https://dotnet.microsoft.com/download/dotnet-framework/net48>（Microsoft 签名）或 Releases | `0a3a390c47e639d0f7fc65b21195fee6b7f65b066f80f70c60fab191d14b7e40` |
| Scanmatik 2.21.22 驱动 | `02_SM2驱动安装包/` | <https://scanmatik.ru> 、设备随附或 Releases（SCANMATIK LLC 签名） | `1b9ef21bd91feaa9dbf1bfb6ddd109182b554f034591ae60fef129c658ae00ef` |
| TunerPro 6.0.535 (Free) | 任意目录 | <https://www.tunerpro.net>；© Mark Mansur，EULA 禁止再分发 | — |

## TunerPro 便携启动器

`src/TunerProPortable` 是独立编写的启动器，不包含 TunerPro 任何代码。用法：

1. 从官网安装/解压 TunerPro，把程序文件放到 `TunerPro_Portable\App\`。
2. 把编译出的 `TunerProPortable.exe` 放到 `TunerPro_Portable\` 根目录（与 `App` 同级），设置会保存在 `Data\`。
3. 详见 `src/TunerProPortable/使用说明.txt`。

## ECU 固件

`18款NK250已测试程序/*.bin` 基于博世/川崎原厂 ECU 固件修改，原厂固件版权归原权利人所有。
