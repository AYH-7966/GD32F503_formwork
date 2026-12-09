# 使用 Keil 搭建 GD32 模板工程

通用流程与 GD32F503 操作示例

适用范围：Windows、Keil µVision 5、GD32 Cortex-M 裸机工程。
修订日期：2026 年 12 月 9 日。

本手册从型号核对、资料准备开始，依次说明目录、文件来源、工程配置、最小代码、编译、下载和独立运行验证。每一步给出操作、注意事项和验收条件。换用其他 GD32 型号时，复用方法并重新核对器件参数。

**示例约定：**器件系列采用 GD32F503，订货型号以 GD32F503RCT6 为例；目录采用 template。板卡引脚、外部晶振和探针型号未指定，因此首次启动采用内部 RC，GPIO 与业务外设按原理图另行添加。

**型号边界：**GD32F503 使用 GD32F50x 固件库。GD32E503 属于另一系列；gd32e50x.h、GD32E50X_HD 和 startup_gd32e50x_hd.s 不能通过改名当作 F503 的支持文件。

**本仓库边界：**仓库现有 CMSIS、FWLIB 和 Project 仍保留 GD32E503 框架，User、APP 为空。本文描述在独立副本中新建合格模板的做法，不表示现有框架已经迁移到 F503、编译通过或完成板级验证。

## 建议阅读顺序
- 确认型号和工具 → 整理目录 → 添加文件 → 设置宏与路径。
- 写最小 main → 全量编译 → 核对时钟 → 按需加入中断和毫秒计时。
- 配置下载器 → 验证独立运行 → 复制到新路径复编 → 归档模板。

## 模板的三个验收层次
- 可编译：源文件齐全，Rebuild 成功，警告有结论。
- 可启动：下载和校验成功，可进入 main，复位后仍能运行。
- 可复用：记录工具版本和板级条件，在新路径重新构建成功。

只有完成后两个层次，才应把工程标记为“已验证模板”。CAN、CAN FD、IMU 和 RTOS 不属于空白模板的必要内容。

---PAGE---
# 确认器件与准备资料

## 步骤 1 建立器件配置记录
**操作：**从芯片丝印、BOM 和原理图确认完整订货型号；在数据手册中找到对应型号列，记录内核、代码 Flash、数据 Flash、SRAM 和封装。不要仅凭“F503”或封装外形填写容量。

| 项目 | 通用填写方法 | GD32F503 示例 |
| --- | --- | --- |
| 完整型号 | 以实际订货型号为准 | GD32F503RCT6；Keil 中选对应 RC 项 |
| 内核与浮点 | 查数据手册及 DFP | Cortex-M33；按 DFP 的单精度 FPU 设置 |
| 固件库系列 | 官方支持列表匹配 | GD32F50x；不是 GD32E50x 或 GD32F5xx |
| 代码 Flash | 查具体型号及存储布局 | RCT6：256 KB；起点 0x08000000 |
| SRAM | 查具体型号，不能套用旧工程 | RCT6：64 KB；起点 0x20000000 |
| 时钟与引脚 | 由板卡原理图决定 | 初次用 IRC8M；LED、UART、CAN 引脚待定 |

**注意事项：**上述 RCT6 参数依据官方数据手册 Rev1.0 的型号表与存储映射。更换 RC、RE、RG 等容量型号后必须重查。尤其要区分代码区、数据区和总 Flash，不能把产品页的总容量直接当作可执行代码区容量。若 DFP 默认值与数据手册不一致，查最新资料、示例及官方说明后再确定。

**验收：**形成型号与板卡配置记录；每项地址和容量均可追溯到具体型号。资料见文末“GD32F503 数据手册”。

## 步骤 2 准备工具与官方软件包
**操作：**安装 Keil MDK、编译器和探针驱动；获取匹配系列的 DFP（器件支持包）、Firmware Library（固件库）、数据手册和用户手册。
- Pack Installer 中安装对应 DFP；离线时导入官方 .pack，安装后重新打开工程。
- 解压固件库，先阅读 readme、release notes 及最小示例的 Keil 工程配置。
- 分别记录 MDK、Arm Compiler、DFP、固件库和 CMSIS Core 版本；这些版本号不是同一个概念。

**F503 示例：**从官方 F503 产品页或下载中心选择 GD32F50x Firmware Library 与 GD32F50x AddOn。本文文件命名依据本地 V1.0.3 的 F50x 头文件核对；使用其他版本时，以该版本目录、头文件和示例为准，不要求降级。

**注意事项：**安装 DFP 不代表手工工程已经包含全部源码；仍需检查源文件、宏和 Include Paths。
**验收：**Select Device 能找到完整型号；官方固件库目录与工具版本已记录。

---PAGE---
# 规划目录与创建 Keil 工程

## 步骤 3 创建独立模板目录
**操作：**在新目录搭建模板。以下路径相对于模板根目录；Project 是 .uvprojx 所在目录。

```text
template/
  Project/                 Keil 工程及生成目录
  CMSIS/
    ARM_CMSIS/Include/     一套完整的 Arm 核心头文件
    GD/GD32F50x/
      Include/             器件和系统头文件
      Source/ARM/          Keil 启动汇编
  FWLIB/Include/           标准外设驱动头文件
  FWLIB/Source/            标准外设驱动源文件
  User/                    main、中断和库配置头文件
  BSP/                     按需添加的板级驱动
  APP/                     后续业务逻辑
  README.md                环境、配置与验证记录
```

**注意事项：**Keil 左侧 Group 只是显示分组，与磁盘目录不会自动同步。把文件复制到 User，并不代表它参加了编译。空目录不会被 Git 自动跟踪，需要时手动创建即可。
**验收：**目录可整体复制；源码不依赖原始 SDK 的解压绝对路径。

## 步骤 4 新建工程并选择目标器件
**操作：**Project → New µVision Project，保存为 Project/template.uvprojx，选择匹配的完整器件。通过 Manage Project Items 或分组右键建立 CMSIS、FWLIB、User；BSP、APP 按需建立。
- F503RCT6 示例选择 DFP 中对应的 GD32F503RC 项；界面名称以安装的 DFP 为准。
- 若提示自动加入 Startup 或 RTE 组件，先确定管理方式。本文手工添加官方 startup 和 system，避免同时自动加入第二套。
- Options for Target → Target：选择与官方示例兼容且已安装的 Arm Compiler，核对 Cortex-M33 和 FPU 选项。
- Output：输出目录 .\Objects\、名称 template；需要 HEX 时勾选 Create HEX File。Listing 可设置 .\Listings\。

**注意事项：**更换 Device 不会自动迁移旧源码、宏、时钟和下载算法。Xtal 输入框也不会替代固件中的 PLL 配置。
**验收：**工程保存成功，器件、编译器和输出路径符合配置记录。

---PAGE---
# 复制支持文件并加入构建

## 步骤 5 按来源复制，按类型加入
**操作：**从同一版本的官方 SDK 复制所需文件。SDK 多套解压目录时，以实际包含 Firmware、Examples 的目录为起点，避免多复制或少复制一层。

| 文件或目录 | 官方来源与本地位置 | Keil 操作 |
| --- | --- | --- |
| Arm Core 头文件集 | 核心 Include → CMSIS/ARM_CMSIS/Include | 加 Include Path；不必逐个加 .h |
| gd32f50x.h、system_gd32f50x.h | 设备 Include → CMSIS/GD/GD32F50x/Include | 加 Include Path |
| system_gd32f50x.c | 设备 Source → 同名 Source 目录 | 添加到 CMSIS 分组 |
| startup_gd32f50x.s | 设备 Source/ARM → 同名 ARM 目录 | 添加到 CMSIS，保持仅一份 |
| gd32f50x_*.h 与 *.c | 标准外设 Include、Source → FWLIB 对应目录 | .h 加路径；所需 .c 加 FWLIB |
| main.c、gd32f50x_it.c | 创建或从简单示例提取 → User | 添加到 User 分组 |
| libopt.h 与 it.h | 简单示例或自行整理 → User | 加 User 路径；.h 不单独编译 |

在分组上右键 → Add Existing Files to Group，定位本地副本，选择 .c 或 .s 后 Add → Close。启动文件目录因版本不同而变化时，按 SDK 结构选择，不能使用 IAR 或 GCC 汇编文件代替。

**F503 示例：**使用 gd32f50x.h、system_gd32f50x.c、startup_gd32f50x.s。库配置头完整名称为 gd32f50x_libopt.h，中断头为 gd32f50x_it.h。

**注意事项：**最小模板只编译启动、系统和 main 等必要文件。调用外设函数时，再加入它的 .c 及依赖；不必把所有外设源码加入构建。复制示例中断文件时，移除未使用的 CAN、按键、串口等示例代码及配套 extern，保留所需异常入口。

**检查方法：**Group 中每个 File Path 都能在磁盘找到；Options for File 中确认需要的源文件没有被 Exclude from Build。使用 IDE 生成启动文件时，遵循该方式的依赖规则，并保持入口唯一。

**验收：**startup 和 system 各一份；main 参加构建；没有其他系列或工具链的重复启动文件。计时中断可按后文步骤选加。

---PAGE---
# 配置完整 CMSIS、宏与头文件路径

## 步骤 6 使用一套兼容的 CMSIS Core
**操作：**先用 SDK 或 DFP 声明支持的 CMSIS Core 版本。缺文件时检查包含关系，再从 Arm 官方匹配版本或匹配软件包补齐整套核心 Include，放入 CMSIS/ARM_CMSIS/Include。

**检查包含链：**gd32f50x.h → core_cm33.h → cmsis_compiler.h → 对应编译器适配头文件。Arm Compiler 6 通常使用 cmsis_armclang.h；某些版本还需要 m-profile 等子目录，复制时必须保留。

**注意事项：**旧 core_cm33.h 可能引用 mpu_armv8.h，新 CMSIS 的目录或文件名可能不同。不要混搭新旧文件，也不要把 __MPU_PRESENT 改成 0 来掩盖缺文件。头文件开头的 @version 不一定等于整个 CMSIS 包版本。

**验收：**核心头文件集完整且来自同一兼容版本。通过依赖文件或编译器包含信息确认实际命中的位置，排除重复旧头抢先包含的问题。

## 步骤 7 设置 Define 与 Include Paths
**操作：**Options for Target → C/C++ 中设置宏和路径。以器件头文件的 #if/#error 及 system 的条件编译为依据，不照搬其他系列宏。

```text
F503 示例 Define：
GD32F50X,GD32F503

Include Paths（相对于 Project）：
..\CMSIS\ARM_CMSIS\Include
..\CMSIS\GD\GD32F50x\Include
..\FWLIB\Include
..\User
```

BSP、APP 实际创建头文件后，再添加 ..\BSP、..\APP。确认目录存在；不要添加通配符路径，也无需把 FWLIB/Source 当成头文件目录。

**F503 说明：**核对的 gd32f50x.h 要求 GD32F50X，system 还使用 GD32F503 选择时钟分支。USE_STDPERIPH_DRIVER 是否由头文件内部定义，要查看所用版本；不能套用 E50x 的 HD、CL 等宏。

**注意事项：**HXTAL_VALUE 表示真实外部晶振频率，使用外部晶振时按实际硬件定义；修改它不会自动生成适合任意晶振的 PLL 参数。路径在 Keil 界面分条或用分号分隔。
**验收：**不再出现器件未选择的 #error；宏与路径均能从文件找到依据。

---PAGE---
# 建立库配置与最小入口

## 步骤 8 创建 User 配置文件和 main
**操作：**如果 gd32f50x_libopt.h 位于 Examples，从最简单示例复制到 User，再保留需要的外设头。它是用户库配置头，不应因 Firmware 里找不到就复制整个 CAN 示例。

```c
/* User/gd32f50x_libopt.h */
#ifndef GD32F50X_LIBOPT_H
#define GD32F50X_LIBOPT_H

#include "gd32f50x_rcu.h"

#endif
```

**注意事项：**这是 F503 最小配置起点；system 或应用引用其他外设定义时，按依赖补对应头文件。包含 gd32f50x_rcu.h 不会自动编译 gd32f50x_rcu.c；链接需要的实现 .c 仍要加入构建。

```c
/* User/main.c */
#include "gd32f50x.h"

int main(void)
{
    while(1) {
    }
}
```

将 main.c 添加到 User 分组。最小入口不需要 LED、CAN 接收变量、printf 或评估板头文件。未开启 SysTick 时，不必为了空循环引入延时文件。

**启动顺序：**Reset_Handler → SystemInit → C 运行库初始化 → main，具体以 startup 为准。启动链已调用 SystemInit 时，main 中无需重复调用。

**验收：**全量构建中可见 main.c 与 system 被编译、startup 被汇编。此处只验收能编译；真实时钟和运行仍需继续检查。

---PAGE---
# 核对存储布局与系统时钟

## 步骤 9 设置代码和 RAM 区域
**操作：**Options for Target → Target 中核对 IROM1、IRAM1；Linker 页首次采用 Use Memory Layout from Target Dialog。使用 scatter 文件时检查它控制的区域，避免只改界面而链接布局未变。

**F503RCT6 示例：**无 Bootloader 的最小应用，IROM1 Start 为 0x08000000、Size 为 0x40000（256 KB）；IRAM1 Start 为 0x20000000、Size 为 0x10000（64 KB）。它们对应 RC 型号，不是所有 F503 的统一值。

**注意事项：**有 Bootloader、参数区或保留 RAM 时，重新规划应用起点、长度及向量表偏移。Flash 总容量、代码区容量、擦除范围和链接范围不能混为一谈。
**验收：**.map 中代码、数据、栈和堆均处于实际分配的空间内。

## 步骤 10 先使用可核对的最简时钟
**操作：**打开 CMSIS/GD/GD32F50x/Source/system_gd32f50x.c 的时钟选择区。第一次可选该版本已实现的 IRC8M，关闭其他互斥方案。

```c
/* system_gd32f50x.c 的时钟选择区，仅启用一种方案 */
#define __SYSTEM_CLOCK_IRC8M ((uint32_t)(__IRC8M))
```

**F503 说明：**核对的 F50x system 使用该宏。换版本时确认它对应的 SystemCoreClock 初始化、函数声明与 system_clock_config 分支都存在；不能只新造宏名而没有实现。

**切换外部晶振：**确认原理图频率和 HXTAL_VALUE 一致，选择或修改官方 PLL 配置，核对电压、Flash 等待周期、AHB/APB 分频与外设时钟。最高频率不是空白模板必须采用的频率。

**注意事项：**Keil 的 Xtal 参数不直接控制 PLL。SystemCoreClock 是软件变量；必要时调用 SystemCoreClockUpdate，并用测量验证真实频率，不能只看变量数值。
**验收：**能越过 SystemInit 进入 main；时钟源和频率与配置记录一致。

---PAGE---
# 按需增加中断与毫秒计时

## 步骤 11 先明确是否需要计时
**操作：**空循环模板可跳过本步。需要观察运行时，可用下列版本替换 User/main.c，并创建 User/gd32f50x_it.c，两份 .c 都加入 User 分组。

```c
/* User/main.c：可选计时验证版本 */
#include "gd32f50x.h"

volatile uint32_t g_ms_ticks = 0U;
volatile uint32_t g_heartbeat = 0U;

int main(void)
{
    uint32_t last = 0U;

    SystemCoreClockUpdate();
    if(SysTick_Config(SystemCoreClock / 1000U) != 0U) {
        while(1) {
        }
    }

    while(1) {
        if((uint32_t)(g_ms_ticks - last) >= 500U) {
            last = g_ms_ticks;
            g_heartbeat++;
        }
    }
}
```

```c
/* User/gd32f50x_it.c */
#include "gd32f50x.h"

extern volatile uint32_t g_ms_ticks;

void SysTick_Handler(void)
{
    g_ms_ticks++;
}
```

**注意事项：**Handler 名称与向量表一致，工程仅有一个有效定义。已有官方 systick.c 与 ISR 时选用其中一套，不同时复制本例。不要从未使用的 CAN 示例留下接收变量和 IRQ 代码。
**验收：**g_ms_ticks 增长，g_heartbeat 约每 500 ms 增加；真实精度仍需测量。计时通过后才按原理图增加 LED。

---PAGE---
# 全量构建与排查依赖

## 步骤 12 使用 Rebuild 验证完整性
**操作：**保存全部文件，Project → Rebuild all target files。确认输出包含预期的 .c 和 .s；定位第一条有效错误，而不是只看最后的 Target not created。
- 编译错误：检查宏、头文件、类型和函数声明，以及是否混用其他系列 API。
- 链接错误：检查 main、SystemInit、Handler 和外设函数定义是否唯一且参加构建。
- 构建成功：查看 Program Size 和 .map，确认入口、ROM/RAM 与 ISR 来源。

**特别检查：**startup 往往提供中断弱默认实现，漏加 it.c 仍可能链接成功。用 .map 或调试符号确认实际 ISR 来自用户文件，不能只凭“0 Errors”判断中断已接管。

| 现象 | 原因定位 | 修正方式 |
| --- | --- | --- |
| cmsis_armclang.h 缺失 | 核心头不全或命中错误 | 核对完整兼容的 CMSIS 与路径 |
| mpu_armv8.h 缺失 | 旧 CMSIS 不完整或版本混用 | 补齐配套 Core，不修改 MPU 能力宏 |
| gd32f50x_libopt.h 缺失 | 用户配置未建立 | 创建 User 配置头，添加路径 |
| Undefined symbol main | main.c 未创建或未构建 | 添加文件，检查 Include in Build |
| dbg_periph_enable 未定义 | CAN 依赖 DBG 实现 | 按 SDK 加入 gd32f50x_dbg.c |
| GPIO/RCU 函数未定义 | 只包含了 .h | 添加实现 .c 及必要依赖 |
| Handler 重复定义 | 两套 ISR 或重复源文件 | 明确唯一入口，移除重复构建项 |

**F503 示例：**未来加入 can.c 时，按该版本调用关系加入 dbg.c 等依赖；空白模板不使用 CAN，就不需要配置总线或保留业务变量。

**注意事项：**增量 Build 的“0 Warnings”不代表未重编的库没有警告。以完整 Rebuild 为准；记录位置和处理结论，不无条件全局关闭警告。
**验收：**Rebuild 无错误；符号来源正确；警告和内存用量有记录。此时尚不能声称已通过下载或硬件验证。

---PAGE---
# 连接目标板并设置下载

## 步骤 13 设置探针与 Flash 算法
**操作：**板卡供电，将探针 SWDIO、SWCLK、GND 和目标电压参考正确连接；NRST 按探针和板卡要求接线。确认 BOOT 允许从应用 Flash 启动。
- Debug：选择实际 J-Link、CMSIS-DAP 或其他支持器件的驱动；Settings 选 SWD 并确认可识别目标。
- 首次可降低 SWD 速率，核对目标电压和连接，再提高速度。
- Utilities：选择下载驱动；Settings → Flash Download 添加匹配算法，核对 Flash 地址及算法工作 RAM。
- 勾选 Program、Verify，按分区设置擦除范围。已有 Bootloader 或参数时不直接全片擦除。

**F503 示例：**选择 GD32F50x DFP 为目标提供的算法；本地 DFP 示例名为 GD32F50x.FLM，具体以安装版本为准。不要继续用 GD32E50x_512.FLM。

**注意事项：**能连上 SWD 不代表算法或链接布局正确；算法覆盖范围也不等于全部可作为应用代码区。改器件后重新核对 Debug、Utilities 和 Target。
**验收：**探针识别正确目标；算法、地址及工作 RAM 与器件支持包一致。

## 步骤 14 下载、复位与独立运行
**操作：**Rebuild 后执行 Flash → Download，确认擦除、编程和校验成功；进入调试会话，验证到达 main。
- 空循环版：main 断点命中后继续，再暂停确认未停在异常或时钟等待循环。
- 计时版：观察 g_ms_ticks 和 g_heartbeat，必要时测量实际周期。
- 退出调试、复位、断开探针并重新上电，确认预期行为。

**注意事项：**空循环无外部可见现象，不能用“板子没反应”判定失败。要脱机观察，按确认的引脚加 LED 等输出。首次排错不依赖 printf，以免串口和半主机引入额外条件。
**验收：**下载校验成功；能到 main；可观察的验证程序重新上电后仍运行。未接板时记录为“未验证”。

---PAGE---
# 固化模板与迁移复用

## 步骤 15 保存记录并复制复编
**操作：**README 记录器件、板卡、工具链、DFP、固件库、CMSIS、时钟、内存及下载设置；保留版权与许可证。
- 整体复制到新路径，重新打开 .uvprojx 并 Rebuild，排除绝对路径依赖。
- 保留源码、头文件、启动文件、工程和文档；忽略 Objects、Listings、个人 .uvguix。
- 分别记录编译、下载、main、计时和脱机结果；.hex、.axf、.map 可作为发布产物另行归档。

| 验收项目 | 合格条件 | 记录内容 |
| --- | --- | --- |
| 配置可追溯 | 型号与每项版本明确 | 型号、版本、时钟、布局 |
| 全量编译 | Rebuild 成功，警告有结论 | 日期、工具、结果 |
| 下载校验 | Program、Verify 成功 | 探针、算法、连接 |
| 启动验证 | 到 main，无意外异常 | 断点与运行现象 |
| 计时（如使用） | ISR 生效，周期符合预期 | 观察量与测量结果 |
| 独立运行 | 复位、重新上电均正常 | 方法与结果 |
| 路径迁移 | 新路径可全量构建 | 目标路径、结果 |

**注意事项：**文档代码不等于仓库已实现。Git 不保存空目录，克隆后空 User、APP 缺失时手动建立，不应误认为源码被忽略。
**验收：**已测条件与未测项明确；新路径复编成功后冻结模板版本。

## 步骤 16 迁移到其他型号或板卡
**操作：**建立副本，依次更换器件、DFP、整套设备库、startup、system、宏、ROM/RAM、时钟、板级引脚及算法，再重复构建和硬件验收。

**同型号换板：**重查供电、BOOT、晶振、引脚复用、有效电平及接线。
**跨系列迁移：**重新检查寄存器、GPIO API、IRQ 名称和外设能力，不通过全局替换 E/F 前缀迁移。
**验收：**新配置有资料依据；旧系列文件不参与新构建；新板重新验收，不继承旧结论。

---PAGE---
# 从空白模板扩展到 CAN 与 IMU

本页说明扩展边界，避免搭模板时复制整套应用示例。按实际需要编写接口，不预先增加队列、协议框架或 RTOS。

## 推荐的文件职责
- User/main.c：初始化入口与主循环调度。
- User/gd32f50x_it.c：与向量表同名的 IRQ 入口；调用必要的收帧或板级处理。
- BSP/can_bsp.c 与 .h：硬件确定后，封装 GPIO、时钟、控制器、滤波器及收发。
- APP 业务模块：负责 ID 映射、IMU 数据解释与转发；不散布板级引脚。

**参考示例的方法：**提取初始化和收发调用，核对参数及返回值；不整体引入 LED、按键、串口打印和评估板头文件。先配置时钟与 GPIO，再配置控制器、滤波和中断；使能中断前准备接收缓冲。

## 经典 CAN 输入、CAN FD 输出的前提
GD32F503 数据手册说明具备两路 CAN FD 控制器。两个独立总线分别使用控制器与物理收发器；FD 侧需使用满足数据速率要求的 CAN FD 收发器。不能从 GD32E503 工程或 E50x 通用示例推断这一能力。

实施前确定：控制器、封装引脚、复用、收发器控制脚、仲裁段与数据段波特率、BRS、过滤规则及转发格式。FD 是否变速及速率必须与对端一致。

**最小联调顺序：**分别验证经典 CAN 接收与 FD 发送，再做一帧到一帧转发。输入为经典数据帧时，可保留 ID 和 0～8 字节数据，明确设置 FD 标志；FD 帧无需一定发 64 字节。经典远程帧的处理由协议单独定义。

**接收压力增加后：**单个结构体加标志可能覆盖未处理帧；按实测帧率加静态缓冲，定义缓冲满、邮箱忙和发送失败处理。耗时转发放在主循环，避免在接收中断中阻塞等待发送。

**IMU 扩展：**先按实际接口读器件 ID，再测单次采样、数据单位，最后封装报文。业务验收单独记录，不把模板编译通过当作业务通过。

---PAGE---
# 常见故障的定位顺序

先确认编译、链接、下载还是运行阶段，再修改与故障直接相关的设置。

| 现象 | 优先检查 | 验证方式 |
| --- | --- | --- |
| 找不到器件 | 型号和 DFP | 重开 IDE，检查 Select Device |
| Please select chip type | 器件头要求的宏 | 看触发 #error 的条件 |
| 头文件仍找不到 | 版本、路径和包含顺序 | 查看依赖中的实际绝对路径 |
| main 未定义 | main.c 构建项 | Rebuild 与 .map |
| 外设函数未定义 | 实现 .c 和依赖 .c | 搜定义并检查构建列表 |
| 中断不进 | 文件、IRQ 拼写和使能 | .map 中 ISR 来源与硬件标志 |
| 初始化后异常 | 时钟、FPU、栈、指针、布局 | 暂停定位异常现场 |
| SystemInit 后不到 main | 等待外部晶振或 PLL | 用已实现的内部 RC 排查 |
| SWD 失败 | 供电、参考电压、共地、BOOT、线序 | 降速；按需复位下连接 |
| 下载算法失败 | 型号、地址、工作 RAM | 核对 DFP 与 Program/Verify |
| 延时不返回 | SysTick 或 Handler | 查看计数与向量实际入口 |
| UART 或周期不准 | 晶振、PLL、分频 | 测量并核对外设时钟 |
| 调试能跑、上电失败 | BOOT、复位、时钟、半主机 | 退出调试再上电 |
| 换路径就失败 | 绝对路径、版本、漏交文件 | 新路径全量构建 |

## 复盘需要保存的信息
- 第一条有效错误、所用 Target 和编译器版本。
- 器件、宏、Include Paths、源文件列表和实际命中的头文件路径。
- .map、必要寄存器状态、板卡时钟条件。
- 本次修改范围与对应阶段的复测结果。

**提醒：**F503、E503 和 F303 是不同系列。本文以 F503 说明流程，不代表本仓库 E503 框架已迁移；具体状态以 README 和工程文件为准。

---PAGE---
# 官方参考与最终交付清单

以下资料用于核对能力、配置与文件结构。下载后记录实际版本；资料更新不自动改变已冻结模板。

## GD32F503 数据手册
官方 Rev1.0：核对订货型号、代码区与数据区容量、SRAM、地址、引脚和电气条件。
https://download.gigadevice.com/Datasheet/GD32F503xx_Datasheet_Rev1.0.pdf

## GD32F503 产品及资料入口
获取匹配的用户手册、固件库、AddOn、勘误及示例。文件名、宏还应结合所用 SDK 核对。
https://www.gigadevice.com/product/mcu/high-performance-mcus/gd32f5xx-series/gd32f503

## GD32 官方下载中心
https://www.gd32mcu.com/cn/download?kw=GD32F50

## Arm Keil 配置参考
Target：器件、存储器与目标选项。
https://www.keil.com/support/man/docs/uv4/uv4_dg_adstarg.asp
C/C++：宏与头文件搜索路径。
https://www.keil.com/support/man/docs/uv4/uv4_dg_adscc.asp
Linker：自动布局与 scatter 文件。
https://www.keil.com/support/man/docs/uv4/uv4_dg_adsld.asp
Flash：算法、擦除、编程与校验。
https://www.keil.com/support/man/docs/uv4cl/uv4cl_flash_programming.htm

## 交付前确认
- 完整型号、板卡条件与版本已记录；宏和启动文件匹配。
- 所需文件存在且参加构建，CMSIS 版本和目录一致。
- main、时钟、向量、代码区与 RAM 布局已核对。
- Rebuild、下载、脱机运行和复制复编分别有结果。
- README 区分已实现、已验证与后续计划，保留厂商版权。

未完成项应标记“未验证”并说明原因，不能把操作说明、示例参数或旧日志替代本次验收。
