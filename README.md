# CodeContext

CodeContext 是一个面向中小型 Python 项目的代码仓库理解与报错定位工具原型。

这个项目来自一个真实开发痛点：在复现深度学习开源项目时，很多报错并不是由单个代码片段造成的，而是和训练脚本、配置文件、路径、依赖版本、模型权重和工具函数之间的关系有关。通用聊天式 AI 工具可以解释你粘贴的局部代码，但通常缺少完整仓库上下文，回答容易泛化，也难以指出依据来自哪个文件或函数。

CodeContext 的目标是先理解代码仓库，再辅助开发者定位问题。

## 已实现能力

- 扫描 Python 项目目录
- 过滤缓存、构建产物等无关文件
- 提取 Python 文件中的函数、类和 import 信息
- 生成确定性的仓库结构摘要
- 将代码和文档切分成可检索的上下文块
- 使用轻量词法检索查找相关代码片段
- 解析 Python traceback，提取异常类型、文件路径、行号、函数名和出错代码行
- 根据 traceback 和代码上下文排序相关代码片段
- 提供 CLI 命令：`summary`、`search`、`debug`

## 项目结构

```text
codecontext-project/
  src/codecontext/   # 核心源码
  tests/             # pytest 测试
  docs/              # 设计文档、实现计划、简历/复试材料
  examples/          # 可运行示例仓库和报错日志
  pyproject.toml     # 项目元信息
  pytest.ini         # 测试配置
```

## 本地安装

进入项目目录：

```powershell
cd c:\VSCode\yolov12\codecontext-project
```

安装为本地开发包：

```powershell
pip install -e .[dev]
```

安装后，终端中可以使用 `codecontext` 命令。

## 运行测试

```powershell
pytest
```

## CLI 使用示例

查看示例仓库结构摘要：

```powershell
codecontext summary examples/demo_repo
```

搜索和 `dataset path` 相关的代码片段：

```powershell
codecontext search examples/demo_repo "dataset path"
```

根据 traceback 定位相关代码：

```powershell
codecontext debug examples/demo_repo examples/demo_traceback.txt
```

输出中会包含异常信息和相关代码片段，例如：

```text
ValueError: invalid dataset path: ./missing-dataset
src/pipeline.py:11 main score=9
reasons: appears in traceback, matches traceback function, matches error terms
src/pipeline.py:4 load_dataset score=6
```

## 当前阶段

当前版本实现了不依赖外部大模型的基础能力，包括仓库扫描、代码结构提取、上下文切分、词法检索、Traceback 解析和 CLI 演示。

后续计划：

- 接入 embedding 模型和向量检索
- 接入大模型生成可追溯的解释和排查建议
- 增加测试用例生成能力
- 增加 Streamlit 可视化界面
- 支持更多语言和更复杂的调用关系分析

## 项目定位

CodeContext 不是一个通用聊天机器人，而是一个面向真实开发流程的代码仓库理解工具。它强调：

- 先构建仓库上下文，再回答问题
- 输出文件路径、函数名和行号等可追溯依据
- 将报错日志和代码片段关联起来
- 为后续 RAG、Agent 和自动化调试能力打基础
