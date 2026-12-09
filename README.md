# GD32 Keil 工程框架与模板搭建指南

本仓库保存现有 GD32 工程框架，以及一份以 **GD32F503** 为例的通用 Keil 模板搭建指南。适合学习如何核对器件、准备官方库、添加启动文件、设置编译环境和验证最小程序。

**当前仓库不是可直接烧录运行的完整应用，也未实现 IMU 采集或 CAN → CAN FD 转发。**

## 文档入口

- [Word：使用 Keil 搭建 GD32 模板工程完整流程](docs/使用Keil搭建GD32模板工程完整流程.docx)：逐步操作、文件来源与位置、注意事项、最小代码、编译下载和验收。
- [在线阅读版与文档源稿](docs/_build/guide.md)：与 Word 使用同一份内容。

## 现有框架与文档示例的区别

| 项目 | 本仓库当前框架 | 文档中新建工程的示例 |
| --- | --- | --- |
| 器件 | `Project/imu_can.uvprojx` 仍选择 GD32E503RE | GD32F503，以 GD32F503RCT6 说明 |
| 设备支持文件 | GD32E50x 的 CMSIS 与标准外设库 | 使用匹配的 GD32F50x 官方库 |
| 编译宏 | `GD32E50X,GD32E50X_HD` | 依据 SDK，示例为 `GD32F50X,GD32F503` |
| 用户入口 | `User` 为空，没有 `main.c` 或库配置头 | 按指南创建最小入口及库配置 |
| 业务代码 | `APP` 为空，无 CAN/IMU 应用 | 先验收最小模板，再添加业务 |
| 验证状态 | 尚未完成可构建模板；无本次硬件验收 | 指南给出验收方法，不代表已实测 |

GD32F503 与 GD32E503 属于不同系列，库文件、宏、启动文件、内存、时钟和算法不能直接互换。仓库名称中的 F503 不改变当前工程器件。本次文档更新保留原有框架，没有迁移源码或修改 `.uvprojx`。

## 目录说明

```text
CMSIS/                 现有 E50x 器件、系统、启动及 Arm 核心支持文件
FWLIB/                 现有 E50x 标准外设库头文件与源码
Project/imu_can.uvprojx Keil 工程入口，目标仍为 GD32E503RE
docs/                  Word 搭建指南
docs/_build/           指南源稿、生成及校验脚本
User/                  本地预留目录，目前为空
APP/                   本地预留目录，目前为空
```

Git 不保存空目录，克隆后可能看不到 `User/`、`APP/`，需要时自行创建。`BSP/` 是指南建议的板级目录，当前框架尚未建立。

## 推荐使用方式

1. 确认完整订货型号、板卡原理图和晶振，阅读指南的器件核对部分。
2. 新建独立目录，准备该型号的 DFP、固件库与兼容 CMSIS Core。目标为 F503 时使用 GD32F50x，不能把本仓库 E50x 源码简单改名。
3. 按指南复制支持文件，添加唯一的 startup、system 和最小 `main.c`，创建对应 `libopt.h`，核对宏、路径及内存。
4. 从已实现的简单时钟开始，执行完整 Rebuild，再验证下载、到 main、独立上电与新路径复编。
5. 在自己的工程 README 中记录配置和实测结果，验收后再添加 CAN、CAN FD、IMU 或 RTOS。

查看框架时，可用 Keil 打开 `Project/imu_can.uvprojx`。由于缺少用户入口和库配置头，不能把“能打开”视为“能编译”。历史构建日志不是已验证版本的证明。

## 后续扩展

按实际需要在 `BSP` 封装外设初始化和收发，在 `APP` 实现数据解释及转发。引脚、时钟、位时序与协议未确定前，先完成模板验证。

GD32F503 官方资料列出 CAN FD 支持；控制器、引脚和物理收发器仍需结合封装、原理图及对端核对，不能从现有 E503 配置推断功能已实现。

## 文档维护

源稿为 `docs/_build/guide.md`，生成脚本为 `docs/_build/build_docx.py`。安装 `python-docx` 和 `lxml` 后，在仓库根目录执行：

```powershell
python docs/_build/build_docx.py
python docs/_build/verify_docx.py
```

生成后仍需在 Word/WPS 或兼容渲染器中逐页检查；结构校验不等于排版、编译或硬件验证。Keil 的 Objects、Listings 和个人界面文件由 `.gitignore` 排除。

## 参考与版权

- [GD32F503 官方产品及资料](https://www.gigadevice.com/product/mcu/high-performance-mcus/gd32f5xx-series/gd32f503)
- [GD32F503 数据手册 Rev1.0](https://download.gigadevice.com/Datasheet/GD32F503xx_Datasheet_Rev1.0.pdf)
- [GD32 官方下载中心](https://www.gd32mcu.com/cn/download?kw=GD32F50)
- [Arm Keil µVision Target 配置](https://www.keil.com/support/man/docs/uv4/uv4_dg_adstarg.asp)

厂商源码保留原文件版权与许可声明，本仓库不将第三方库重新声明为其他许可证。
