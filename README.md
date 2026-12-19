# Scratch C++

用 Scratch 积木编译 C++、生成 Windows x64 EXE，再用另一组积木运行和调试它。

[**下载 Windows x64 免安装版**](https://github.com/Bitlxc/Scratch-CPP/releases/download/v0.97.0/Scratch-CPP-v0.97.0-win-x64.zip) · [版本与校验值](https://github.com/Bitlxc/Scratch-CPP/releases/latest) · [示例源码](examples/)

![实机截图：TurboWarp 绿旗编译并运行默认示例](docs/editor.png)

## 三步运行

1. 下载上面的 ZIP，**完整解压**到可写目录。双击 **Start.cmd**，保留命令窗口。启动器会打开本机浏览器；若未自动打开，复制窗口里的本地地址。推荐 Windows 10/11 x64 与 Edge 或 Chrome。
2. 等编辑器加载完成，点击绿旗。舞台会显示 `Hello from Scratch C++!` 和 1 到 5 的平方。右下角可以暂停、单步、查看寄存器和发送标准输入。
3. 用文本编辑器修改 [files/main.cpp](files/main.cpp)，以 UTF-8 保存，再点绿旗。成功后查看 out/main.exe 和 files/main.s。关闭命令窗口即可停止服务。

便携版内含 Python 运行时和本地 TurboWarp 资源，可离线使用。GitHub 自动生成的 Source code 包不含运行时。项目并非通用 C++ 编译器，无法直接编译任意标准库或桌面应用。请只在 Windows 上直接执行可信程序。

## v0.97.0 · 试试两个源文件一起编译

将 [examples/nested97](examples/nested97/) 下的 `main.cpp`、`lib.cpp`、`types97.h`、`project.txt` 一起复制到 `files/`，覆盖前先保存自己的代码。点击绿旗后，积木编译器分别生成两个 COFF 对象并链接为 `out/main.exe`。纯积木 VM 运行同一镜像，预期依次输出 `104`、`204`、`120`、`30`。返回单文件模式时移走 `files/project.txt`，再换回自己的 `main.cpp`。

![多文件编译与积木 VM 运行实机截图](docs/nested97.png)

本版增加命令行参数、文件流、字符串向量、多文件链接、原始字符串、结构体静态方法和嵌套枚举。嵌套结构体目前仅作类型作用域。`clistats` 和 `csv-scout` 是编译探测样例，尚不支持完整构建。`todo89` 上游单任务删除存在无效迭代器，触发保护退出。

开发环境可运行 `TestStage97.cmd` 检查第 95–97 阶段，`TestAll92.cmd` 运行综合回归。测试需要系统 Python 和 Playwright，运行便携版无需安装这些开发工具。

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

Windows 下安装 Python 3.14、Pillow 和 Playwright，使用系统 Edge。运行 python -X utf8 build_scratch_vm.py 可重建项目（需要 Consolas 和微软雅黑字体），Start.cmd 可使用系统 Python 启动。测试脚本需要系统 Python；在源码目录运行 TestWc83.cmd 做双端对照，或 TestBootstrap78.cmd 在纯积木 VM 中连续编译 bootstrap.cpp，核对第二代与第三代 EXE，并运行第三代生成的测试程序。结果保存在 out/。当前仅支持部分 C++，VM 也只面向本编译器所需的指令和运行库组合。

## 开源许可

Scratch C++ 的原创代码按 [GNU 通用公共许可证第 3 版](LICENSE)（`GPL-3.0-only`，仅限第 3 版）发布。随附的 TurboWarp、LLVM 测试样例和 Python 运行时保留各自的版权与许可，详见 [第三方组件与许可](THIRD_PARTY.md)。
