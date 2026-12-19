# 第 101 阶段 · 7zr 编译基准

固定 ip7z/7zip 24.09 提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee。92 份文件及其 SHA-256 在 [sources.json](../examples/7zip-24.09/sources.json)，[许可](../examples/7zip-24.09/DOC/License.txt)。按官方 Alone7z 的 makefile 选择 CPP/Common 的 IntToString、StringToInt、MyVector、CommandLineParser 四个 C++ 单元。完整程序还需要 C 和平台相关模块。

运行 `scripts/test/TestStage101.cmd`。`tests.bench_7zr` 先按清单校验每个文件，输出 out/bench7zr/dependencies.json。静态依赖图包含未激活条件分支，不代表运行了上游项目。`tests.scratch_paths101_test` 使用独立的自写样例，通过已有 SB3 在 Windows 与纯积木 VM 上核对同一镜像：跨两层目录、不同目录同名头文件、pragma once 路径别名、退出子头后恢复父级路径。输出为 47，两个不合法路径应被拒绝并保留旧 EXE。报告 out/paths101/report.json。

预处理入口支持子目录中的 .cpp；子目录仅支持读取 .h、.hpp 和 .cpp。下一步是独立 COFF 对象验收。完整验收需用同一 7zr.exe 执行 a、l、t、x，在 Windows 和纯积木 VM 核对解压后的文件哈希、错误码、输出、内存和句柄。

## 预处理续行复测

`python -X utf8 -m tests.preprocess_7zr` 通过 project.txt 的 `preprocess CPP/Common/IntToString.cpp` 等指令读取未修改的源码，不链接和执行程序。首次 E821 诊断保存至 out/bench7zr/baseline.json。现支持预处理指令词间反斜杠续行，未覆盖跨行拆开的标识符及字符串。独立样例覆盖 LF 和 CRLF 的宏及 #elif，Windows 与积木 VM 均输出 42。

|单元|请求次数|末次头文件请求|结果|
|---|---:|---|---|
|IntToString|6|C/Compiler.h|Token 11 「#」: E821 条件表达式有多余内容 · 行 187 列 1|
|StringToInt|6|C/Compiler.h|Token 11 「#」: E821 条件表达式有多余内容 · 行 187 列 1|
|MyVector|6|C/Compiler.h|Token 11 「#」: E821 条件表达式有多余内容 · 行 187 列 1|
|CommandLineParser|6|C/Compiler.h|Token 11 「#」: E821 条件表达式有多余内容 · 行 187 列 1|

## 第 102 阶段：条件表达式和宏替换

使用 `scripts/test/TestStage102.cmd` 重建，运行预处理专项测试、路径回归及四个翻译单元探测。预处理报告中的 diagnostic_file 记录实际报错文件，requested_headers 只代表请求顺序。第 101 阶段的第 187 行对应 CPP/Common/Common0.h 的 201103L。支持条件指令的二、八、十、十六进制整数以及 U/L/LL 后缀，限制在 2^53−1 以内；不模拟完整的无符号算术。新增 # 字符串化与 ## 拼接子集。未进行上游目标文件生成或链接。

| 单元 | 预处理结果 |
|---|---|
| IntToString | C/CpuArch.h Token 1382 「#」: E816 不支持的预处理指令 · 行 284 列 3 |
| StringToInt | 完成 |
| MyVector | 完成 |
| CommandLineParser | CPP/Common/MyString.h Token 1403 「」: 包含过多或循环引用 · 行 1 列 1 |

## 第 102 阶段：目标架构及包含深度复测

积木为 x64 Windows 目标提供 `_WIN32`、`_WIN64`、`_M_X64`、`_M_AMD64` 和保守的 `__cplusplus=199711L` 预处理配置，不声明特定厂商编译器。包含嵌套深度至多 32，累计请求至多 256。已测试 20 个平级请求及循环递归拒绝。`#error` 现在保留首个诊断词。以下统计仅指本项目的引号头文件与宏处理；系统头仍保留给内置库处理，未进行语义编译、COFF 或链接。

| 单元 | 词数（含 EOF） | 结果 |
|---|---:|---|
| IntToString | 2544 | 完成 |
| StringToInt | 2244 | 完成 |
| MyVector | 61 | 完成 |
| CommandLineParser | 4961 | CPP/Common/MyString.h Token 4845 「#」: E828 # 后需要宏形参 · 行 242 列 1 |

## 续行后空行和独立宏边界复测

构建 `47c47091d84b0c786b5b73664cb40da546bb16af63ab9f08748fbf55891af60a`。文件服务统一换行，反斜杠只消耗一个物理行结束符，增加两项连续宏定义测试。完整词流保存于 out/bench7zr/*.tokens.json。第 81、82、101、102 阶段专项通过。仅预处理，不代表系统头已展开或语义编译完成。

| 单元 | 词数（含 EOF） | 结果 |
|---|---:|---|
| IntToString | 2544 | 完成 |
| StringToInt | 2244 | 完成 |
| MyVector | 61 | 完成 |
| CommandLineParser | 11431 | CPP/Common/MyString.h Token 11424 「#」: E821 条件表达式有多余内容 · 行 1074 列 1 |

## 第102阶段：字符常量复测

构建 `0a8507290444b12587ac83aa877810f4248d147f5c17851aa0a2f0e7bd1112e9`。普通字符及 L 前缀 ASCII 字符可用于 #if，包含换行和反斜杠转义。词流哈希保存在 out/bench7zr/preprocess.json，专项记录 out/stage102/summary.json。MyVector.cpp 只引用 StdAfx.h，不验证向量实现。系统头仍交给内置库，未进行语义编译或链接。

| 单元 | 词数（含 EOF） | 结果 |
|---|---:|---|
| IntToString | 2544 | 完成 |
| StringToInt | 2244 | 完成 |
| MyVector | 61 | 完成 |
| CommandLineParser | 12465 | 完成 |

## 第103阶段：原始目录编译与 COFF 验收

运行 `scripts/test/TestStage103.cmd`。构建 `e1e68fe99ce386f3b58afe19272573a3e8fc8b82b0e3edd84617d23bf06ec550`。四个原始单元从 `CPP/Common` 按原路径读取，已验证源码 SHA-256。下表记录独立编译结果；通过门槛为 MyVector.cpp 生成有效对象并与独立驱动仅用对象链接。

| 单元 | 结果 |
|---|---|
| IntToString.cpp | CPP/Common/IntToString: Token 125 「;」: 需要 { · 行 326 列 1 |
| StringToInt.cpp | CPP/Common/StringToInt: Token 132 「;」: 需要 { · 行 326 列 1 |
| MyVector.cpp | {'.text': 46, '.data': 0} · 1 symbol |
| CommandLineParser.cpp | CPP/Common/CommandLineParser: Token 132 「;」: 需要 { · 行 326 列 1 |

MyVector.cpp 只包含 StdAfx.h。内部符号：`[{'name': 'fn:CUncopyable::CUncopyable/1', 'offset': 0, 'section': 1, 'storage': 3}]`。验证了 .text 内容出现在新镜像，输出 42 来自独立驱动，不表明上游容器功能可用。另有 app/module.cpp 和 lib/module.cpp 同名隔离及无源码重链哈希一致性检查。函数指针别名支持声明及冲突检查，尚不能间接调用。extern C 仅支持声明块及其中的类型声明。系统头按子集处理。原始报告 out/bench7zr/objects/report.json、out/stage103/aliases.json、out/stage103/acceptance.json。

## 第 104 阶段：C 接口类型和布局

运行 scripts/test/TestStage104.cmd。结构体前置声明、指针别名、回调字段和 C 原型由积木登记。独立双文件程序通过 sizeof 核对指针、带回调结构体和嵌套结构体的尺寸 8、24、40 字节。检查六项诊断和第 103 阶段同名模块隔离及无源码重链。当前仅支持声明子集和类型大小，未实现回调间接调用、通用 C ABI 或 64 位无符号算术。

|单元|结果|
|---|---|
| IntToString | CPP/Common/IntToString: Token 834 「ConvertUInt32ToString」: 需要 ( · 行 10 列 8 |
| StringToInt | CPP/Common/StringToInt: Token 738 「UInt32」: E1035 尚不支持此别名的值语义 unsigned int · 行 8 列 1 |
| MyVector | COFF 成功 |
| CommandLineParser | CPP/Common/CommandLineParser: Token 746 「unsigned」: 需要 int · 行 10 列 7 |

工程 SHA-256：9abfb0fbc01abad0588877ac11b498f9821f10199cd788cd207d78eccdd76245。证据 out/stage104/acceptance.json。

## 第 105 阶段：32 位无符号整数

运行 `scripts/test/TestStage105.cmd`。测试用 `unsigned`、`unsigned int`、`typedef unsigned int Word`，覆盖高位值、十六和十进制字面量、比较、逻辑右移、回绕、乘除余数和跨文件传参。首轮 Windows 与纯积木 VM 同镜像输出逐行符合 56 个期望值，另有 2 个超范围拒绝。原始证据 `out/stage105/unsigned.json`。工程 SHA-256：653fecd1f3d718b5e5a24615eb29308796ff12cf22ebad549c82c5ff83110f62。仅覆盖 32 位标量子集；未实现完整的宽整数、指针和混合浮点转换。上游 1/4 个对象，StringToInt 首错：CPP/Common/StringToInt: Token 749 「*」: E509 暂不支持多层 const 指针 · 行 8 列 57。

## 第106阶段：字符指针与跨文件写回

运行 scripts/test/TestStage106.cmd。独立样例验证 const char ** 写回、读取停止字符、返回可写缓冲区末尾、无数字输入、无源码重链，Windows 和纯积木 VM 输出一致。拒绝用例 4 项。测试程序为自写，不是上游数字转换实现。尚未支持完整指针限定转换、宽字符和 64 位整数。工程哈希 606c99cc71c68eaaf9b4f032ed024324d45e2b442b5f94aa3ba0e3004f730a7b，报告 out/stage106/acceptance.json。

|单元|结果|
|---|---|
| IntToString | CPP/Common/IntToString: Token 851 「UInt64」: E1035 尚不支持此别名的值语义 unsigned long long · 行 11 列 30 |
| StringToInt | CPP/Common/StringToInt: Token 756 「UInt64」: E1035 尚不支持此别名的值语义 unsigned long long · 行 9 列 1 |
| MyVector | COFF 成功 |
| CommandLineParser | CPP/Common/CommandLineParser: Token 746 「unsigned」: 需要 int · 行 10 列 7 |

## 第 107 阶段：unsigned long long 标量

运行 scripts/test/TestStage107.cmd。编译器生成 x64 的 MOV、ADD、SUB、IMUL、DIV、比较、移位与位运算。VM 在寄存器内保存精确的高低 DWORD，栈内存按两个 32 位字读写。程序使用 ULL 常量和双文件函数，包含 2^53+1、2^64−1、回绕、随机乘除与十进制打印。结果见 out/stage107/wide.json。当前仅验证 unsigned long long 的标量子集，暂未覆盖有符号 long long、全局和数组、完整隐式转换、全部指令组合及浮点混算。

|单元|实测|
|---|---|
| IntToString.cpp | CPP/Common/IntToString: Token 862 「wchar_t」: 需要函数或头文件 · 行 13 列 1 |
| StringToInt.cpp | CPP/Common/StringToInt: Token 778 「wchar_t」: 不支持的参数类型 · 行 10 列 36 |
| MyVector.cpp | COFF 成功 |
| CommandLineParser.cpp | CPP/Common/CommandLineParser: Token 746 「unsigned」: 需要 int · 行 10 列 7 |

## 第108阶段：wchar_t 和 UTF-16LE

运行 scripts/test/TestStage108.cmd。积木按 UTF-16 码元生成宽字面量，验证跨模块的宽指针、只读二级指针写回和相邻 16 位槽隔离。测试输出为数字码元，未涉及控制台字体或 Windows Unicode API。仅覆盖已测试的字面量与指针子集，未支持所有宽字符转义与标准库函数。Windows 与纯积木 VM 的同一 PE 验证及仅对象重链见 out/stage108/acceptance.json。构建 28dbe5d103666d7bd41dd1076a7346e858693286011feb9f469b7170b3b915c5。

|单元|结果|
|---|---|
| IntToString | CPP/Common/IntToString: Token 895 「Int64」: E1035 尚不支持此别名的值语义 long long · 行 15 列 27 |
| StringToInt | CPP/Common/StringToInt: Token 914 「Byte」: E1035 尚不支持此别名的值语义 unsigned char · 行 36 列 1 |
| MyVector | COFF 成功 |
| CommandLineParser | CPP/Common/CommandLineParser: Token 746 「unsigned」: 需要 int · 行 10 列 7 |

## 第109阶段：unsigned char 与 Byte 指针

运行 scripts/test/TestStage109.cmd。双文件程序比较初始化、整数提升、截断、跨单元参数和返回值、后缀增减及连续字节写入。Windows 与积木 VM 输出 21 个值一致，3 项拒绝保留旧 EXE。仅用 OBJ 重链与首次构建逐字节一致。105 阶段 56 项与 108 宽字符回归通过。覆盖已验证的字节子集，不含完整隐式转换或 const Byte*。构建 a0cd29c86b0dd15a57a198bf5d0be862c248d2208738abd655d38bcde20ace15，见 out/stage109/acceptance.json。

|单元|结果|
|---|---|
| IntToString.cpp | CPP/Common/IntToString: Token 895 「Int64」: E1035 尚不支持此别名的值语义 long long · 行 15 列 27 |
| StringToInt.cpp | CPP/Common/StringToInt: Token 931 「static」: 需要函数或头文件 · 行 12 列 1 |
| MyVector.cpp | COFF 成功 |
| CommandLineParser.cpp | CPP/Common/CommandLineParser: Token 746 「unsigned」: 需要 int · 行 10 列 7 |

## 第 110 阶段：文件作用域 static const 与大整数

运行 scripts/test/TestStage110.cmd。支持 int、unsigned int、unsigned long long 及对应别名的文件级整数字面量初始化。积木使用两个 DWORD 精确解析并在读取常量时发出立即数；不同单元独立登记，局部变量可遮蔽同名常量。尚不支持完整常量表达式、取常量地址和有符号 long long。另修正 for 的指针更新，读指针可移动但不可改写只读目标。

构建 8b65ef30220dddcf8ba6308acddd185ad9c4818619ebed44f949783a49317f7d。Windows 与积木 VM 对照 17 个值、5 项拒绝、仅对象重链字节一致，105 和 107 阶段通过。上游 1/4 个对象。见 out/stage110/acceptance.json。

|原始单元|结果|
|---|---|
| IntToString | CPP/Common/IntToString: Token 895 「Int64」: E1035 尚不支持此别名的值语义 long long · 行 15 列 27 |
| StringToInt | CPP/Common/StringToInt: Token 1107 「wchar_t」: 未声明的变量 wchar_t · 行 58 列 1 |
| MyVector | COFF 成功 |
| CommandLineParser | CPP/Common/CommandLineParser: Token 746 「unsigned」: 需要 int · 行 10 列 7 |

## 第111阶段：调用原版 StringToInt.cpp

运行 scripts/test/TestStage111.cmd。固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee。原始对象的 11 个导出函数（含重载）由独立驱动调用，链接目录只有驱动和原版模块的 OBJ。40 组上游用例及 4 组独立 64 位真值检查通过。首轮测试发现八进制和十六进制 64 位溢出时停止位置错误，已修正高位非零、低位为零时的条件判断。首次失败见 out/stage111/first-failure.json。第108、110阶段专项回归通过。原始结果 out/stage111/conversion.json，汇总 out/stage111/acceptance.json。SB3 b4494c13220bc34ed95439d8ba0ef0a81c7089f8e4ffeea07c2c3f6a082e6648。完整 7zr 尚不支持，4 个基准单元中生成 2 个对象。


## 第112阶段：有符号 64 位整数

增加 `long long`/`Int64` 两 DWORD 精确表示、函数 ABI 参数与返回、比较、乘加减、带符号除法和余数、算术右移、格式化打印。回归覆盖 `LLONG_MIN/MAX`、2^53+1、跨单元函数、不同符号除法和余数、位运算。`tests.scratch_i64_112_test` 将 main/lib 独立编译为 OBJ，在不含源码的目录重链，再用同一 PE 对照 Windows 与纯积木 VM；23 项输出相同，退出码 0，VM 分配与句柄均归零。证据 `out/stage112/acceptance.json`，EXE `out/stage112/Signed112.exe`，SB3 SHA-256 以报告记录。unsigned 107、常量 110、别名 103 和宽字符 108 目标回归通过。

本阶段曾发现 VM 将 `long long` 的负值以 JS 数值表示吞掉高位；修正 CQO、IDIV、SAR 与成对比较后，通过边界用例。注意目前有符号运算仅覆盖已测基本整数表达式子集，不代表完整 C++ 整数转换规则。原版 `IntToString.cpp` 阻塞已越过 Int64，当前精确首个诊断为 `Token 935 const: 未知全局类型`（IntToString.h 第20行 `extern const char k_Hex_Upper[16]` 数组声明及其地址寻址尚缺）。`CommandLineParser.cpp` 仍阻塞于 Token 746 unsigned 声明。基准仍只有 2/4 对象可生成，不宣称编译完整 7-Zip。

## 第 113 阶段：原版 7-Zip 整数格式化

固定 24.09 提交 `e5431fa6f5505e385c6f9367260717e9c47dc2ee`。原样生成 `IntToString.cpp`、`StringToInt.cpp`、`MyVector.cpp` 三个对象。`MyVector.cpp` 只包含预编译头，不能据此推断容器实现可用。`CommandLineParser.cpp` 仍停在 Token 746 `unsigned`（第 10 行第 7 列，需要 int）。3/4 是选定单元的对象数，不是完整 7zr 的进度百分比。

新增独立驱动：仅用 OBJ 链接，覆盖原版格式化的 14 个导出函数及重载、44 项结果，包括窄/宽十进制、八进制、十六进制、GUID、空输入和字节序列。原版解析另有 40 项和 4 项条件检查。两套程序分别用同一 PE 在 Windows 和纯积木 VM 执行，输出符合预期、退出码为 0，VM 分配及句柄均归零。首次差异在 `out/stage113/first-failure.json`：VM 的 MOV 快速路径对带标记的寄存器直接取模，导致最大无符号 64 位整数输出为 `FFFFFFFF0000000F`，现取低 DWORD 后得到 `FFFFFFFFFFFFFFFF`。

COFF 按实际长度排布数组，表按 16 字节对齐，私有符号按模块隔离。两种链接顺序各对照 14 行，另验证 8 项拒绝且保留旧 EXE。只读限制由编译器实施，仍使用 `.data`，没有独立的受保护页面；全局数据含填充合计上限 224 字节。支持当前的单维字节花括号初值和部分指针、移位及前置更新表达式。未验证完整 C++ 隐式转换、所有整数字面量和越界行为。

复现 `scripts/test/TestStage113.cmd`。在项目根目录运行 `python -X utf8 -m tests.verify_stage113 --verify-only` 可单独核对现有报告。结果见 `out/stage113/format.json`、`out/stage113/report.json`、`out/bench7zr/objects/report.json`。

## 第 114 阶段：文件级无符号整型常量表达式

`compiler/constant_expr114.py` 生成常量求值积木，支持文件作用域的 const / constexpr unsigned、unsigned int 及对应别名，支持括号、整数转换、前序常量、算术、移位和按位运算。仅覆盖 32 位整数子集，不包含完整 constexpr 或宽整数表达式。两翻译单元的 .data 均为空。独立 OBJ 重链后，Windows 与纯积木 VM 同一镜像核对 17 个数值，退出码 0，VM 分配和句柄归零；8 项诊断保留旧 EXE。第 110 阶段常量及第 113 阶段原版格式化 44 项专项回归通过。

7-Zip 24.09 原版 CommandLineParser.cpp 的首错由 MyVector.h 第 10 行 Token 746 unsigned 推进到第 12 行 Token 760 template（E681）。当前类模板与函数模板共用的入口限制为单文件模式。下一步验证 COFF 模式中跨单元的类模板实例、方法及符号隔离。仍为 3/4 个对象，未验证 CRecordVector 的容器行为。运行 `scripts/test/TestStage114.cmd`；仅复核报告运行 `python -X utf8 -m tests.verify_stage114 --verify-only`。证据在 out/stage114/acceptance.json、report.json、baseline.json。

## 第 115 阶段：COFF 类模板与 MyVector.h 的实参扫描

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee 的源码清单和逐文件哈希已复核。IntToString.cpp、StringToInt.cpp、MyVector.cpp 生成 OBJ。MyVector.cpp 只包含 StdAfx.h，不能据此判断容器可用。

CommandLineParser.cpp 的首错从 MyVector.h 第 12 行的 template（Token 760，E681）推进到[第 465 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L465)：

`typedef CRecordVector<unsigned int> CUIntVector;`

积木先扫描模板使用位置，遇到多词类型实参时报 E712（Token 2832，第 9 列）。这一步尚未验证 CRecordVector<int> 的方法体、内存管理或运行结果。当前实机验证覆盖的是独立的 Box 和 PairBox 双模块用例。若后续首错变化，需核对新诊断再更新本阶段基准断言。

[复测入口](../scripts/test/TestStage115.cmd) · [上游对象报告](../out/bench7zr/objects/report.json) · [双端验收](../out/stage115/acceptance.json)

## 第 116 阶段：无符号类模板实参和字节转换

复核固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee 的源码清单与哈希。CommandLineParser.cpp 扫描 MyVector.h 的 CUIntVector、CBoolVector、CByteVector 后，首错从第 465 行推进至[第 468 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L468)：`typedef CRecordVector<void *> CPointerVector;`（Token 2844，E712）。仍有 3/4 个原版单元生成 OBJ。此处反映模板实参扫描进度，尚未验证 CRecordVector 方法体或容器运行行为。

独立测试验证单、双实参顺序、unsigned 同义拼写、32 位高位数和字节截断。运行 [TestStage116.cmd](../scripts/test/TestStage116.cmd)，见[原版对象报告](../out/bench7zr/objects/report.json)和[双端报告](../out/stage116/acceptance.json)。

## 第 117 阶段：类模板中的 void* 指针

原版提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee 的 4 个单元中仍有 3 个生成 OBJ。模板扫描先访问第 468 行 CPointerVector，再回到类体实例化，故新首错行号变小：CPP/Common/CommandLineParser: Token 772 「unsigned」: 不支持的类字段类型 unsigned · 行 16 列 3。第 16 行是 unsigned _size;。目前只验证了独立 Holder<void*> 用例，尚未证明 CRecordVector 的分配、复制或析构可用。见[上游报告](../out/bench7zr/objects/report.json)及[双端测试](../out/stage117/acceptance.json)。

## 第 118 阶段：无符号类字段与成员方法

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee 的文件哈希已核对。四个原版单元中仍为 3 个生成 OBJ。首错从第 16 行的 unsigned _size; 推进至 [MyVector.h 第 272 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L272)：`const T* ConstData()    const { return _items; }`。实际诊断：CPP/Common/CommandLineParser: Token 1830 「ConstData」: 需要 = · 行 272 列 12。这只说明解析越过了字段声明，不代表原版容器或其方法已可运行。见[上游对象报告](../out/bench7zr/objects/report.json)和[双端报告](../out/stage118/acceptance.json)。

## 第 119 阶段：类方法返回 int* 与 const int*

原版提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee 的文件哈希已复核。MyVector.h 第 272 行 ConstData 的声明已通过，首错变为 CPP/Common/CommandLineParser: Token 2351 「SortRefDown」: 需要 int · 行 383 列 15。见[第 383 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L383)；这是静态成员函数，带比较函数指针参数。仍为 3/4 个单元生成 OBJ；声明扫描不等于方法体可执行。实测限于独立的 Span<int> 方法，不覆盖完整容器或任意类型的指针返回。见[原版对象报告](../out/bench7zr/objects/report.json)和[双端报告](../out/stage119/acceptance.json)。


## 第 120 阶段：类模板中的静态方法

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee，3/4 个原版单元生成 OBJ。[MyVector.h 第 383 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L383)的首错由第 15 列 SortRefDown 前进到第 64 列的函数指针声明：CPP/Common/CommandLineParser: Token 2364 「(」: 需要变量名 · 行 383 列 64。尚未实现比较函数指针形参、间接调用和原版排序方法体。见[上游报告](../out/bench7zr/objects/report.json)与[双端报告](../out/stage120/acceptance.json)。

## 第 121 阶段：函数指针回调与双向排序

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee。未修改上游源码。首错从第 383 行的函数指针形参推进到 [MyVector.h 第 391 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L391)：CPP/Common/CommandLineParser: Token 2429 「+」: 指针偏移需要整数 · 行 391 列 37。p + s + 1 中 s 为 unsigned，当前指针偏移检查不接受该类型。仍有 3/4 个原版单元生成 OBJ。独立排序样例验证回调路径，不代表上游 SortRefDown 已完成。见[上游对象报告](../out/bench7zr/objects/report.json)与[回调验收](../out/stage121/acceptance.json)。

## 第 122 阶段：无符号指针偏移和数组下标

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee，原版单元 3/4 生成 OBJ。首错从第 391 行 p + s + 1 的无符号偏移推进到 [MyVector.h 第 431 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L431)：CPP/Common/CommandLineParser: Token 2668 「size_t」: 未声明的变量 size_t · 行 431 列 26。原始语句：if (s < size && p[(size_t)s + 1].Compare(p[s]) > 0)。独立示例验证整数指针与回调传参，尚未验证整个原版容器的运行。见[对象报告](../out/bench7zr/objects/report.json)和[双端报告](../out/stage122/acceptance.json)。

## 第 123 阶段：Win64 size_t 转换和 64 位下标

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee，3/4 个原版单元生成 OBJ。首错从第 431 行第 26 列 size_t 推进到同一行的 Compare：CPP/Common/CommandLineParser: Token 2675 「Compare」: 未知成员操作 · 行 431 列 40。当前模板处理会提前生成成员方法体；整数没有 Compare 方法。下一步检查按需实例化，分别验证未使用的方法与真正调用时的诊断。见[原版报告](../out/bench7zr/objects/report.json)与[双端记录](../out/stage123/acceptance.json)。

## 第 124 阶段：COFF 类模板方法按需生成

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee，3/4 个原版单元生成 OBJ。未调用的 SortRefDown2 不再阻塞 CRecordVector<int>。开始处理后续特化时遇到 [MyVector.h 第 15 行](../examples/7zip-24.09/CPP/Common/MyVector.h#L15) 的 T *_items;：CPP/Common/CommandLineParser: Token 768 「u32」: E1243 尚不支持此类指针字段: u32* · 行 15 列 3。尚未验证容器运行。见[上游报告](../out/bench7zr/objects/report.json)与[双端报告](../out/stage124/acceptance.json)。

## 第 125 阶段：模板指针字段与元素读写

原版固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee，3/4 个单元生成 OBJ。MyVector.h 第 15 行不再报 E1243；当前首错为 CPP/Common/CommandLineParser: Token 1750 「u32」: 需要 int · 行 267 列 9。见[原版报告](../out/bench7zr/objects/report.json)及[独立样例](../out/stage125/acceptance.json)。本阶段只验证独立模板的指针字段，不代表 CRecordVector 已通过编译或运行。

## 第 126 阶段：模板下标重载与元素引用

固定提交 e5431fa6f5505e385c6f9367260717e9c47dc2ee。原版 MyVector.h 第 267 行下标声明已通过，当前首错：CPP/Common/CommandLineParser: Token 1828 「u32」: 需要 int · 行 272 列 9。仍有 3/4 个单元生成 OBJ；独立用例验证了下标读写，尚未运行原版容器。见[原版对象报告](../out/bench7zr/objects/report.json)及[双端报告](../out/stage126/acceptance.json)。

## 第 127 阶段：模板指针返回与 const 重载

固定 24.09 源码（e5431fa6f5505e385c6f9367260717e9c47dc2ee），验收已核对 sources.json 与各文件哈希。IntToString.cpp、StringToInt.cpp、MyVector.cpp 生成 OBJ；MyVector.cpp 只包含 StdAfx.h，不能据此认为向量模板已经可用。CommandLineParser.cpp 包含的 MyVector.h 已越过第 272 行 ConstData 声明。首次失败从 Token 1828 移至：

    CPP/Common/CommandLineParser: Token 2354 「*」: 需要变量名 · 行 383 列 28
    static void SortRefDown(T* p, unsigned k, unsigned size, int (*compare)(const T*, const T*, void *), void *param)

当前停在第一个参数的星号处。还没有生成 CommandLineParser.obj 或可运行的 7-Zip。独立样例验证了无参指针返回与元素访问，不能替代上游运行验收。复现：python -X utf8 -m tests.verify_stage127。详见 [验收记录](../out/stage127/acceptance.json) 和 [原始基准报告](../out/bench7zr/objects/report.json)。

## 第 128 阶段：无符号指针形参与跨模块比较回调

独立编译排序模板与比较函数，仅复制 OBJ 后双向链接。对中间六个 unsigned 元素做升序、降序排序，包含重复值、0、2147483648 和 4294967295，两端 77 和 88 保持不变。两份 EXE 在 Windows 和纯积木 VM 上分别输出相同的 16 行，退出码均为 0。

通过 python -X utf8 -m tests.verify_stage128 复现。核验 main.obj 对另一个模块两个比较函数的 REL32 地址重定位和 CALL RAX 指令，检查只读指针写入、错误回调实参和错误签名、缺失模块均被拒绝，旧 EXE 保留。第 121、122、126、127 阶段同版回归通过，记录见 out/stage128/regression.json。SB3 SHA-256：0e69f7f24579bce1d601fbcf09e02ec476f341c435731fc3743dfed989ea4529。

7-Zip 24.09 未修改。原先在 MyVector.h 第 383 行 SortRefDown 的 T* p 处失败，现在静态方法声明检查通过，随后处理其他方法声明时停在 unsigned AddToUniqueSorted2(const T &item)：CPP/Common/CommandLineParser: Token 2255 「&」: 需要变量名 · 行 363 列 39。静态方法先登记，故行号变小。3/4 个 OBJ 生成；尚未验证原版 SortRefDown 函数体或完整 7-Zip。

## 第 129 阶段：跨文件模板引用形参

两个独立模块分别实例化模板，验证 unsigned 可写引用与只读引用绑定同一变量、转发、带自增下标的数组元素，以及临时值。两种链接顺序下，Windows 和纯积木 VM 的 9 行输出一致。

运行 python -X utf8 -m tests.verify_stage129。peer(x,x) 将 9 写成 10，另一个引用立即读到 10。a[i++] 从 41 变为 42，i 从 1 变为 2，左右两项保持 77、88。传入 99u 时只读临时值仍为 99，写入目标为 100。缺失模块和 4 个非法实参或声明用例均被拒绝并保留旧 EXE。第 122、126、127、128 阶段回归通过，见 out/stage129/regression.json。SB3 SHA-256：7f10751bc724e7fdeaf7a6a671d0c0af0d8223b52db6615647ddbd4efe63daeb。

7-Zip 24.09 固定源码现在通过 MyVector.h:363 的 AddToUniqueSorted2(const T &item) 形参解析。首次失败：CPP/Common/CommandLineParser: Token 2828 「CRecordVector#cls#int」: E1033 未知别名基础类型 CRecordVector#cls#int · 行 464 列 9。对应 typedef CRecordVector<int> CIntVector;。3/4 个目标模块生成，尚未运行原版容器。当前同名函数相同位置的不同引用限定不支持按重载解析；对临时值只验证了同型 unsigned。

## 第 130 阶段：类模板特化的类型别名

支持用 typedef、using 和链式别名创建对象、绑定只读引用、调用成员与静态方法。两个独立编译的模块分别用别名和原类型，OBJ 符号都指向同一个 Range<unsigned> 特化。

执行 python -X utf8 -m tests.verify_stage130。两个 OBJ 在无源码目录正序、逆序链接，两份 EXE 各在 Windows 与纯积木 VM 输出 4294967295、77、88、34、46，退出码均为 0，VM 分配及句柄残留为 0。缺失模块、重定义冲突、只读对象误用、未知别名共 6 个反例，旧 EXE 均保留。第 126–129 阶段在同一份 SB3 下回归通过，见 out/stage130/regression.json。SB3 SHA-256：dded38c0fe3ef65c2dfb6092f8c31ef38d28d8fc5b6395ec51dc6ae35e718559。

7-Zip 24.09：MyVector.h:464 的 typedef CRecordVector<int> CIntVector; 已通过。当前首次失败：CPP/Common/CommandLineParser: Token 11290 「CObjectVector」: E712 类模板需要标量类型 · 行 946 列 9。源码：CPP/Common/MyString.h:946，typedef CObjectVector<AString> AStringVector; 仍为 3/4 个 OBJ，未生成完整 7-Zip。别名支持范围为顶层已特化类，尚未解决非标量模板实参。

## 第 131 阶段：类模板的对象实参与跨文件引用

模板可以接受具名类作为类型参数。两个独立模块分别实例化 Change<Meter>，主文件还实例化字段布局不同的 Change<Offset>。通过 T& 和 const T& 操作原对象。

运行 python -X utf8 -m tests.verify_stage131。独立目录仅复制两个 OBJ，正序和逆序各自链接。Windows 和纯积木 VM 均输出 10、10、41、42、17、15、77，退出码为 0；VM 分配、句柄残留均为 0。检查同对象别名、独立只读输入、不同字段偏移和方法分派；缺模块、未声明类、类不匹配、只读转可写和非对象实参均拒绝。第 127–130 阶段在同一镜像下通过，见 out/stage131/regression.json。SB3 SHA-256：952444102253cc177718894c4c7f0553c023c8289119e1322f4cdc2a8022625f。

7-Zip 24.09 固定源码：前向扫描越过 MyString.h:946 的 CObjectVector<AString>。当前诊断 CPP/Common/CommandLineParser: Token 2855 「CPointerVector」: 不支持的类字段类型 CPointerVector · 行 473 列 3，位于 CPP/Common/MyVector.h:473，原文：CPointerVector _v;。只登记类型名不代表容器已实例化或其构造、复制、销毁已运行。仍为 3/4 个 OBJ。

## 第 132 阶段：嵌入对象与默认构造、逆序析构

局部类对象可直接包含已定义的类和类模板特化。通过相邻子对象验证方法调用、字段读写、只读限制与析构顺序。

运行 python -X utf8 -m tests.verify_stage132。两个独立 OBJ 在无源码目录双向链接，Windows 和纯积木 VM 各输出 19 行一致结果，退出码与 VM 残留分配、句柄均为 0。构造子对象后构造外层，先析构外层再逆序析构子对象。限默认初始化、单独声明的对象字段，暂不覆盖对象数组与复制生命周期。第 128–131 阶段同版回归通过，见 out/stage132/regression.json。积木量见 out/stage132/blocks.json。SB3 SHA-256：21f5340f68dbb9c0e784a139135704de0a9758926188e0a5d056fea95c79f8e8。

7-Zip 24.09 原始源码越过 MyVector.h:473 的 CPointerVector _v;。下一处诊断 CPP/Common/CommandLineParser: Token 3131 「AString」: 需要 int · 行 516 列 9，位于 CPP/Common/MyVector.h:516，原文：const T& operator[](unsigned index) const { return *((T *)_v[index]); }。仍为 3/4 个 OBJ，未运行完整容器。

## 第 133 阶段：下标返回对象引用

从嵌套的 void* 指针表取回对象地址，支持通过 int 和 unsigned 下标读写字段、调用方法以及绑定局部引用。

运行 python -X utf8 -m tests.verify_stage133。两模块仅凭 OBJ 双向链接，Windows 与纯积木 VM 各输出 1、41、52、63、41、63、77、84，退出码 0，VM 分配与句柄残留均为 0。下标自增只执行一次，修改引用可从原对象读回。6 个失败用例保留旧 EXE。第 129–132 阶段同版回归通过，见 out/stage133/regression.json。SB3 SHA-256：a0f4026b38d88c239e74940a784c6530f3aaa2b13a4e0bb5448ff50c6b2a31e2。

7-Zip 24.09 已越过 MyVector.h:516 的下标声明，首个阻塞为 CPP/Common/CommandLineParser: Token 3988 「*」: 需要 ) · 行 716 列 45（CPP/Common/MyVector.h:716，static int CompareObjectItems(void *const *a1, void *const *a2, void * /* param */)）。仍为 3/4 个 OBJ。此处验证的是具名对象、指针表和特定解引用返回表达式；未覆盖任意指针转换、动态容器所有权和原版容器执行。

## 第 134 阶段：只读指针槽与匿名形参

支持 void **、void *const * 形参和比较回调。匿名形参保留调用位置，跨模块调用由只读比较函数检查指针槽，调用方在可写表内交换元素。

运行 python -X utf8 -m tests.verify_stage134。仅复制两个 OBJ，正序和逆序链接。两份 EXE 在 Windows 和纯积木 VM 各输出 1、1、1、1、1、-1、50，退出码均为 0，VM 未释放分配和句柄均为 0。验证边界元素、空指针、二次比较和第 5 个参数，7 个错误用例保留旧 EXE。第 130–133 阶段回归见 out/stage134/regression.json。SB3 SHA-256：94d95fcf35922ecd66234f0857edd5978ca424c6a419dfa6f9f72f5c529e062c。

7-Zip 24.09：越过 MyVector.h:716 的比较函数声明。下一个阻塞：CPP/Common/CommandLineParser: Token 3327 「AString」: 不支持的参数类型 · 行 527 列 22，位于 CPP/Common/MyVector.h:527，原文：unsigned Add(const T& item)。仍有 3/4 个 OBJ，未运行原版排序函数。暂不支持三级 void 指针或任意嵌套指针转换。

## 第 135 阶段：模板引用形参与延迟类型解析

类模板可以先登记具名类的引用参数，等生成被调用的方法时再检查成员。覆盖显式前置声明和模板之后定义的实参类。

运行 python -X utf8 -m tests.verify_stage135。两个模块独立编译，另一个目录仅用 OBJ 正逆序链接。两份 EXE 在 Windows 和纯积木 VM 都输出 42、42、71、15、51，退出码为 0，VM 未释放分配、句柄均为 0。第 131–134 阶段同版回归通过，见 out/stage135/regression.json。SB3 SHA-256：8f930eb3e2feae3bb1a9a9484f5cb055b32ea10325e61b0ee718e16dd119c37c。

7-Zip 24.09：原版 MyVector.h:527 的 Add(const T& item) 形参通过登记。下一个阻塞：CPP/Common/CommandLineParser: Token 3382 「AString」: 不支持的参数类型 · 行 543 列 37，位于 CPP/Common/MyVector.h:543，原文：unsigned AddInReserved_Ptr_of_new(T *ptr)。仍为 3/4 个 OBJ。尚未实测原版容器的插入和生命周期。

## 第 136 阶段：跨文件类指针与箭头成员访问

支持向函数与类模板方法传入具名对象地址，区分 T* 和 const T*，通过 -> 读取和修改字段、调用方法。

运行 python -X utf8 -m tests.verify_stage136。两个独立模块在新目录仅凭 OBJ 正序、逆序链接。两份 EXE 在 Windows 与纯积木 VM 都输出 44、44、45、45、41、71，退出码均为 0，VM 残留分配、句柄均为 0。验证地址转发、同对象读写、保护字段与 7 个失败用例，见 out/stage136/acceptance.json。第 132–135 阶段同版回归通过，见 out/stage136/regression.json。SB3 SHA-256：3467e108c210c91d8c4dfc38212a8af35897838c7f974e46623d6aca9d2a1363。

7-Zip 24.09：已通过 MyVector.h:543 的 T *ptr 参数登记。下一处诊断为 CPP/Common/CommandLineParser: Token 4157 「=」: 需要 ) · 行 67 列 19，位于 CPP/Common/MyString.h:67，原文：while ((*dest++ = *src++) != 0);。仍为 3/4 个 OBJ。此阶段只验证具名对象指针形参与成员访问，不覆盖任意对象指针运算或容器所有权。

## 第 137 阶段：字符指针后置自增与赋值表达式

原样提取 7-Zip 24.09 的两份 MyStringCopy 函数，在独立模块编译并运行。检查窄字符、宽字符、空串、终止符、指针位置和写入后的赋值结果。

运行 python -X utf8 -m tests.verify_stage137。只复制 OBJ 后正序、逆序链接。两份 EXE 在 Windows 和纯积木 VM 各输出 15 行相同结果，退出码均为 0，VM 分配及句柄残留均为 0。4 个反例均保留旧 EXE。第 133–136 阶段同版回归通过，见 out/stage137/regression.json。SB3 SHA-256：12849bd7fc8e861c0910ddffd248017dac41e76c2c8360ec0c0d62945d164c71。

7-Zip 固定源码：已越过 MyString.h:67，首次诊断 CPP/Common/CommandLineParser: Token 4562 「UINT_PTR」: 未声明的变量 UINT_PTR · 行 178 列 34，原文：return (wchar_t)(unsigned)(UINT_PTR)CharUpperW((LPWSTR)(UINT_PTR)(unsigned)c);。仍为 3/4 个 OBJ。仅验证具名字符指针的间接赋值表达式，不覆盖通用 C++ 左值和完整 7-Zip。

## 第 138 阶段：Win64 地址转换与 CharUpperW

原样提取 7-Zip 的 MyCharUpper。原生程序调用 USER32，纯积木 VM 执行同一镜像，覆盖单字符、原地宽字符串转换、宽地址回写及超过 32 位的整数往返。

运行 python -X utf8 -m tests.verify_stage138。两模块无源码正逆序链接。Windows 与纯积木 VM 均输出 15 行一致结果，退出码均为 0，VM 未释放分配、句柄为 0。检查空终止符与两侧保护值，4 个错误用例保留旧 EXE。第 134–137 阶段同版回归通过，见 out/stage138/regression.json。SB3 SHA-256：a91d9ce1002e83b0e4c7384c2e1bbc6794b2366fd3ccdd82169ccb61903ff26c。

7-Zip 原始源码首次诊断 CPP/Common/CommandLineParser: Token 4827 「_chars」: 需要 ; · 行 270 列 9，原文：char *_chars;。仍为 3/4 个 OBJ。VM 使用单个 UTF-16 码元的映射，未保证覆盖所有 Windows 区域设置、Unicode 版本或任意 64 位整数。

## 第 139 阶段：字符串类的窄字符和宽字符指针字段

类成员可借用调用方的 char 和 wchar_t 缓冲区。通过对象或成员方法修改字符，调用方可直接读回。

运行 python -X utf8 -m tests.verify_stage139。两个模块独立编译，仅复制 OBJ 双向链接。Windows 和纯积木 VM 均输出 11 行一致结果，退出码为 0，VM 分配与句柄残留均为 0。验证相邻字段、两端保护值、终止符与跨模块写回，5 个反例保留旧 EXE。第 135–138 阶段同版回归通过，见 out/stage139/regression.json。SB3 SHA-256：dc318c35e48ca13e984f4ff1bf458647ea5e9addbe40ebde374fcde47e57e7fd。

7-Zip 固定源码：已越过 MyString.h:270 的 char *_chars;。首次诊断 CPP/Common/CommandLineParser: Token 4969 「friend」: 不支持的类字段类型 friend · 行 294 列 3，原文：friend AString operator+(const AString &s, char c) { return AString(s, c); }。仍为 3/4 个 OBJ。此处为借用缓冲区，不涉及自动分配、深拷贝与释放。

## 第 140 阶段：类内友元加法和直接返回构造

COFF 普通类中支持左操作数为同类的内联 friend operator+，验证了对象加字符、连续追加和对象相加。示例使用三个字符字段，尚未实现完整的 AString。

运行 python -X utf8 -m tests.verify_stage140。两个独立 OBJ 中分别核验了两个内部友元符号与一个字符构造函数符号。只复制 OBJ，分别按正序、逆序链接；两份 EXE 各自交给 Windows 和纯积木 VM，输出均为 C1、C+2、C++、CZ、8833，退出码 0，VM 分配和句柄残留 0。7 个错误用例保留原 EXE。第 136–139 阶段同一 SB3 回归见 out/stage140/regression.json。SHA-256：c06dc874223bd3c96639e73a3f35c38ade794a3b08ba7fdf12c6f34fa29e3c9a。

首次运行在第 157 步因栈参数和寄存器接收不一致失败（first-report.json）。友元保留普通函数作用域，改用运算符的栈参数和隐藏目标地址。连续编译还曾触发 E814（macro-failure.json），显式重置预处理表后恢复，未提高上限。原始 7-Zip 仍生成 3/4 个 OBJ，首次失败 CPP/Common/CommandLineParser: Token 6023 「operator」: 不支持的类字段类型 operator · 行 333 列 3，原文 operator const char *() const { return _chars; }。本阶段只验证了越过友元声明和定义扫描，未生成上游 AString 的完整方法组。暂不支持分离定义的友元调用、完整重载排名或动态字符串所有权。

## 第 141 阶段：对象隐式转换为只读字符指针

普通类可以在类内定义 operator const char *() const。跨 CPP 调用时，积木编译器会为 const char * 形参生成转换调用。示例通过 data + 1 读取原缓冲区的一段内容。

运行 python -X utf8 -m tests.verify_stage141。两个模块各自定义一个局部转换函数符号；main 引用 readAt(const char *, int) 和 second(int, const char *)。仅复制 OBJ，正序与逆序链接的 EXE 各自在 Windows 和纯积木 VM 上输出 65、66、0、88、8866、3590，退出码 0，VM 分配、句柄残留 0。测试覆盖只读接收者、指针偏移、原缓冲区修改、终止符和保护值。8 个反例保留旧 EXE。第 137–140 阶段同版回归见 out/stage141/regression.json。SB3 SHA-256：d404389533a867180faf909e0d91e2d40778cb61b8a5685fc2489a1313af50c9。

固定 7-Zip 源码仍为 3/4 OBJ。MyString.h:333 已通过声明扫描，首次失败 CPP/Common/CommandLineParser: Token 6038 「(」: E571 指针字段需单独声明 · 行 334 列 22，原文 char *Ptr_non_const() const { return _chars; }。尚未生成完整 AString 方法组。转换仅支持 COFF 普通类的类内无参 const 定义，尚未实现通用的用户自定义转换排序、宽字符转换及所有权管理。

## 第 142 阶段：返回字符指针的成员方法与重载

普通类支持 char * 和 const char * 成员函数，按无参、int、unsigned 与接收者 const 限定分派。测试直接取用固定版 MyString.h 第 334–338 行的五个方法体。

运行 python -X utf8 -m tests.verify_stage142。两份 CPP 各生成独立 OBJ，仅复制 OBJ 后双向链接。Windows 与纯积木 VM 均输出 ['65', '66', '66', '67', '66', '67', '65', '66', '66', '88', '8866', '35090']，退出码 0，VM 分配与句柄残留 0。额外的 pick 重载返回不同的地址，验证有符号与无符号分派；base 验证对象限定；跨文件改写后读回 88，保护字节及终止符完好。9 个反例保留旧 EXE。第 138–141 阶段同版回归见 out/stage142/regression.json。SB3 SHA-256：038f659fed715779a119ea5000f17eff76f5819c5499ca275a445c7c733934d1。

上游 7-Zip 仍生成 3/4 个 OBJ。首次失败 CPP/Common/CommandLineParser: Token 6548 「unsigned」: E652 需要标量或同类 const 引用 · 行 418 列 15，原文 AString Mid(unsigned startIndex, unsigned count) const { return AString(count, _chars + startIndex); }。仅验证了方法子集和头文件扫描，尚未完成 AString。当前位置参数按类型精确匹配，未涵盖通用重载排序。

## 第 143 阶段：带 unsigned 参数的对象返回和计数构造

在有界测试类中原样编译 MyString.h 第 418、419 行的 Mid 和 Left，区分 (unsigned, const char *) 与 (unsigned, const T &) 构造，在调用方的结果区内生成对象。

运行 python -X utf8 -m tests.verify_stage143。两个独立 CPP 只传递 OBJ，双向链接。Windows 与纯积木 VM 均输出 ['BCD3', 'AB2', '00', '6568', 'BB88', '6765', '35090']，退出码 0，VM 分配和句柄残留 0。含空截取、只读对象、原缓冲区修改后结果独立、保护字节、7 个反例与第 139–142 阶段回归。SB3 SHA-256：782ce0be6df72eabfc74c661b5924fcd5155c0fe7ea1de1280b6a3bb0da8cd5f。

固定 7-Zip 上游 3/4 OBJ。首次失败 CPP/Common/CommandLineParser: Token 6664 「throw」: 需要 { · 行 432 列 55，原文 bool IsPrefixedBy_Ascii_NoCase(const char *s) const throw();。测试类的构造函数只复制最多三个字符，未实现完整 AString 的动态内存与生命周期。
