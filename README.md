# Scratch C++



用 Scratch 积木编译 C++、生成 Windows x64 EXE，再用另一组积木运行和调试它。



[**下载 Windows x64 免安装版**](https://github.com/Bitlxc/Scratch-CPP/releases/download/v0.98.0/Scratch-CPP-v0.98.0-win-x64.zip) · [版本与校验值](https://github.com/Bitlxc/Scratch-CPP/releases/latest) · [示例源码](examples/)



![实机截图：TurboWarp 绿旗编译并运行默认示例](docs/editor.png)



## 三步运行



1. 下载上面的 ZIP，**完整解压**到可写目录。双击 **Start.cmd**，保留命令窗口。启动器会打开本机浏览器；若未自动打开，复制窗口里的本地地址。推荐 Windows 10/11 x64 与 Edge 或 Chrome。

2. 等编辑器加载完成，点击绿旗。舞台会显示 `Hello from Scratch C++!` 和 1 到 5 的平方。右下角可以暂停、单步、查看寄存器和发送标准输入。

3. 用文本编辑器修改 [files/main.cpp](files/main.cpp)，以 UTF-8 保存，再点绿旗。成功后查看 out/main.exe 和 files/main.s。关闭命令窗口即可停止服务。



便携版内含 Python 运行时和本地 TurboWarp 资源，可离线使用。GitHub 自动生成的 Source code 包不含运行时。项目并非通用 C++ 编译器，无法直接编译任意标准库或桌面应用。请只在 Windows 上直接执行可信程序。



## v0.98.0 · C++ 类与字符串指针能力扩展（第 143 阶段）

- Scratch 积木完成 C++ 编译、COFF 多翻译单元编译/链接、Win64 PE 生成；纯积木 VM 执行同一镜像，支持调试。
- 新增跨文件对象指针、const 限定、嵌入对象/引用、窄/宽字符指针字段与访问、UTF-16 操作及 Win64 `CharUpperW`。
- 新增类内 friend `operator+`、对象隐式转换为 `const char *`、字符指针成员函数和 `int`/`unsigned` 重载。
- 新增带 `unsigned` 参数的对象返回与构造函数重载；实测原样提取 7-Zip `AString::Mid`、`AString::Left` 方法体。
- 固定版 7-Zip 24.09 未修改源码探测：四个选定翻译单元中当前 3 个生成 OBJ，完整 7-Zip / 完整 `AString` 尚未通过。详细限制及第 98–143 阶段逐项清单见[更新说明](docs/release-0.98.0.md)。
- 第 143 阶段正/逆序 OBJ 链接的 Windows EXE 与纯积木 VM 输出一致；第 139–142 阶段回归通过。 可下载[示例 EXE 与验收证据](docs/evidence/stage143/)。

这是持续开发的 C++ 子集，不是 MSVC/GCC 替代品；不支持完整标准库或任意 C++ 程序。请只执行可信源码生成的 EXE。

## 两个源文件与类返回值验收

把 [examples/string-object143](examples/string-object143/) 中的 `main.cpp`、`lib.cpp`、`box.h` 和 `project.txt` 复制到 `files/`。点击绿旗，编译器分别生成两个 COFF OBJ 并链接；纯积木 VM 运行同一 EXE 镜像。预期输出 `BCD3`、`AB2`、`00`、`6568`、`BB88`、`6765`、`35090`。该例调用与 7-Zip `MyString.h` 相同的 `Mid`、`Left` 方法体，但类使用固定长度测试缓冲区，并非完整 7-Zip 字符串实现。



旧版示例 [examples/nested97](examples/nested97/) 仅保留供历史对照；[当时的实机图](docs/nested97.png)不代表本版验收结果。

## 试试交互程序



把 [交互式计算器](examples/buffer80/main.cpp) 复制到 files/main.cpp，点击绿旗。在调试面板中每次输入一行并回车：help 查看可用操作，2 3 + 4 * 输出 20，7:* 输出 49，quit 退出。每个数字是一个操作数。



![实机截图：积木 VM 中运行后缀表达式解释器](docs/console.png)



## 编译与调试



源码由 ScratchVM.sb3 内的积木完成分词、预处理、语义处理、x64 指令生成和 PE 封装。第二组积木负责指令执行、内存、运行库子集与画笔终端。TurboWarp 可以将积木加速执行。Python 提供本机文件服务和项目构建工具，浏览器脚本连接文件、界面和输入。启动器仅监听 127.0.0.1，端口自动分配。单独打开 SB3 不能替代配套文件扩展。



| 示例 | 验证内容 |

| --- | --- |

| [Vector](examples/index75/main.cpp) | 泛型容器、复制与移动、浮点引用 |

| [宏与头文件](examples/preprocess81/) | 将 main.cpp 和 math81.hpp 一起复制进 files/ |

| [LLVM wc](examples/wc83/wc.cpp) | 统计换行、单词和字节；发送 EOF 结束输入 |

| [自举编译器](bootstrap.cpp) | 编译一个较小的 C++ 子集编译器，输出 PE 十六进制文本 |



## 从源码构建



Windows 下源码重建需 Python 3.14、Pillow、Consolas 与微软雅黑字体；运行 `python -X utf8 build_scratch_vm.py` 或 `BuildScratchVM.cmd`。第 143 阶段及前序回归入口为 `scripts/test/TestStage143.cmd`，开发测试需系统 Edge、Playwright 和系统 Python。运行免安装版不需要开发环境。支持的仅是持续扩展的 C++ 子集，VM 也面向本项目当前的指令和运行库组合。



## 开源许可



Scratch C++ 的原创代码按 [GNU 通用公共许可证第 3 版](LICENSE)（`GPL-3.0-only`，仅限第 3 版）发布。随附的 TurboWarp、LLVM 测试样例和 Python 运行时保留各自的版权与许可，详见 [第三方组件与许可](THIRD_PARTY.md)。

