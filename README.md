# Larp More Better v0.9.0 — Moonshot

General-purpose Windows x64 compatibility and translation runtime for Xbox Series (GDK) titles.

[Download for Windows x64](https://github.com/larp-more-better/larp-more-better/releases/download/v0.9.0/LarpMoreBetter-0.9.0-Moonshot.zip) | [Release notes](https://git.gtahub.st/larp-more-better/larp-more-better/releases/tag/v0.9.0) | [GitHub mirror](https://github.com/larp-more-better/larp-more-better/releases/tag/v0.9.0) | [GPL-3.0 corresponding source](https://git.gtahub.st/larp-more-better/larp-more-better/archive/v0.9.0.zip) | [Credits and build lineage](CREDITS.md)

> **No proprietary title files or copyrighted game assets are included.** You must supply your own legally owned Xbox Series (GDK) title directory.

## 简体中文版检测报告

以下截图对应 [v0.9.0-zh-CN 发布版](https://github.com/ReiAyanori/larp-more-better/releases/tag/v0.9.0-zh-CN)中的 `LarpMoreBetter-0.9.0-Moonshot-zh-CN.zip`。

**SHA-256** `a7e326e522ad111c30a6ebccc9b8d34d61f2252e8d496ce60790173824319731`

| 检测来源 | 截图所示结果 |
| --- | --- |
| [VirusTotal](docs/virus-scans/v0.9.0-zh-CN/virustotal.png) | 67 家安全厂商中有 1 家将文件标记为恶意（1/67）。 |
| [卡巴斯基威胁情报门户](docs/virus-scans/v0.9.0-zh-CN/kaspersky.png) | 哈希报告显示“清洁”。 |
| [MetaDefender 多引擎分析](docs/virus-scans/v0.9.0-zh-CN/metadefender.png) | 截图显示 0/0，未列出任何扫描引擎的结果。 |

<details>
<summary>查看三张原始检测截图</summary>

![VirusTotal 检测截图，1/67](docs/virus-scans/v0.9.0-zh-CN/virustotal.png)

![卡巴斯基威胁情报门户的哈希报告截图](docs/virus-scans/v0.9.0-zh-CN/kaspersky.png)

![MetaDefender 多引擎分析截图，0/0](docs/virus-scans/v0.9.0-zh-CN/metadefender.png)

</details>

## Installation

Extract the package to a new folder on an NTFS drive and open
larp-launcher.exe. Native Setup opens when the game files are not ready yet.
1. Select Choose Source Folder and pick the title files you legally own.
2. Check the install folder and free space, then select Prepare to Play.
   Setup creates larp.exe in the install folder.
3. Let setup finish the texture packs, then press Play.
Settings unlock once the game files are ready.


## Source

The root workspace contains the runtime and shader baker. The desktop launcher is in [launcher](launcher/). The converter, texture baker, HAL and setup tools are in [tools](tools/). Run `git submodule update --init --recursive` before building the texture baker.

## Integrity and credits

`larp-frontier` is the base repository for `larp-more-better` and was built by [CuddlyBlanket](https://git.gtahub.st/cuddlyblanket/larp-frontier) under GPL-3.0-or-later. Additional v0.8.0 and v0.8.1 credits include **skodar** (NVIDIA Streamline Frame Generation), **Beer** (varied weather & raw reflection RR), **Vodka** (shader optimizations, fixes, KBM preset), **dualsense-ps5-compatibility / DualSense PS5 Parity / SAxense**, **RenoDX (`clshortfuse`)**, and community contributors (`alfredhermesthethird`, `EmanuelErnesto`, `plt-ops`, `Feroz`, `@Phantom`, `moistman7`, `clank`, `reium`, `dabiin`, `pawl`, `zecadinha`).

See [LICENSE](LICENSE), [CREDITS.md](CREDITS.md) and [THIRD-PARTY.txt](packaging/frontier-launcher/THIRD-PARTY.txt).
