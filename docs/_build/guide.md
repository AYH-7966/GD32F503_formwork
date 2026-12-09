# 使用 Keil 搭建 GD32 模板工程完整流程

适用环境  Windows 和 Keil µVision 5

操作示例  GD32E503RE 和 GD32E50x 标准外设库

编写日期  2026 年 10 月 12 日

本手册从零搭建可编译、可下载、可脱离调试器运行的裸机模板工程。按照顺序完成工具准备、工程创建、源文件配置、时钟配置、最小程序验证和模板归档，再添加 UART、CAN、IMU 等业务功能。

GD32 的不同系列可能使用不同内核、宏定义、启动文件、GPIO API 和存储器布局。本手册的操作方法可复用；标注为“GD32E503RE 示例”的参数仅用于该型号，换型号时必须重新核对。GD32VF 等 RISC-V 系列需采用其官方支持的工具链，不直接套用本文 Arm 工程配置。

## 完成标准
- 工程全量编译成功，所有警告有明确处理结论。
- 下载和校验成功，能进入 main，毫秒计数持续增加。
- 按板卡原理图配置 LED 后，实际闪烁周期与预期相符。
- 断开调试器并重新上电后，程序仍正常运行。
- 把整个模板复制到新路径后，无需修改绝对路径即可重新编译。

## 阅读路线
01 准备硬件和工具　02 安装 DFP 和整理固件库　03 创建目录和工程
04 添加源文件　05 配置编译与链接　06 配置宏和库头文件
07 核对时钟　08 编写最小程序　09 编译检查　10 连接调试器
11 下载与运行　12 固化模板　13 排错　14 对照当前工程

**操作约定：**“Options for Target”指目标配置窗口，通常可用 Alt+F7 打开。菜单名称以 µVision 英文界面为准；不同版本的标签位置可能略有变化。每个步骤均给出操作、注意事项和通过条件。

---PAGE---
# 01 准备硬件和软件

## 步骤 1 确认芯片与板卡信息
**目的：**在创建工程前确定唯一的硬件目标，避免把同系列不同容量器件混用。
**操作：**
1. 读取芯片丝印和板卡 BOM，记录完整订货型号、封装和板卡版本。例如丝印可能为 GD32E503RET6，Keil 器件列表中选择 GD32E503RE。
2. 下载对应数据手册、用户手册和勘误，核对 Flash、SRAM、内核、FPU、调试引脚和供电要求。[1]
3. 从原理图记录外部高速晶振频率、是否实际焊接、BOOT 配置、NRST、SWD 接口、LED 引脚与有效电平。
4. 记录调试器类型及接口，例如 GD-Link、CMSIS-DAP 或明确支持目标芯片的 J-Link。
**注意事项：**不要根据“GD32E50x”系列名称推断全部配置；也不要把 STM32 的器件支持包、Flash 算法或板卡引脚直接套过来。没有原理图时先用调试器观察变量验证程序，LED 引脚暂不指定。
**通过条件：**芯片型号、存储容量、时钟来源、下载接口和供电方式都有明确记录。

## 步骤 2 安装 Keil MDK 和调试器驱动
**操作：**
1. 从 Arm Keil 官方下载入口获取 MDK，安装支持目标器件与编译器的版本。[2]
2. 打开 µVision，在 Help → About 中记录 IDE 版本，在编译器配置中记录 Arm Compiler 版本。
3. 安装所用调试器的官方驱动；连接 USB 后检查 Windows 设备管理器是否识别设备。
4. 根据本机许可证完成授权设置，确认工具链可以编译目标内核。代码规模限制以实际许可证和版本为准。
**注意事项：**MDK、DFP、固件库、调试器驱动是四类不同组件。安装 MDK 不代表已具备 GD32 器件支持；安装驱动不代表选好了下载算法。
**通过条件：**µVision 可启动，编译器可被选中，调试器 USB 设备正常识别。

**建议记录：**芯片 ______　板卡版本 ______　晶振 ______ MHz　调试器 ______　MDK ______　编译器 ______。

---PAGE---
# 02 安装芯片支持包和整理固件库

## 步骤 3 安装对应 DFP
**目的：**让 Keil 获得器件列表、内核信息、寄存器描述和 Flash 下载算法。
**操作：**
1. 进入 GD32 官方资料下载页，按芯片系列查找 AddOn 或 Device Family Pack。[3]
2. 对 GD32E503RE，下载 GD32E50x AddOn，解压其中的 GigaDevice.GD32E50x_DFP.x.x.x.pack。
3. 双击 .pack 安装，或在 Project → Manage → Pack Installer 中选择 File → Import 导入本地 .pack。[4]
4. 重新打开或重载软件包后，在新建工程的 Select Device 中搜索 GD32E503RE，确认位于 GigaDevice 厂商目录。
5. 如工程依赖固定版本，在软件包版本管理中选择该版本并记录。旧项目升级 DFP 后应重新编译和验证下载。
**注意事项：**截至本文编写日期，官方页面列出 GD32E50x AddOn 1.9.0，要求 Keil v5.27 及以上。当前项目记录的 DFP 是 1.3.2；新建项目应选择可用且验证通过的版本，已有项目不必为了“最新”强行升级。[3]
**通过条件：**精确型号可选，Flash 算法列表中能找到该系列对应容量的算法。

## 步骤 4 下载标准外设固件库
**操作：**
1. 从同一官方页面下载与系列相符的 Firmware Library。GD32E50x 页面当前列出 V1.7.0。[3]
2. 解压到独立资料目录，保留原始压缩包和完整官方目录，不直接修改安装包中的示例。
3. 识别 CMSIS、设备头文件、system 文件、ARM 启动文件、标准外设源文件和 Include 目录。
4. 打开同型号或同子系列的官方 Keil 示例，查看 readme、目标设置、芯片宏、启动文件和时钟选择，作为核对依据。
**注意事项：**DFP 与固件库的版本号不要求相同，但使用的接口和工具链必须兼容。固件库名称相近也可能不通用，例如不能仅因名称接近就把 GD32E502 库替换进 E503 工程。
**通过条件：**所需文件和示例均可找到，并已记录库版本与来源。

---PAGE---
# 03 创建目录和 Keil 工程

## 步骤 5 建立可复制的目录
**操作：**在新的工作目录创建以下结构，避免覆盖已有业务工程。工程文件放在 Project 中，源代码放在其同级目录。

```text
gd32_template/
  Project/       template.uvprojx 和目标配置
    Objects/     编译输出 可重新生成
    Listings/    map 和列表文件 可重新生成
  CMSIS/         官方核心头文件及设备文件
    GD/GD32E50x/Include/
    GD/GD32E50x/Source/ARM/
  FWLIB/Include/ 标准外设库头文件
  FWLIB/Source/  标准外设库源文件
  User/          main 中断入口 libopt 配置
  BSP/           LED 串口等板级驱动
  APP/           应用功能 纯模板时可为空
  README.md      版本 引脚 时钟 操作说明
```

**注意事项：**目录可按团队规范调整，但头文件路径须同步修改。优先使用短的英文工作路径，减少外部工具对路径编码的兼容问题。保留官方许可证；拷贝完整匹配的 CMSIS 头文件集合，不能只复制 core_cm33.h。
**通过条件：**模板目录能独立包含全部工程源码；它不依赖桌面、下载目录或另一个业务工程中的文件。

## 步骤 6 创建目标工程
**操作：**
1. 启动 µVision，选择 Project → New µVision Project。
2. 保存为 Project\template.uvprojx，在 Select Device 中选精确器件型号。
3. 本文采用“手动复制官方库”的方式。若弹出自动添加启动文件或 Manage Run-Time Environment 窗口，取消自动添加 Device Startup，避免与随后手动添加的启动文件重复。
4. 将默认 Target 重命名为 GD32E503RE_Debug；创建 CMSIS、FWLIB、User、BSP、APP 等工程分组。
**注意事项：**工程分组只是 IDE 显示组织，不会自动创建磁盘目录。也可全程使用 RTE 管理 CMSIS 和 Device Startup，但须采用同一套文件管理方式，并检查最终只编译一份 startup 和 system。
**通过条件：**保存并重新打开 .uvprojx 后，目标器件与分组正确。

---PAGE---
# 04 添加启动文件和外设源文件

## 步骤 7 添加必须编译的文件
**操作：**右键工程分组 → Add Existing Files to Group，切换文件类型后逐项添加。

| 分组 | GD32E503RE 示例文件 | 作用 |
| CMSIS | startup_gd32e50x_hd.s | 向量表 复位入口 栈和堆 |
| CMSIS | system_gd32e50x.c | SystemInit 和核心时钟更新 |
| FWLIB | gd32e50x_rcu.c | 时钟外设接口 |
| FWLIB | gd32e50x_gpio.c | GPIO 接口 LED 示例需要 |
| User | main.c | 应用主入口 |
| User | gd32e50x_it.c | 中断入口 本文用 SysTick |

**操作补充：**把 gd32e50x.h、system_gd32e50x.h、core_cm33.h 等头文件复制到约定目录。可将头文件加到分组便于浏览，但添加 .h 不会替代添加 .c。创建 BSP 模块时同时添加该模块的 .c 和相应头文件搜索路径。

**注意事项：**
- GD32E503RE 示例使用 ARM 目录下的 startup_gd32e50x_hd.s；换成 E507、E508 或其他系列时，按官方示例重新核对，不凭文件名中“hd”猜测。
- Keil 示例使用的 ARM 汇编文件不能直接换成 IAR 或 GCC 语法版本。AC6 项目也需核对 Asm 设置与该启动文件的语法相匹配。
- startup、SystemInit、main、每个中断 Handler 都只能保留一个有效实现，弱默认 Handler 被用户的同名实现覆盖是正常机制。
- 全量添加外设库源文件会引入更多条件编译与依赖。初次模板仅加入实际使用的模块，之后按依赖增加。
- 检查每个源文件的 Include in Target Build 状态；文件“出现在分组”不一定代表参与构建。

**通过条件：**启动文件与 system 文件各一份；主入口和中断文件已加入；最小所需库源文件齐全。

---PAGE---
# 05 配置目标编译器和存储器

## 步骤 8 配置 Target
**操作：**打开 Options for Target → Target，依次核对器件、编译器、内核与存储器。
1. GD32E503RE 使用 Cortex-M33，选择支持该内核的 Arm Compiler 6；当前项目记录使用 V6.24。AC5 不支持 Armv8-M，不能将 E503 当作 Cortex-M3 工程处理。[5]
2. 保留 DFP 给出的正确 CPU 与浮点配置；使用硬件 FPU 时确保 system 初始化启用相应访问权限，链接的库也须采用匹配的浮点 ABI。
3. 对没有 Bootloader 的 GD32E503RE 模板填写下表，并启用对应 IROM1、IRAM1 区域。[1]

| 区域 | 起始地址 | 大小 | 容量 |
| IROM1 | 0x08000000 | 0x00080000 | 512 KiB Flash |
| IRAM1 | 0x20000000 | 0x00020000 | 128 KiB SRAM |

4. 初次验证保留官方例程的运行库选择；本文最小代码不需要 printf、malloc 或特殊 MicroLIB 设置。
**注意事项：**这些容量不能套到 GD32E503RC 或其他型号。Xtal 字段用于工具的调试和编程配置，并不会改写芯片 RCU 寄存器；在部分 .uvprojx 工程中该字段可能不可编辑，实际时钟仍由代码配置。[6]
**通过条件：**器件、编译器、CPU、FPU 与内存全部一致。

## 步骤 9 配置输出和链接
**操作：**
1. Output 页设置 Name of Executable 为 template，输出目录为 .\Objects\，开启 Debug Information；需要交付 HEX 时勾选 Create HEX File。
2. Listing 页设置 .\Listings\，启用链接 map 输出，便于检查地址和容量。
3. Linker 页勾选 Use Memory Layout from Target Dialog，让 Keil 根据 Target 页生成布局。[7]
**注意事项：**Bootloader、保留参数区或多段内存需单独设计 .sct，并同步修改向量表与下载地址，初始模板先使用默认完整布局。Keil 调试下载通常使用 .axf，未生成 HEX 不代表无法下载。
**通过条件：**输出路径相对化；链接布局与实际芯片一致。

---PAGE---
# 06 配置宏定义和头文件路径

## 步骤 10 配置 C C++ 页
**操作：**在 Options for Target → C/C++ 或 C/C++ (AC6) 中填写全局 Define 和 Include Paths。

**GD32E503RE 使用当前 V1.7.0 设备头文件时的 Define：**
```text
GD32E50X,GD32E50X_HD
```

**外部晶振为 8 MHz 时可明确记录为：**
```text
GD32E50X,GD32E50X_HD,HXTAL_VALUE=8000000
```

**Include Paths 示例** 工程文件位于 Project 时
```text
..\CMSIS
..\CMSIS\GD\GD32E50x\Include
..\FWLIB\Include
..\User
..\BSP
..\APP
```

1. 用路径选择按钮逐项添加目录；界面通常用分号连接多个 Include 路径。[8]
2. 开启适合固件库的 C 语言模式，例如 C99 或兼容的 C11；首次调试选择低优化等级，保留警告。
3. 检查分组或单个文件是否设置了覆盖全局宏、路径、优化等级的选项。
4. 重新编译后检查 Build Output 中的命令和实际选用的编译器，确认全局配置生效。

**注意事项：**
- 宏名区分大小写。当前 gd32e50x.h 同时检查 GD32E50X 和器件分类宏，少一个都会触发 #error。
- 当前头文件无条件包含 gd32e50x_libopt.h，不能套用其他库教程中“加 USE_STDPERIPH_DRIVER 即可”的做法。
- Include 中放的是目录，不能把 .h 文件路径当目录；添加目录也不会让其中的 .c 自动参与编译。
- 不需要把全部 Source、ARM 汇编目录都加进 Include。保留真正含被引用头文件的目录，减少同名头文件被误选。
- AC6 需要对应的 cmsis_armclang.h 等配套头文件；文件缺失时复制匹配版本的完整 CMSIS 核心头文件集，不改名伪装为 AC5 文件。

**通过条件：**芯片选择报错消失，所有必要头文件可找到。

---PAGE---
# 07 创建标准外设库配置文件

## 步骤 11 建立 gd32e50x_libopt.h
**目的：**决定用户代码能访问哪些外设声明，并让设备头文件的包含链完整。
**操作：**在 User 下创建 gd32e50x_libopt.h。初始 RCU 加 GPIO 模板可使用以下内容。

```c
#ifndef GD32E50X_LIBOPT_H
#define GD32E50X_LIBOPT_H

#include "gd32e50x_rcu.h"
#include "gd32e50x_gpio.h"

#endif
```

1. 保存文件，确认 ..\User 已在 Include Paths 中。
2. 需要串口时加 gd32e50x_usart.h，并把 gd32e50x_usart.c 加入 FWLIB 分组。
3. 需要 CAN 时加 gd32e50x_can.h 和 gd32e50x_can.c；需要普通定时器时加 timer 的头文件和源文件。
4. 若从官方示例复制完整 libopt，先检查包含的头文件是否全部存在，再按模板需要保留模块。

| 使用功能 | libopt 中增加的声明 | 参与编译的库源文件 |
| 时钟控制 | gd32e50x_rcu.h | gd32e50x_rcu.c |
| LED GPIO | gd32e50x_gpio.h | gd32e50x_gpio.c |
| UART 日志 | gd32e50x_usart.h | gd32e50x_usart.c |
| CAN 通信 | gd32e50x_can.h | gd32e50x_can.c |
| 定时器 | gd32e50x_timer.h | gd32e50x_timer.c |
| DMA 传输 | gd32e50x_dma.h | gd32e50x_dma.c |

**注意事项：**头文件提供声明，源文件提供实现。只包含 .h 仍可能在链接时出现 Undefined symbol。外设之间可能有依赖，应根据代码调用继续加入相应模块。已有 libopt 时先核对内容，避免创建第二份同名文件。
**通过条件：**设备头文件能包含 libopt；外设函数声明与实现均可被构建工具找到。

---PAGE---
# 08 核对启动和时钟

## 步骤 12 确定系统时钟方案
**操作：**
1. 打开 system_gd32e50x.c，找到系统时钟方案宏。每次只保留一种方案。
2. 首次验证可使用内部 IRC8M：启用 __SYSTEM_CLOCK_IRC8M，注释外部晶振 PLL 方案，用官方对应的初始化函数完成配置。
3. 如果要采用外部晶振，确认板上实际存在该晶振，并将 HXTAL_VALUE 设置为真实频率。当前库 HD 分类的默认值为 8 MHz，当前 system 文件默认启用外部晶振 PLL 的 180 MHz 方案。
4. 外部晶振不同于例程预设时，重新计算并检查 PLL 输入分频、倍频、总线分频和各外设时钟，不只修改 HXTAL_VALUE。
5. 核对 Flash 等待周期、电压相关配置、PLL 限制以及 AHB/APB 频率限制，保留官方时钟切换稳定性处理。
6. 在 main 开始调用 SystemCoreClockUpdate，观察 SystemCoreClock；配置 SysTick 后用实际计时进一步验证频率。

**启动顺序应理解为：**
```text
芯片复位
  → 从向量表加载初始 SP 和 Reset_Handler
  → SystemInit 配置芯片基础环境与时钟
  → C 运行库初始化数据区和零初始化区
  → main
```

**注意事项：**
- 不需要在 main 中再次调用 SystemInit。重复初始化可能影响已经配置的外设。
- SystemCoreClock 是软件变量；它的值看起来正确不能证明硬件频率正确。还可用示波器观察时钟输出或测量 GPIO 周期。
- 调试器 Run to main 失败时，暂停 CPU 查看是否停在晶振就绪或 PLL 锁定的等待循环。
- 内部 RC 方案适合首先确认工程链路。对通信精度有要求的 CAN、USB、UART，须按目标外设要求验证实际时钟精度。
- 若存在 Bootloader，应另外检查向量表偏移、应用链接起始地址与跳转交接条件，三者必须一致。

**通过条件：**程序能完成 SystemInit，时钟变量与所选方案一致，实际时间验证合理。

---PAGE---
# 09 编写可观察的最小主程序

## 步骤 13 创建 main.c
**目的：**先验证启动、运行库、SysTick 中断和主循环，再依赖具体 LED 引脚。
**操作：**把以下代码保存到 User\main.c，并加入 User 分组。对应中断实现见下一页。

```c
#include "gd32e50x.h"

extern volatile uint32_t g_ms_ticks;
volatile uint32_t g_heartbeat = 0U;

static void delay_ms(uint32_t ms)
{
    uint32_t start = g_ms_ticks;
    while ((uint32_t)(g_ms_ticks - start) < ms) {
        /* Poll the 1 ms tick. */
    }
}

int main(void)
{
    SystemCoreClockUpdate();

    if (SysTick_Config(SystemCoreClock / 1000U) != 0U) {
        while (1) {
            /* Invalid SysTick reload value. */
        }
    }

    while (1) {
        delay_ms(500U);
        g_heartbeat++;
    }
}
```

**观察结果：**在 Watch 中观察 g_ms_ticks 和 g_heartbeat，g_ms_ticks 每毫秒递增，g_heartbeat 每 500 ms 递增。部分调试器无法在运行时自动刷新变量，可暂停后比较数值。
**注意事项：**共享中断变量使用 volatile。毫秒延时依赖 SysTick 中断，不能在高优先级中断中用该阻塞函数，也不能在全局中断关闭时使用。无符号差值写法可处理计数器回绕；长时间应用仍应明确允许的延时范围。
**通过条件：**成功进入 main，两个计数器按预期变化。

---PAGE---
# 10 添加中断和 LED 验证

## 步骤 13 续 创建中断文件
**操作：**把以下代码保存到 User\gd32e50x_it.c 并加入工程；不要同时保留另一个 SysTick_Handler 的强定义。

```c
#include "gd32e50x.h"

volatile uint32_t g_ms_ticks = 0U;

void SysTick_Handler(void)
{
    g_ms_ticks++;
}
```

**注意事项：**Handler 名称必须与 startup 中的向量名称完全一致。使用 C++ 实现时需保证 C 链接名称。使用 RTOS 后由内核接管 SysTick，本文中断和延时方式应相应调整。

## 步骤 14 按板卡原理图增加 LED
**操作：**确认安全的输出引脚后，在 main 中启用 GPIO 时钟、配置输出，并在 500 ms 延时之后翻转电平。以下仅演示“PB0 为 LED 且低电平点亮”的假设，必须按实际板卡替换。

```c
/* Before the main loop: example only. */
rcu_periph_clock_enable(RCU_GPIOB);
gpio_bit_set(GPIOB, GPIO_PIN_0); /* LED initially off */
gpio_init(GPIOB, GPIO_MODE_OUT_PP,
          GPIO_OSPEED_2MHZ, GPIO_PIN_0);

/* Inside the main loop, after delay_ms(500U): */
if ((g_heartbeat & 1U) != 0U) {
    gpio_bit_reset(GPIOB, GPIO_PIN_0);
} else {
    gpio_bit_set(GPIOB, GPIO_PIN_0);
}
```

**注意事项：**GD32E50x 的 gpio_init API 与一些其他 GD32 系列不同。LED 高低有效电平由接线决定。先写输出锁存值再切换输出模式可减少意外闪亮。不要选择 SWD、晶振或连接外部驱动设备的引脚作为随意测试输出。
**通过条件：**每 500 ms 切换一次 LED 电平，一个完整亮灭周期约 1 s；实测周期合理。

---PAGE---
# 11 编译和检查产物

## 步骤 15 执行全量编译
**操作：**
1. 保存全部文件，选择 Project → Rebuild all target files，避免旧目标文件影响首次判断。
2. 按 Build Output 中出现顺序处理第一个错误；后面的多个报错常由第一个缺失宏或头文件连锁引起。
3. 先确认编译完成，再确认链接完成；看到 Target not created 时向上查找真正的 error，不能只处理最后一句。
4. 查看 .axf、.map，按需求查看 .hex 的生成时间，确保属于当前目标和本次构建。
5. 检查 map 中向量表、代码、数据与零初始化区的位置，以及栈堆占用；GD32E503RE 无 Bootloader 示例应从 0x08000000 布置启动区域。

| 产物 | 用途 | 是否需要归档 |
| .uvprojx | 源文件 分组 编译和链接配置 | 需要 |
| .uvoptx | 调试器 断点等工程选项 | 按团队规则保留 |
| .axf | 带符号的可执行映像 调试下载 | 发布或复现时保留 |
| .hex | 带地址信息的下载文件 | 生产下载需要时保留 |
| .map | 地址 容量 符号和区域分析 | 发布版本建议保留 |
| .o 等 | 编译中间文件 | 可重新生成 |

**容量检查：**Flash 通常需要容纳 Code、RO-data 和 RW-data 的初始化内容；RAM 通常需要容纳 RW-data、ZI-data、栈和堆。最终以 map 的区域统计和实际加载大小为准，避免把工具已计入的栈堆重复相加。
**注意事项：**未引用的外设函数可能被链接器移除，源文件数量不等于最终镜像大小。不要关闭全部警告来获得“干净输出”。修改宏、启动文件、编译器或链接布局后应全量重新构建。
**通过条件：**0 Errors；警告均已消除或记录原因；映像地址和容量与硬件相符。

---PAGE---
# 12 连接目标板与调试器

## 步骤 16 检查供电和 SWD 接线
**操作：**断电确认针脚后接线，再按板卡要求给目标板供电。采用短线并共地。

| 调试器信号 | 目标板连接 | GD32E503RE 示例说明 |
| SWDIO | 芯片 SWDIO | PA13 具体管脚号按封装查表 |
| SWCLK | 芯片 SWCLK | PA14 具体管脚号按封装查表 |
| GND | 板卡地 | 必须共地 |
| VTref | 目标电压参考 | 按调试器手册接到参考电压 |
| NRST | 目标复位输入 | 推荐连接 便于复位下连接 |

1. 测量目标板电源，检查核心供电、模拟供电和复位电平是否符合设计要求。
2. 核对调试器接口实际顺序；同是四针或十针接口，排针顺序也可能不同。
3. 检查 BOOT 引脚与选项字节的启动配置，确保正常测试时从用户 Flash 启动。
4. 如选择调试器供电，确认其输出能力与板卡电流需求；若板卡已外部供电，按硬件设计处理调试器电源脚，避免冲突。

**注意事项：**VTref 通常用于感知目标电平，是否提供供电取决于调试器型号，不能一律当作电源输出。不要把 5 V 接到只允许目标电压的信号脚。SWDIO/SWCLK GPIO 名称见数据手册，实际封装脚号必须单独确认。[1]

**无法识别目标时：**依次检查供电、共地、线序、USB 驱动、接口模式、SWD 速度和 NRST。设备管理器识别调试器只说明 USB 端正常，并不代表目标芯片已连接。

**通过条件：**目标电压正确，接线核对无误，调试器设置中能发现目标调试端口或器件信息。

---PAGE---
# 13 配置调试接口和下载算法

## 步骤 17 设置 Debug 和 Utilities
**操作：**
1. 在 Options for Target → Debug 中选择实际调试器驱动，采用硬件调试选项。CMSIS-DAP 模式的设备选 CMSIS-DAP Debugger；J-Link 选其对应驱动。GD-Link 按具体型号、固件模式与官方说明选择。
2. 点击 Settings，在 Debug 页选择 SWD 接口；首次连接可先使用较低速率，例如可选的 100 kHz 至 1 MHz，稳定后再提高。
3. 检查探针序列号、目标电压、SW-DP 或器件识别信息，确认连接的是目标板。
4. 启用 Load Application at Startup 和 Run to main，方便首次验证主入口。时钟排错时可以取消 Run to main，手动查看复位代码。
5. 在 Utilities 页启用 Use Debug Driver 或同等的目标调试驱动设置，按需启用 Update Target before Debugging。[9]

## 步骤 18 设置 Flash Download
**操作：**在调试器 Settings 中打开 Flash Download；具体标签随驱动不同而变化。
1. 点击 Add，选择 DFP 提供的 GD32E50x 对应内部 Flash 算法。当前项目记录使用 GD32E50x_512.FLM。
2. 核对算法覆盖的地址和容量与应用一致：GD32E503RE 示例 Flash 起点 0x08000000，容量 0x80000。
3. 启用 Program 和 Verify；按模板情况使用 Erase Sectors。首次模板无保留数据时也可使用 Erase Full Chip。
4. 按需启用 Reset and Run。检查用于 Flash 算法的工作 RAM 位于真实可用 SRAM，通常保留 DFP 或驱动的正确默认值。

**注意事项：**连接成功并不代表下载算法正确。链接地址、芯片容量和算法覆盖范围必须同时匹配。Erase Full Chip 会影响全片数据；已有 Bootloader、参数或校准区时，应先明确允许擦除的范围。不要使用相似 STM32 型号的 Flash 算法替代 GD32 算法。
**通过条件：**正确探针能识别目标；正确容量算法已添加；编程与校验选项明确。

---PAGE---
# 14 下载程序和验证独立运行

## 步骤 19 首次下载与调试
**操作：**
1. 完成全量构建后，点击工具栏 Download，或 Flash → Download，观察 Build Output 的擦除、编程和校验结果。[9]
2. 确认成功后，选择 Debug → Start/Stop Debug Session，查看能否到达 main。
3. 在 Watch 中添加 SystemCoreClock、g_ms_ticks 和 g_heartbeat，运行后观察，必要时暂停比较。
4. 配置了实际 LED 时用秒表、逻辑分析仪或示波器检查亮灭周期。可同时确认 GPIO 输出幅度和有效电平。
5. 退出调试，断开调试器，重新给目标板上电，再测试复位按钮，确认程序独立启动。
6. 对 UART 等扩展功能，最后再增加初始化与简单日志，记录波特率和端口；不要以 printf 是否显示作为唯一启动判断。

**注意事项：**
- 下载成功仅表示映像写入完成。是否进入 main、是否产生中断和是否独立运行，需要分别验证。
- 下载失败后不能默认新固件已生效；查看目标中的旧程序现象容易造成误判。
- 调试会改变时序，且断点可能让看门狗、外设或总线暂停行为不同；最终要验证脱离调试器的行为。
- 若启动后停在等待循环，先排查晶振、PLL 和 SysTick；若进入 HardFault，检查栈、指针、向量表和 FPU 配置。
- 如果调试器接管时能运行而重新上电不运行，重点核对 BOOT、复位电路、时钟等待、半主机调用和实际 Flash 起始布局。

## 最小验收记录
| 检查项 | 预期结果 | 实测记录 |
| 全量编译 | 0 Errors 警告有结论 | ______ |
| 下载校验 | Program 和 Verify 成功 | ______ |
| main 入口 | 可正常到达 | ______ |
| 核心时钟 | 与所选方案一致 | ______ |
| SysTick | g_ms_ticks 正常增加 | ______ |
| LED 周期 | 切换 500 ms 完整周期约 1 s | ______ |
| 重新上电 | 无调试器也能运行 | ______ |

---PAGE---
# 15 固化可复用的模板工程

## 步骤 20 清理与归档
**操作：**
1. 保留最小 main、必要中断、时钟设置和板级配置；将实际引脚、有效电平和硬件版本集中放在 BSP 或 board_config.h。
2. 在 README 记录芯片、MDK、编译器、DFP、固件库、晶振、系统频率、Flash/SRAM、宏定义、下载器和算法。
3. 将 Debug 与 Release 建为不同 Target 时，分别设置输出目录，逐项核对继承的路径、宏和链接布局。
4. 将完整模板复制到另一工作路径，重新打开 .uvprojx，执行 Rebuild，确认没有外部绝对路径依赖。
5. 保留源码、启动文件、.uvprojx、所需 .uvoptx、许可证和 README；只清理确认可重新生成的 Objects、Listings、临时日志和个人窗口状态文件。
6. 保存通过测试的模板版本，之后新业务工程从模板复制，不直接在模板基线里继续写全部业务代码。

**迁移到新芯片的顺序：**选择新器件 → 安装对应 DFP → 替换整套设备库 → 核对 startup 与芯片宏 → 修改内存布局 → 修改时钟 → 修改 BSP 引脚 → 修改下载算法 → 全量编译 → 硬件复测。

**迁移到新板卡的顺序：**确认供电与 BOOT → 确认晶振 → 更新引脚和有效电平 → 检查接口电路 → 验证 SysTick 和 LED → 再测试业务外设。

**增加 CAN 和 IMU 的建议顺序：**先跑通模板，再测 UART 日志，再测 I2C/SPI 读取器件 ID，然后配置 IMU 数据采样，最后接 CAN 收发器和总线。CAN 引脚、收发器待机控制、终端电阻和位时序属于板级及通信设计，应单独验证。

**注意事项：**把项目改名只改文件名不一定足够，还需修改 Target、输出名称和 README。库源文件保留官方版权与许可证。发布构建应保存工具链版本、固件映像和 map，以便复现。
**通过条件：**模板在新路径可编译，关键配置有记录，硬件验证结果可追溯。

---PAGE---
# 16 常见问题排查

按“编译 → 链接 → 连接 → 下载 → 运行”的顺序定位。每次只修改与当前故障相关的配置，再重复对应检查。

| 现象 | 优先检查 | 操作处理 |
| Select Device 找不到芯片 | DFP 是否安装且重载 | 导入对应 .pack 重新打开 IDE |
| Please select chip type | 器件分类宏 | E503RE 当前库定义 GD32E50X_HD |
| Please select target device | 系列宏 | 当前库再定义 GD32E50X |
| 找不到 cmsis_armclang.h | CMSIS 拷贝不完整或路径错误 | 补齐匹配版本的核心头文件集 |
| 找不到 libopt.h | 配置头文件未建立 | 在 User 创建并加入 Include 路径 |
| Undefined symbol main | main 源文件未参加构建 | 添加 main.c 检查 Include in Build |
| Undefined symbol gpio_init 等 | 只加了头文件 | 加入对应外设 .c 和依赖模块 |
| 重复定义 SystemInit 或 Handler | 两套启动文件或重复入口 | 确定唯一的源文件管理方式 |
| 启动汇编语法错误 | 选错工具链目录或汇编语法 | 使用 ARM 版本核对 Asm 配置 |
| 链接区域超限 | 内存容量和数据规模 | 核对型号 查看 map 缩减或重新布局 |
| 调试器无法识别目标 | 供电 共地 线序 SWD 模式 | 降速 检查 NRST 尝试复位下连接 |
| No Algorithm 或 Flash Timeout | DFP 算法 地址 工作 RAM | 安装正确算法 核对容量和供电 |
| 到不了 main | SystemInit 时钟等待 | 暂停定位 先用内部 RC 验证 |
| 延时不返回 | SysTick Handler 或中断状态 | 核对向量名称 中断与时钟 |
| UART 乱码或 LED 周期错误 | 真实时钟与软件配置 | 核对晶振 PLL 分频及波特率 |
| 调试可运行 上电失败 | BOOT 复位 半主机 启动布局 | 分项核对 独立上电复测 |

**恢复连接：**已运行的程序若关闭调试接口、进入低功耗或频繁复位，可降低 SWD 速率并尝试 Connect under Reset；是否可用取决于探针驱动和 NRST 接线。芯片存在读保护时，取消保护可能伴随数据擦除，先查对应用户手册并确认数据处理范围。

---PAGE---
# 17 当前工程的配置对照

以下记录对应 E:\project\gd32_imu_can 中的工程文件与源代码，检查日期为 2026 年 10 月 12 日。它用于说明哪些搭建步骤尚需完成，不等同于硬件验收结果。

| 项目 | 当前记录 | 对照处理 |
| 目标器件 | GD32E503RE Cortex-M33 | 与实际丝印再次核对 |
| 编译器 | Arm Compiler 6.24 | 保留对应 AC6 核心头文件 |
| DFP | GD32E50x_DFP 1.3.2 | 可先保留 验证兼容后再升级 |
| IROM1 | 0x08000000 大小 0x80000 | 与 E503RE 容量一致 |
| IRAM1 | 0x20000000 大小 0x20000 | 与 E503RE 容量一致 |
| startup | startup_gd32e50x_hd.s | 与分类宏 GD32E50X_HD 配套 |
| Define | 当前为空 | 添加 GD32E50X 和 GD32E50X_HD |
| CMSIS | 缺少 cmsis_armclang.h | 复制匹配版本的完整核心头文件 |
| User 与 APP | 当前未含业务源文件 | 增加 main it 和 libopt |
| system 时钟 | 外部晶振 PLL 180 MHz | 先核对真实晶振或改 IRC8M |
| HEX 输出 | 当前关闭 | 需要生产 HEX 时开启 |

## 建议按此顺序补齐
1. 补齐 CMSIS 核心头文件，确认 cmsis_armclang.h 实际存在且可被找到。
2. 在 C/C++ 页定义 GD32E50X 和 GD32E50X_HD；需要外部晶振时设置真实 HXTAL_VALUE。
3. 创建 User\gd32e50x_libopt.h、main.c 和 gd32e50x_it.c，并将两个 .c 添加到 User 分组。
4. 初次验证只保留需要的 FWLIB 模块；当前工程已经加入大量外设库文件，可在副本中精简。
5. 采用内部 RC 或核对完整外部晶振时钟方案，全量构建并检查 map。
6. 设置实际调试器和 Flash 算法，完成下载、计数器验证和独立上电测试。

**依据：**Project\imu_can.uvprojx、CMSIS 中的设备头文件、system 文件、startup 文件与既有构建日志。日志已经出现芯片宏未选择与 cmsis_armclang.h 缺失的报错；User 文件尚未建立，因此补齐宏后还需继续完成主入口与库配置。

---PAGE---
# 18 官方资料和最终检查清单

本文配置示例结合 GD32 官方资料、Arm Keil 文档及当前项目文件整理。软件版本与页面内容可能更新；归档模板时应记录实际下载和使用的版本。

## 官方参考资料
[1] GD32E503xx 数据手册 Rev2.5  芯片容量 引脚 电气与时钟约束
https://www.gd32mcu.com/data/documents/datasheet/GD32E503xx_Datasheet_Rev2.5.pdf

[2] Arm Keil 产品下载入口  获取 MDK
https://www.keil.com/download/product/

[3] GD32E50x 官方资料下载  Firmware Library 和 AddOn
https://www.gd32mcu.com/cn/download?kw=GD32E50

[4] Getting Started with MDK 5  安装软件包 新建工程 编译和调试
https://www.keil.com/support/man/docs/mdk_gs/gs_MDK5_5_en.pdf

[5] Arm 软件开发参考  Cortex-M23 M33 与 Arm Compiler 6
https://armkeil.blob.core.windows.net/developer/Files/pdf/ebook/system-on-chip-design-reference.pdf

[6] µVision Target 配置说明  Xtal 内核和存储器设置
https://www.keil.com/support/man/docs/uv4/uv4_dg_adstarg.asp

[7] µVision Arm Linker 配置说明  自动内存布局和 scatter file
https://www.keil.com/support/man/docs/uv4/uv4_dg_adsld.asp

[8] µVision Arm C C++ 配置说明  宏与 Include Paths 基础说明
https://www.keil.com/support/man/docs/uv4/uv4_dg_adscc.asp

[9] µVision Flash Programming 与下载配置
https://www.keil.com/support/man/docs/uv4cl/uv4cl_flash_programming.htm
https://www.keil.com/support/man/docs/uv4cl/uv4cl_fl_usingflashmenu.htm

## 模板交付前逐项确认
- [ ] 型号、内核、DFP、编译器、固件库版本已记录。
- [ ] startup 与 system 各一份，芯片宏和核心头文件完整。
- [ ] 相对 Include 路径、外设源文件与 libopt 配置齐全。
- [ ] Flash、SRAM、链接起点和真实时钟已核对。
- [ ] 编译成功、下载校验成功、main 与 SysTick 验证通过。
- [ ] 板卡引脚与有效电平已记录，独立上电运行正常。
- [ ] 新路径复制编译通过，README 与发布产物已归档。

操作者 ______　验证日期 ______　模板版本 ______。
