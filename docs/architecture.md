# 开发目录与扩展指南

Python 构造积木图。源码解析、语义处理、目标代码生成、链接和 VM 执行仍在积木中完成。`build_scratch_vm.py` 从根目录启动，在临时目录执行 `python -m compiler.generate`，再把编译器与 `vm/` 下的 CPU、运行库和画笔显示积木合成 `ScratchVM.sb3`。

| 修改对象 | 文件 |
| --- | --- |
| 注册顺序、入口和扩展安装 | [compiler/generate.py](../compiler/generate.py) |
| 积木 JSON、变量、列表和过程 | [compiler/sb3.py](../compiler/sb3.py) |
| 词法与作用域 | `compiler/core/lexer.py`、`scope.py`、`dsl.py` |
| 原子表达式、运算符和条件表达式 | `compiler/core/atoms.py`、`operators.py`、`conditional.py` |
| 赋值、局部变量、控制流与语句分派 | `compiler/core/assignment.py`、`locals.py`、`control.py`、`switch.py`、`statements.py` |
| 调用、参数、函数体与翻译单元 | `compiler/core/calls.py`、`parameters.py`、`functions.py`、`translation_unit.py` |
| 静态成员及嵌套作用域 | `compiler/static96.py`、`compiler/nested97.py` |
| x64、COFF 和链接 | `compiler/native.py`、`compiler/coff.py`、`compiler/linker.py` |
| 本地服务、编辑器、扩展 | `server.py`、`scratch_ui.js`、`local.js` |
| 测试、样例、运行产物 | `tests/`、`examples/`、`out/` |

## 开发约定

1. 优先修改对应功能模块。扩展新语义时把过程定义放进独立模块，入口只做注册，遵循现有 `install_…(env)` 接口。基础模块导入会注册积木；顺序决定积木编号，不可自动排序这些导入。`compiler/generate.py` 的初始化需要在所有列表注册之后。
2. 测试放 `tests/`，从项目根目录运行 `python -X utf8 -m tests.模块名`。跨测试导入用 `from tests.… import …`，启动子测试用 `tests.runner.command()`。需要双击入口时放 `scripts/test/`，先切换到项目根目录。
3. 新测试至少验证预期行为和一个失败路径。输出类程序应使用同一份 EXE 比对原生 Windows 与纯积木 VM，检查退出码、活动分配与句柄。综合回归通过 `python -X utf8 -m tests.verify_all92 --resume` 启动，源码指纹覆盖 `compiler/`、`tests/` 和 `vm/`。
4. 纯重构先备份 SB3，固定 `files/` 下的输入和字体，在相同环境重建并核对 SHA-256。运行 `python -X utf8 -m tests.scratch_repro88_test` 可额外验证两种 Python 哈希种子的重建结果。

`archive/` 是历史实验；`publish83/` 是独立发布工作区，不参与当前构建。此前的进度笔记使用当时的旧路径。
