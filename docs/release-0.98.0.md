# Scratch C++ v0.98.0 · 完整更新清单

本版基于 v0.97.0，汇总第 98–143 阶段逐阶段开发记录。以下列出全部 46 个阶段；描述来自项目开发日志，不表示任意 C++ 或完整 7-Zip 均已通过。

## 本版功能类别

- **COFF/PE 与多文件**：多个翻译单元独立编译、符号和重定位处理、链接为原生 Windows x64 EXE。
- **纯积木虚拟机**：Scratch 积木执行编译器产生的同一 PE 镜像，验证输出/退出码/内存/句柄，并在 TurboWarp 内调试。
- **C++ 子集**：模板与重载、对象/指针/引用/const、布局、构造/析构、对象返回、整数/浮点、字符串与宽字符。
- **接口和工程**：命令行参数、预处理、文件流、Win64 API、跨文件 ABI、错误诊断、固定上游源码基准。

## 阶段 98–143 的更新记录

### 第 143 阶段：带 unsigned 参数的对象返回和计数构造

- 在有界测试类中原样编译 MyString.h 第 418、419 行的 Mid 和 Left，区分 (unsigned, const char *) 与 (unsigned, const T &) 构造，在调用方的结果区内生成对象。

### 第 142 阶段：返回字符指针的成员方法与重载

- 普通类支持 char * 和 const char * 成员函数，按无参、int、unsigned 与接收者 const 限定分派。测试直接取用固定版 MyString.h 第 334–338 行的五个方法体。

### 第 141 阶段：对象隐式转换为只读字符指针

- 普通类可以在类内定义 operator const char *() const。跨 CPP 调用时，积木编译器会为 const char * 形参生成转换调用。示例通过 data + 1 读取原缓冲区的一段内容。

### 第 140 阶段：类内友元加法和直接返回构造

- COFF 普通类中支持左操作数为同类的内联 friend operator+，验证了对象加字符、连续追加和对象相加。示例使用三个字符字段，尚未实现完整的 AString。

### 第 139 阶段：字符串类的窄字符和宽字符指针字段

- 类成员可借用调用方的 char 和 wchar_t 缓冲区。通过对象或成员方法修改字符，调用方可直接读回。

### 第 138 阶段：Win64 地址转换与 CharUpperW

- 原样提取 7-Zip 的 MyCharUpper。原生程序调用 USER32，纯积木 VM 执行同一镜像，覆盖单字符、原地宽字符串转换、宽地址回写及超过 32 位的整数往返。

### 第 137 阶段：字符指针后置自增与赋值表达式

- 原样提取 7-Zip 24.09 的两份 MyStringCopy 函数，在独立模块编译并运行。检查窄字符、宽字符、空串、终止符、指针位置和写入后的赋值结果。

### 第 136 阶段：跨文件类指针与箭头成员访问

- 支持向函数与类模板方法传入具名对象地址，区分 T* 和 const T*，通过 -> 读取和修改字段、调用方法。

### 第 135 阶段：模板引用形参与延迟类型解析

- 类模板可以先登记具名类的引用参数，等生成被调用的方法时再检查成员。覆盖显式前置声明和模板之后定义的实参类。

### 第 134 阶段：只读指针槽与匿名形参

- 支持 void **、void *const * 形参和比较回调。匿名形参保留调用位置，跨模块调用由只读比较函数检查指针槽，调用方在可写表内交换元素。

### 第 133 阶段：下标返回对象引用

- 从嵌套的 void* 指针表取回对象地址，支持通过 int 和 unsigned 下标读写字段、调用方法以及绑定局部引用。

### 第 132 阶段：嵌入对象与默认构造、逆序析构

- 局部类对象可直接包含已定义的类和类模板特化。通过相邻子对象验证方法调用、字段读写、只读限制与析构顺序。

### 第 131 阶段：类模板的对象实参与跨文件引用

- 模板可以接受具名类作为类型参数。两个独立模块分别实例化 Change<Meter>，主文件还实例化字段布局不同的 Change<Offset>。通过 T& 和 const T& 操作原对象。

### 第 130 阶段：类模板特化的类型别名

- 支持用 typedef、using 和链式别名创建对象、绑定只读引用、调用成员与静态方法。两个独立编译的模块分别用别名和原类型，OBJ 符号都指向同一个 Range<unsigned> 特化。

### 第 129 阶段：跨文件模板引用形参

- 两个独立模块分别实例化模板，验证 unsigned 可写引用与只读引用绑定同一变量、转发、带自增下标的数组元素，以及临时值。两种链接顺序下，Windows 和纯积木 VM 的 9 行输出一致。

### 第 128 阶段：无符号指针形参与跨模块比较回调

- 独立编译排序模板与比较函数，仅复制 OBJ 后双向链接。对中间六个 unsigned 元素做升序、降序排序，包含重复值、0、2147483648 和 4294967295，两端 77 和 88 保持不变。两份 EXE 在 Windows 和纯积木 VM 上分别输出相同的 16 行，退出码均为 0。

### 第 127 阶段：模板指针返回与 const 重载

- 类模板的无参方法可以返回指针，支持按对象是否只读选择重载，再按指针指向的类型检查元素能否写入。修复了连续编译两个翻译单元时，第二个模块误用第一个模块的方法位置的问题。两种链接顺序下，Windows 和纯积木 VM 的 11 行输出均一致。

### 第 126 阶段：模板下标重载与元素引用

- 支持指针字段元素的引用返回，区分 int 和 unsigned 下标、只读和可写对象。分别编译两个模块后，仅凭 OBJ 正序、逆序链接，Windows 和纯积木 VM 的输出一致。

### 第 125 阶段：模板指针字段与元素读写

- View<T> 的指针字段可绑定局部数组。无符号整数、字节、布尔值和指针元素分别按 4、1、1、8 字节寻址。两模块独立生成 OBJ，按两种顺序链接，同一镜像在 Windows 与纯积木 VM 中输出一致。

### 第 124 阶段：COFF 类模板方法按需生成

- 独立编译时，类模板先登记声明，再从调用点生成需要的方法体。main.obj 只含 twice 和它调用的 read，lib.obj 只含 helper。未调用的依赖表达式不影响编译；实际调用无效方法会在定义处报 E1242。

### 第 123 阶段：Win64 size_t 转换和 64 位下标

- 支持整数到 size_t 的显式转换。两个模块独立生成 OBJ，按两种顺序重链接，Windows 与纯积木 VM 的 12 项输出均一致。原版 MyVector.h 第 431 行的转换已通过，当前停在 Compare 调用。

### 第 122 阶段：无符号指针偏移和数组下标

- 积木编译器按下标类型扩展到 64 位，再进行指针加减。分别编译两个模块，仅用 OBJ 按两种顺序链接，Windows 与纯积木 VM 输出一致。7-Zip 原版 MyVector.h 当前首错在第 431 行。

### 第 121 阶段：函数指针回调与双向排序

- 编译器通过 COFF 重定位取得另一翻译单元的函数地址。用同一个排序函数传入不同回调，Windows 与纯积木 VM 均按升序、降序输出 5 个数，再得到极差 12。原版 7-Zip 的 SortRefDown 回调形参已通过，下一处阻塞是指针加 unsigned 偏移。

### 第 120 阶段：类模板中的静态方法

- COFF 模式下，class 的类内静态方法复用已有的静态函数编译路径。两个模块各自实例化 Ops<int>，按两种顺序用 OBJ 独立链接，Windows 与纯积木 VM 都输出 42、-13、67。7-Zip 的 SortRefDown 声明已识别为静态方法，函数指针形参仍未支持。

### 第 119 阶段：类方法返回 int* 与 const int*

- Span<int> 两模块测试区分了两种 const：方法是否允许通过只读对象调用，以及返回指针能否用于写入。只用 OBJ 以两种顺序链接，Windows 和纯积木 VM 对每个镜像的 8 项输出一致。7-Zip 原版 MyVector.h 首错推进至第 383 行的静态成员方法 SortRefDown。

### 第 118 阶段：无符号类字段与成员方法

- 类中可以直接声明 unsigned、unsigned int 和 unsigned char 字段及方法返回值。两个模块分别编译，只用 OBJ 按两种顺序链接后，Windows 与纯积木 VM 的 11 项输出一致。原版 MyVector.h 的 _size、_capacity 声明已通过，下一处阻塞在第 272 行。

### 第 117 阶段：类模板中的 void* 指针

- 两个翻译单元分别实例化 Holder<void*>，测试指针字段、方法参数与返回值、空值判断和相邻整数字段。仅用 OBJ 正反两种顺序链接，Windows 和纯积木 VM 的九项输出一致。原版 7-Zip 已通过 MyVector.h 第 468 行的模板实参扫描，开始解析类体，首错在第 16 行 unsigned _size;。

### 第 116 阶段：无符号类模板实参和字节转换

- 类模板可以在第一或第二个类型参数上使用 `unsigned int`、`unsigned` 和 `unsigned char`。双模块仅用 OBJ 以两种顺序链接，每个 EXE 在 Windows 与纯积木 VM 中的 10 项输出一致。修正了 `(int)` 转换后仍按字符输出的问题。

### 第 115 阶段：在独立编译的 OBJ 中使用类模板

- 两个 .cpp 文件可以包含同一份类模板头文件，并各自生成带有局部方法符号的 OBJ。只把两个 OBJ 放入新目录，正序和逆序链接都能运行。两个 EXE 各自在 Windows 和纯积木 VM 中输出相同的六个数。函数模板仍限单文件模式。

### 第 114 阶段：文件级无符号整型常量表达式

- Scratch 积木在编译期计算 32 位无符号常量表达式。双文件分别生成 OBJ，空目录仅凭对象链接后，Windows 与纯积木 VM 的 17 项输出相同。原版 MyVector.h 的容量上限表达式已通过解析，下一处阻塞是 COFF 类模板。

### 第 113 阶段：原版 7-Zip 整数格式化

- 原版 IntToString.cpp 的 14 个导出函数已通过 44 项原生与积木 VM 对照。四个上游单元中有三个生成 OBJ，CommandLineParser.cpp 尚未通过。

### 第 112 阶段：有符号 64 位数

- 开始复现：`scripts/test/TestStage112.cmd`。测试由 Scratch 积木生成原生 x64 EXE 并运行纯积木 VM，检查 `LLONG_MIN/MAX`、除法/余数、算术右移和跨翻译单元参数。原样 OBJ 重链与实机输出证据见 [Stage 112 报告](out/stage112/acceptance.json)。注意这只是已测子集；7-Zip 四单元基准尚有两个源码仍不通过。

### 第 111 阶段：原版 7-Zip 数字转换函数双端验收 · scripts/test/TestStage111.cmd

- 原版 7-Zip 数字转换函数双端验收 · scripts/test/TestStage111.cmd

### 第 110 阶段：文件常量与整数边界 · scripts/test/TestStage110.cmd

- 文件常量与整数边界 · scripts/test/TestStage110.cmd

### 第 109 阶段：无符号字节与指针 · scripts/test/TestStage109.cmd

- 无符号字节与指针 · scripts/test/TestStage109.cmd

### 第 108 阶段：UTF-16LE 与宽字符指针 · scripts/test/TestStage108.cmd

- UTF-16LE 与宽字符指针 · scripts/test/TestStage108.cmd

### 第 107 阶段：64 位无符号标量与纯积木 VM 对照 · scripts/test/TestStage107.cmd

- 64 位无符号标量与纯积木 VM 对照 · scripts/test/TestStage107.cmd

### 第 106 阶段：字符指针跨文件写回 · scripts/test/TestStage106.cmd

- 字符指针跨文件写回 · scripts/test/TestStage106.cmd

### 第 105 阶段：32 位无符号整数 · `scripts/test/TestStage105.cmd`

- 32 位无符号整数 · `scripts/test/TestStage105.cmd`

### 第 104 阶段：C 接口与结构布局 · scripts/test/TestStage104.cmd

- C 接口与结构布局 · scripts/test/TestStage104.cmd

### 第 103 阶段：7-Zip 原始对象及源码隔离重链 · `scripts/test/TestStage103.cmd`

- 7-Zip 原始对象及源码隔离重链 · `scripts/test/TestStage103.cmd`

### 第 102 阶段：整数条件和宏替换基准 · `scripts/test/TestStage102.cmd`

- 整数条件和宏替换基准 · `scripts/test/TestStage102.cmd`

### 第 101 阶段：· 7-Zip 基准及多目录头文件

- 第 102 阶段：[整数条件和宏替换基准](docs/benchmark-7zr.md) · `scripts/test/TestStage102.cmd`。

### 第 100 阶段：成员插入运算符模板

- `python -X utf8 -m tests.scratch_member100_test` 验证具名对象的 `template<class T> Sink& operator<<(T const& value)`，也接受 `typename` 和 `const T&` 写法。积木按所属类和实参类型登记实例，翻译单元末尾从原方法体生成代码。支持 int、char、bool 以及当前字符串表示；标量按只读值传递，文本借用指针，不保证完整引用身份。尚不支持一般成员模板、临时接收对象和 double 插入。

### 第 99 阶段：类构造函数初始化列表

- 使用 `scripts/test/TestStage99.cmd` 构建并复核 95–99 阶段。单测 `python -X utf8 -m tests.scratch_initializers99_test` 编译 [Guard 程序](out/initializers99/main.cpp)，按字段声明顺序求值，覆盖参数遮蔽、空花括号清零、普通离开和提前返回的逆序析构。见 [对照记录](out/initializers99/report.json)。

### 第 98 阶段：标准输出流与错误流

- 范围：借用 cout/cerr 的指针与引用，单条插入链内 left、right、setw（0–4096 的整数字面量），文本、整数、字符。暂不支持跨语句保留格式状态，endl 仅输出换行。上游 clistats 尚未通过，最新诊断位于第 125 行，见 [原样探测](out/clistats95/probe.json)。

## 发布验收边界

v0.98.0 免安装包通过解压后的隔离网络默认程序与双文件示例验收。第 143 阶段对象返回样例为受限测试类及固定字符缓冲区，不代表完整 AString 动态内存语义。固定版 7-Zip 尚未完整构建。

原创代码使用 GPL-3.0-only；TurboWarp、Python 和上游代码沿用各自许可证，参阅 `LICENSE`、`THIRD_PARTY.md` 和相应目录。
